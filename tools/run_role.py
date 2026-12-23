#!/usr/bin/env python3
"""Run one role of one setup in a new Claude Code session and log its cost.

Example, from the root of this repo:

    python3 tools/run_role.py --setup 3 --role coder --feature F02 --task T-004 \
        --workdir ../IDKWIADJT-runs/setup3-run1 --input ../IDKWIADJT-runs/setup3-run1/tasks/T-004.md

The model comes from setups.json. Every session is a row in results/sessions.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

from usage_limit import UsageUnknown, clean_env, describe, reached, read_usage, wait_until_free

ROOT = Path(__file__).resolve().parent.parent
FIELDS = [
    "time", "setup", "repeat", "feature", "task", "role", "attempt", "model",
    "effort", "status", "seconds", "turns", "input_tokens", "output_tokens",
    "cache_write_tokens", "cache_read_tokens", "cost_usd",
]
ROLE_FILES = {"high_risk_reviewer": "reviewer"}
READ_ONLY = {"reviewer", "high_risk_reviewer", "final_reviewer"}


def build_command(config: dict, setup: str, role: str) -> tuple[list[str], str]:
    # "all" is the Opus design that setups 1, 3 and 4 share.
    setup = "1" if setup == "all" else setup
    model = config["models"][config["setups"][setup][role]]
    role_file = ROOT / "roles" / f"{ROLE_FILES.get(role, role)}.md"
    # Reading inside the work folder needs no rule. Anything outside it is refused.
    allowed = ["Bash(git diff *)", "Bash(git log *)", "Bash(git status *)"]
    tools = "Read,Bash" if role in READ_ONLY else "Read,Edit,Write,Bash"
    if role != "planner":
        allowed += config["test_commands"]
    command = [
        "claude", "-p",
        "--model", model,
        "--effort", config["effort"],
        "--output-format", "stream-json", "--verbose", "--include-partial-messages",
        "--append-system-prompt-file", str(role_file),
        "--tools", tools,
        "--permission-mode", "dontAsk" if role in READ_ONLY else "acceptEdits",
        "--permission-prompts", "none",
        "--max-budget-usd", str(config["max_usd"]),
        # Personal settings, plugins and connectors would change the results.
        "--setting-sources", "project",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--allowedTools", *allowed,
    ]
    return command, model


def rows_from(data: dict, base: dict) -> list[dict]:
    """One row per model, because Claude Code can use a helper model as well."""
    rows = []
    for name, use in (data.get("modelUsage") or {}).items():
        rows.append({
            **base,
            "model": name,
            "input_tokens": use.get("inputTokens", 0),
            "output_tokens": use.get("outputTokens", 0),
            "cache_write_tokens": use.get("cacheCreationInputTokens", 0),
            "cache_read_tokens": use.get("cacheReadInputTokens", 0),
            "cost_usd": round(use.get("costUSD", 0), 6),
        })
    return rows or [{**base, "cost_usd": round(data.get("total_cost_usd") or 0, 6)}]


class Usage:
    """Adds up the tokens while a session runs, for sessions that never finish."""

    def __init__(self, prices: dict) -> None:
        self.prices = prices
        self.answers: list[dict] = []

    def add(self, event: dict) -> None:
        if event.get("type") == "message_start":
            message = event.get("message") or {}
            self.answers.append({"model": message.get("model", ""), **(message.get("usage") or {})})
        elif event.get("type") == "message_delta" and self.answers:
            # These counts are totals of the current answer, so they replace the old ones.
            new = event.get("usage") or {}
            self.answers[-1].update({key: value for key, value in new.items() if value is not None})

    def rows(self, base: dict) -> list[dict]:
        totals: dict = {}
        for use in self.answers:
            name = use["model"] or base["model"]
            price = next((self.prices[key] for key in self.prices if key in name), None)
            fresh, output = use.get("input_tokens") or 0, use.get("output_tokens") or 0
            write, read = (use.get("cache_creation_input_tokens") or 0,
                           use.get("cache_read_input_tokens") or 0)
            long_write = (use.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
            row = totals.setdefault(name, {
                **base, "model": name, "input_tokens": 0, "output_tokens": 0,
                "cache_write_tokens": 0, "cache_read_tokens": 0, "cost_usd": 0.0})
            row["input_tokens"] += fresh
            row["output_tokens"] += output
            row["cache_write_tokens"] += write
            row["cache_read_tokens"] += read
            if price:
                row["cost_usd"] += (
                    fresh * price["input"] + output * price["output"] + read * price["cache_read"]
                    + (write - long_write) * price["cache_write_5m"]
                    + long_write * price["cache_write_1h"]) / 1e6
        for row in totals.values():
            row["cost_usd"] = round(row["cost_usd"], 6)
        return list(totals.values())


def stop(process: subprocess.Popen) -> None:
    """Stop Claude Code together with every command it started."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def run_session(command: list[str], prompt: str, workdir: Path, minutes: float,
                usage: Usage, limits: dict) -> tuple[str, dict]:
    """Run one session. Returns its status and the final result message."""
    env = {**clean_env(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    result: dict = {}
    timed_out, limit_hit, finished = threading.Event(), threading.Event(), threading.Event()
    with tempfile.TemporaryFile("w+", encoding="utf-8") as stdin, \
            tempfile.TemporaryFile("w+", encoding="utf-8") as stderr:
        stdin.write(prompt)
        stdin.seek(0)
        process = subprocess.Popen(command, stdin=stdin, stdout=subprocess.PIPE, stderr=stderr,
                                   text=True, encoding="utf-8", cwd=workdir, env=env,
                                   start_new_session=True)

        def out_of_time() -> None:
            timed_out.set()
            stop(process)

        def watch_limits() -> None:
            """Stop the session when it reaches a limit of the plan."""
            unknown = 0
            while not finished.wait(limits["check_seconds"]):
                try:
                    now = read_usage()
                    unknown = 0
                except UsageUnknown:
                    unknown += 1
                    if unknown < 5:
                        continue
                    print("The usage could not be read 5 times in a row.", file=sys.stderr)
                else:
                    if not reached(now, limits):
                        continue
                    print(describe(now, limits), file=sys.stderr)
                if not finished.is_set():
                    limit_hit.set()
                    stop(process)
                return

        timer = threading.Timer(minutes * 60, out_of_time)
        timer.start()
        threading.Thread(target=watch_limits, daemon=True).start()
        try:
            assert process.stdout is not None
            for line in process.stdout:
                try:
                    message = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if message.get("type") == "stream_event":
                    usage.add(message.get("event") or {})
                elif message.get("type") == "result":
                    result = message
            process.wait()
        except KeyboardInterrupt:
            stop(process)
            process.wait()
            return "stopped", {}
        finally:
            finished.set()
            timer.cancel()
        if limit_hit.is_set() and not result:
            return "limit", {}
        if timed_out.is_set():
            return "timeout", {}
        if process.returncode != 0 or not result or result.get("is_error"):
            stderr.seek(0)
            print(stderr.read()[-2000:], file=sys.stderr)
            return "error", result
    return "ok", result


def append_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        if new:
            writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    config = json.loads((ROOT / "setups.json").read_text(encoding="utf-8"))
    roles = [key for key in config["setups"]["1"] if key != "name"]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--setup", required=True, choices=[*sorted(config["setups"]), "all"],
                        help="setup number, or all for the design shared by setups 1, 3 and 4")
    parser.add_argument("--role", required=True, choices=roles)
    parser.add_argument("--workdir", required=True, type=Path, help="clone this setup works in")
    parser.add_argument("--input", required=True, type=Path, nargs="+", help="files given to the role")
    parser.add_argument("--feature", default="")
    parser.add_argument("--task", default="")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--attempt", type=int, default=1, choices=[1, 2, 3])
    parser.add_argument("--results", type=Path, default=ROOT / "results")
    parser.add_argument("--max-minutes", type=float, help="instead of the limit in setups.json")
    parser.add_argument("--wait", action="store_true",
                        help="wait for the 5-hour limit to reset instead of stopping")
    parser.add_argument("--dry-run", action="store_true", help="print the command only")
    args = parser.parse_args()

    if args.setup == "all" and args.role != "planner":
        parser.error("--setup all is only for the planner")
    if not args.workdir.is_dir():
        parser.error(f"folder not found: {args.workdir}")
    prompt = "\n\n".join(
        f"=== {path.name} ===\n{path.read_text(encoding='utf-8')}" for path in args.input
    )
    command, model = build_command(config, args.setup, args.role)
    if args.dry_run:
        print(" ".join(command))
        return 0

    limits = config["usage_limits"]
    try:
        if not wait_until_free(limits, args.wait):
            return 3
    except UsageUnknown as error:
        print(f"Usage unknown: {error}. The session is not started.", file=sys.stderr)
        return 2

    started = time.monotonic()
    base = {
        "time": datetime.now().astimezone().isoformat(timespec="seconds"), "setup": args.setup,
        "repeat": args.repeat, "feature": args.feature, "task": args.task,
        "role": args.role, "attempt": args.attempt, "model": model,
        "effort": config["effort"],
    }
    usage = Usage(config["prices_per_million"])
    minutes = args.max_minutes or config["max_minutes"]
    try:
        base["status"], data = run_session(command, prompt, args.workdir, minutes, usage,
                                           limits)
    except FileNotFoundError:
        print("Claude Code was not found. Install it and sign in first.", file=sys.stderr)
        return 2

    base["seconds"] = round(time.monotonic() - started)
    base["turns"] = data.get("num_turns", len(usage.answers))
    # Without a final result, use the tokens counted while the session ran.
    rows = rows_from(data, base) if data.get("modelUsage") else usage.rows(base) or rows_from(data, base)
    append_rows(args.results / "sessions.csv", rows)

    label = "-".join(str(part) for part in (
        f"setup{args.setup}", f"run{args.repeat}", args.feature, args.task, args.role,
        f"try{args.attempt}") if part)
    output = args.results / "output" / f"{label}.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(data.get("result") or "", encoding="utf-8")

    cost = sum(row.get("cost_usd") or 0 for row in rows)
    print(f"{base['status']}: {args.role} on {model}, {base['seconds']} s, ${cost:.3f}")
    print(f"answer: {output}")
    if base["status"] == "limit":
        print("Stopped to keep the rest of your plan free. This is not a failed attempt. Undo its "
              "changes and run the same attempt again later.", file=sys.stderr)
        return 3
    if base["status"] in ("timeout", "stopped"):
        print("The session did not finish. Its tokens are counted up to that point.", file=sys.stderr)
    if data.get("modelUsage") and not any(model in name for name in data["modelUsage"]):
        print(f"Warning: {model} was requested but another model answered.", file=sys.stderr)
    return 0 if base["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
