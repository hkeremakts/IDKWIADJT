"""Tests for the tools. No real Claude session is started."""
from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check
import summary
import usage_limit

USAGE = """You are currently using your subscription to power your Claude Code usage

Current session: {session}% used · resets Aug 16 at 9:20pm (Europe/Istanbul)
Current week (all models): {week}% used · resets Aug 20 at 8pm (Europe/Istanbul)
Current week (Fable): 99% used · resets Aug 20 at 8pm (Europe/Istanbul)
"""
# Answers /usage. The percentages are read from a file next to it, so a test can change them.
ASK = """import pathlib, sys
if "/usage" in sys.argv:
    print((pathlib.Path(__file__).parent / "usage.txt").read_text())
    sys.exit()
"""
FAKE = """#!{python}
{ask}
import json, sys
open({log!r}, "w").write(json.dumps([sys.argv[1:], sys.stdin.read()]))
print(json.dumps({{"type": "result", "is_error": {error}, "result": "done", "num_turns": 3, "total_cost_usd": 0.3,
  "modelUsage": {{"claude-sonnet-5-6": {{"inputTokens": 10, "outputTokens": 20,
  "cacheCreationInputTokens": 30, "cacheReadInputTokens": 40, "costUSD": 0.3}}}}}}))
"""


class RunRole(unittest.TestCase):
    def run_role(self, role: str, error: bool = False):
        folder = Path(tempfile.mkdtemp())
        log = folder / "log.json"
        fake = folder / "claude"
        fake.write_text(FAKE.format(python=sys.executable, ask=ASK, log=str(log), error=error))
        fake.chmod(0o755)
        (folder / "usage.txt").write_text(USAGE.format(session=10, week=10))
        task = folder / "T-001.md"
        task.write_text("do this")
        done = subprocess.run(
            [sys.executable, str(ROOT / "tools/run_role.py"), "--setup", "3", "--role", role,
             "--workdir", str(folder), "--input", str(task), "--results", str(folder / "results")],
            env={**os.environ, "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"},
            capture_output=True, text=True, check=False)
        with (folder / "results/sessions.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        return done, rows, json.loads(log.read_text())

    def test_logs_tokens_and_cost(self):
        done, rows, (command, prompt) = self.run_role("coder")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["cache_read_tokens"], rows[0]["cost_usd"]), ("40", "0.3"))
        self.assertIn("claude-sonnet-5-6", command)
        self.assertIn("do this", prompt)
        self.assertNotIn("Read", command)

    def test_reviewer_uses_opus_and_cannot_edit(self):
        _, _, (command, _) = self.run_role("reviewer")
        self.assertEqual(command[command.index("--model") + 1], "claude-opus-5-6")
        self.assertEqual(command[command.index("--tools") + 1], "Read,Bash")

    def test_error_is_logged(self):
        done, rows, _ = self.run_role("coder", error=True)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(rows[0]["status"], "error")


    def test_unfinished_session_keeps_its_tokens(self):
        folder = Path(tempfile.mkdtemp())
        start = {"type": "message_start", "message": {"model": "claude-sonnet-5-6", "usage": {
            "input_tokens": 1000, "output_tokens": 1, "cache_read_input_tokens": 100000,
            "cache_creation_input_tokens": 3000,
            "cache_creation": {"ephemeral_1h_input_tokens": 1000}}}}
        delta = {"type": "message_delta", "usage": {"output_tokens": 500}}
        lines = [json.dumps({"type": "stream_event", "event": event})
                 for event in (start, delta, start)]
        fake = folder / "claude"
        fake.write_text(f"#!{sys.executable}\n{ASK}\nimport time\nprint({chr(10).join(lines)!r}, flush=True)\n"
                        "time.sleep(60)\n")
        fake.chmod(0o755)
        (folder / "usage.txt").write_text(USAGE.format(session=10, week=10))
        (folder / "T-001.md").write_text("x")
        done = subprocess.run(
            [sys.executable, str(ROOT / "tools/run_role.py"), "--setup", "3", "--role", "coder",
             "--workdir", str(folder), "--input", str(folder / "T-001.md"),
             "--results", str(folder / "results"), "--max-minutes", "0.03"],
            env={**os.environ, "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"},
            capture_output=True, text=True, check=False, timeout=30)
        self.assertEqual(done.returncode, 1, done.stderr)
        with (folder / "results/sessions.csv").open() as handle:
            row = next(csv.DictReader(handle))
        self.assertEqual((row["status"], row["input_tokens"], row["output_tokens"],
                          row["cache_read_tokens"]), ("timeout", "2000", "501", "200000"))
        # 2000*2 + 501*10 + 200000*0.1 + 4000*2.5 + 2000*4, per million
        self.assertAlmostEqual(float(row["cost_usd"]), 0.04701)


class Limits(unittest.TestCase):
    LIMITS = {"five_hour_percent": 70, "weekly_percent": 75, "start_reserve_percent": 5,
              "check_seconds": 0.2}

    def test_reads_percentages_and_ignores_other_models(self):
        usage = usage_limit.parse(USAGE.format(session=69.5, week=12))
        self.assertEqual((usage["five_hour"]["percent"], usage["weekly"]["percent"]), (69.5, 12))
        self.assertEqual(usage_limit.reached(usage, self.LIMITS), [])
        self.assertEqual(usage_limit.reached(usage, self.LIMITS, 5), ["five_hour"])

    def test_unknown_usage_is_an_error(self):
        with self.assertRaises(usage_limit.UsageUnknown):
            usage_limit.parse("You are currently using your subscription")

    def start(self, session: str, week: str):
        """Copy the tools, so the test can use its own limits."""
        folder = Path(tempfile.mkdtemp())
        for name in ("tools", "roles"):
            shutil.copytree(ROOT / name, folder / name)
        config = json.loads((ROOT / "setups.json").read_text())
        (folder / "setups.json").write_text(json.dumps({**config, "usage_limits": self.LIMITS}))
        fake = folder / "claude"
        fake.write_text(f"#!{sys.executable}\n{ASK}\nimport time\ntime.sleep(60)\n")
        fake.chmod(0o755)
        (folder / "usage.txt").write_text(USAGE.format(session=session, week=week))
        process = subprocess.Popen(
            [sys.executable, str(folder / "tools/run_role.py"), "--setup", "3", "--role", "coder",
             "--workdir", str(folder), "--input", str(folder / "usage.txt")],
            env={**os.environ, "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return folder, process

    def test_sessions_stopped_by_a_limit_are_left_out_of_the_summary(self):
        row = {"setup": "1", "model": "opus", "status": "limit", "cost_usd": "2",
               "input_tokens": "5", "output_tokens": "5", "cache_write_tokens": "0",
               "cache_read_tokens": "0"}
        self.assertEqual(len(summary.token_table([row], {"1": "All Opus"})), 2)
        self.assertIn("$0.00", summary.summarize([row], [], {"1": "All Opus"})[2])

    def test_does_not_start_near_a_limit(self):
        for session, week in (("65", "1"), ("1", "70")):
            with self.subTest(session=session):
                folder, process = self.start(session, week)
                process.communicate(timeout=30)
                self.assertEqual(process.returncode, 3)
                self.assertFalse((folder / "results/sessions.csv").exists())

    def test_stops_a_running_session_at_the_limit(self):
        folder, process = self.start("10", "10")
        time.sleep(1.5)
        (folder / "usage.txt").write_text(USAGE.format(session=70, week=10))
        _, errors = process.communicate(timeout=30)
        self.assertEqual(process.returncode, 3, errors)
        with (folder / "results/sessions.csv").open() as handle:
            self.assertEqual(next(csv.DictReader(handle))["status"], "limit")


class Check(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        (self.repo / "tests").mkdir()
        for name, text in {"app.py": "x = 1\n", "other.py": "y = 1\n",
                           "tests/test_app.py": "ok = 1\n", "pyproject.toml": "[a]\n"}.items():
            (self.repo / name).write_text(text)
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
        self.rules = json.loads((ROOT / "checks.json").read_text())

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True)

    def problems(self):
        return check.find_problems(self.repo, "HEAD", ["app.py"], self.rules)

    def test_allowed_change_passes(self):
        (self.repo / "app.py").write_text("x = 2\n")
        self.assertEqual(self.problems(), [])

    def test_bad_changes_fail(self):
        for name, text in {"tests/test_app.py": "ok = 2\n", "pyproject.toml": "[b]\n",
                           "other.py": "y = 2\n", "new.py": "z = 1\n",
                           "tests/new_test.py": "a = 1\n", "app.py": "x = 2  # noqa\n"}.items():
            with self.subTest(name):
                self.setUp()
                (self.repo / name).write_text(text)
                self.assertEqual(len(self.problems()), 1, self.problems())

    def test_cache_files_are_ignored(self):
        (self.repo / "__pycache__").mkdir()
        (self.repo / "__pycache__/app.pyc").write_text("x")
        self.assertEqual(self.problems(), [])

    def test_deleted_test_fails(self):
        (self.repo / "tests/test_app.py").unlink()
        self.assertEqual(self.problems(), ["protected file changed: tests/test_app.py"])

    def test_committed_change_is_seen(self):
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, text=True,
                              capture_output=True, check=True).stdout.strip()
        (self.repo / "other.py").write_text("y = 3\n")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "sneaky")
        self.assertEqual(len(check.find_problems(self.repo, base, ["app.py"], self.rules)), 1)

    def test_template_lists_files(self):
        self.assertEqual(check.allowed_files(ROOT / "templates/task.md"), ["src/example.py"])


class Summary(unittest.TestCase):
    def test_cost_per_finished_feature(self):
        sessions = [{"setup": "3", "cost_usd": "4"}, {"setup": "all", "cost_usd": "2"}]
        feature = {"setup": "3", "tasks": "4", "passed_first_try": "2", "passed_within_three": "3"}
        features = [{**feature, "hidden_passed": "5", "hidden_total": "5"},
                    {**feature, "hidden_passed": "4", "hidden_total": "5"}]
        lines = summary.summarize(sessions, features, {"2": "B", "3": "C"})
        self.assertIn("| 3. C | 1 of 2 | 50% | 75% | $6.00 | $6.00 |", lines)
        self.assertIn("| 2. B | 0 of 0 | - | - | $0.00 | - |", lines)


    def test_tokens_per_model(self):
        row = {"setup": "all", "model": "claude-opus-5-6", "status": "ok", "input_tokens": "1500",
               "output_tokens": "20", "cache_write_tokens": "", "cache_read_tokens": "5", "cost_usd": "1"}
        lines = summary.token_table([row, {**row, "setup": "3", "status": "timeout"}],
                                    {"1": "A", "3": "C", "4": "D"})
        self.assertIn("| 3. C | claude-opus-5-6 | 2 | 1 | 3,000 | 40 | 0 | 10 | $2.00 |", lines)
        self.assertIn("| 1. A | claude-opus-5-6 | 1 | 0 | 1,500 | 20 | 0 | 5 | $1.00 |", lines)


if __name__ == "__main__":
    unittest.main()
