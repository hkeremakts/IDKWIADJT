#!/usr/bin/env python3
"""Keep part of the Claude plan free for other work.

The limits are in setups.json. They count everything on the account, so the tests also
pause when other work has used the plan. Run it without options to see where you are:

    python3 tools/usage_limit.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINE = re.compile(r"Current (session|week)(?: \(([^)]*)\))?:\s*(\d+(?:\.\d+)?)% used(?:\s*·\s*(.*))?")


class UsageUnknown(Exception):
    """The plan usage could not be read."""


def clean_env() -> dict:
    """Settings of a Claude Code session around this script must not reach a new session."""
    keep = {"CLAUDE_CODE_OAUTH_TOKEN"}
    return {key: value for key, value in os.environ.items()
            if key in keep or not key.startswith(("CLAUDECODE", "CLAUDE_CODE_"))}


def parse(text: str) -> dict:
    """Highest percentage of the 5-hour limit and of the weekly limits for our models."""
    found: dict = {}
    for kind, scope, percent, resets in LINE.findall(text):
        if kind == "week" and not any(word in scope.lower() for word in ("all", "opus", "sonnet")):
            continue
        name = "five_hour" if kind == "session" else "weekly"
        if name not in found or float(percent) > found[name]["percent"]:
            found[name] = {"percent": float(percent), "resets": resets.strip()}
    if set(found) != {"five_hour", "weekly"}:
        raise UsageUnknown("Claude Code did not show the 5-hour and the weekly usage")
    return found


def read_usage() -> dict:
    """Ask Claude Code. This is a local command and uses no tokens."""
    try:
        done = subprocess.run(
            ["claude", "-p", "/usage", "--safe-mode", "--no-session-persistence"],
            text=True, encoding="utf-8", capture_output=True, stdin=subprocess.DEVNULL,
            env=clean_env(), timeout=60, check=False)
    except FileNotFoundError as error:
        raise UsageUnknown("Claude Code was not found") from error
    except subprocess.TimeoutExpired as error:
        raise UsageUnknown("Claude Code did not answer") from error
    return parse(done.stdout)


def reached(usage: dict, limits: dict, reserve: float = 0) -> list[str]:
    """Names of the limits that are reached. The reserve makes them count earlier."""
    return [name for name in ("five_hour", "weekly")
            if usage[name]["percent"] >= limits[f"{name}_percent"] - reserve]


def describe(usage: dict, limits: dict) -> str:
    return "\n".join(
        f"{label}: {usage[name]['percent']:g}% used, tests stop at {limits[name + '_percent']}%"
        + (f", {usage[name]['resets']}" if usage[name]["resets"] else "")
        for name, label in (("five_hour", "5-hour limit"), ("weekly", "Weekly limit")))


def wait_until_free(limits: dict, wait: bool) -> bool:
    """True when a new session may start. Waits only for the 5-hour limit, never for the week."""
    told = False
    while True:
        usage = read_usage()
        full = reached(usage, limits, limits["start_reserve_percent"])
        if not full:
            return True
        if not told:
            print(describe(usage, limits), file=sys.stderr)
        if "weekly" in full or not wait:
            print("No new session is started. This is not a failed attempt.", file=sys.stderr)
            return False
        if not told:
            print("Waiting for the 5-hour limit to reset.", file=sys.stderr)
            told = True
        time.sleep(limits["check_seconds"] * 5)


def main() -> int:
    limits = json.loads((ROOT / "setups.json").read_text(encoding="utf-8"))["usage_limits"]
    try:
        usage = read_usage()
    except UsageUnknown as error:
        print(f"Usage unknown: {error}. No test session will start.", file=sys.stderr)
        return 2
    print(describe(usage, limits))
    free = not reached(usage, limits, limits["start_reserve_percent"])
    print("A new session can start." if free else "No new session will start now.")
    return 0 if free else 3


if __name__ == "__main__":
    sys.exit(main())
