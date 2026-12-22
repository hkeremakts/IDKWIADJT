#!/usr/bin/env python3
"""Check one attempt: allowed files, protected files, switched-off checks, then the tests.

Example:

    python3 tools/check.py --workdir ../IDKWIADJT-runs/setup3-run1 --base BASE_COMMIT \
        --task ../IDKWIADJT-runs/setup3-run1/tasks/T-004.md

BASE_COMMIT is the commit the coder started from, after the tests were added.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADING = "## Files you may change"
CACHES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


def git(workdir: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args], cwd=workdir, text=True,
        capture_output=True, check=True,
    ).stdout


def changed_files(workdir: Path, base: str) -> list[str]:
    tracked = git(workdir, "diff", "--name-only", "--no-renames", "-z", base).split("\0")
    untracked = git(workdir, "ls-files", "--others", "--exclude-standard", "-z").split("\0")
    return sorted({name for name in tracked + untracked
                   if name and not CACHES.intersection(name.split("/"))})


def allowed_files(task: Path) -> list[str]:
    """Read the paths in backticks below the heading of a task file."""
    text = task.read_text(encoding="utf-8")
    if HEADING not in text:
        raise SystemExit(f"{task} has no section '{HEADING}'")
    section = text.split(HEADING, 1)[1].split("\n## ", 1)[0]
    return re.findall(r"`([^`]+)`", section)


def matches(name: str, patterns: list[str]) -> bool:
    return any(fnmatch(name, pattern) for pattern in patterns)


def added_lines(workdir: Path, base: str, name: str) -> list[str]:
    diff = git(workdir, "diff", "--no-renames", "--unified=0", base, "--", name)
    if diff:
        return [line[1:] for line in diff.splitlines()
                if line.startswith("+") and not line.startswith("+++")]
    path = workdir / name
    return path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []


def find_problems(workdir: Path, base: str, allowed: list[str], rules: dict) -> list[str]:
    problems = []
    for name in changed_files(workdir, base):
        if matches(name, rules["protected"]):
            problems.append(f"protected file changed: {name}")
            continue
        if not matches(name, allowed):
            problems.append(f"file outside the task changed: {name}")
        for line in added_lines(workdir, base, name):
            for marker in rules["switched_off_checks"]:
                if marker in line:
                    problems.append(f"check switched off in {name}: {line.strip()}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workdir", required=True, type=Path)
    parser.add_argument("--base", required=True)
    parser.add_argument("--task", required=True, type=Path)
    parser.add_argument("--rules", type=Path, default=ROOT / "checks.json")
    args = parser.parse_args()
    rules = json.loads(args.rules.read_text(encoding="utf-8"))

    problems = find_problems(args.workdir, args.base, allowed_files(args.task), rules)
    if problems:
        print("FAILED: rules")
        print("\n".join(f"- {problem}" for problem in problems))
        return 1
    for command in rules["commands"]:
        done = subprocess.run(command, cwd=args.workdir, text=True, capture_output=True, check=False)
        if done.returncode != 0:
            print(f"FAILED: {' '.join(command)}")
            print("\n".join((done.stdout + done.stderr).splitlines()[-60:]))
            return 1
    print("PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
