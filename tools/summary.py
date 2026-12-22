#!/usr/bin/env python3
"""Add up the results per setup and print the numbers for the logbook.

Reads results/sessions.csv (written by run_role.py) and results/features.csv
(one row per finished or failed feature, filled in by hand after the hidden tests).
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def percent(part: float, whole: float) -> str:
    return f"{100 * part / whole:.0f}%" if whole else "-"


def summarize(sessions: list[dict], features: list[dict], names: dict) -> list[str]:
    cost: dict = defaultdict(float)
    for row in sessions:
        # Rows of the shared design use "all". It is added to setups 1, 3 and 4.
        for setup in ("1", "3", "4") if row["setup"] == "all" else (row["setup"],):
            cost[setup] += float(row["cost_usd"] or 0)
    lines = [
        "| Setup | Features finished | First try | Within three | Total cost | Cost per finished feature |",
        "|---|---|---|---|---|---|",
    ]
    for setup in sorted(names):
        rows = [row for row in features if row["setup"] == setup]
        done = sum(1 for row in rows if int(row["hidden_total"]) > 0
                   and row["hidden_passed"] == row["hidden_total"])
        tasks = sum(int(row["tasks"]) for row in rows)
        first = sum(int(row["passed_first_try"]) for row in rows)
        three = sum(int(row["passed_within_three"]) for row in rows)
        each = f"${cost[setup] / done:.2f}" if done else "-"
        lines.append(
            f"| {setup}. {names[setup]} | {done} of {len(rows)} | {percent(first, tasks)} | "
            f"{percent(three, tasks)} | ${cost[setup]:.2f} | {each} |"
        )
    return lines


def main() -> int:
    config = json.loads((ROOT / "setups.json").read_text(encoding="utf-8"))
    names = {key: value["name"] for key, value in config["setups"].items()}
    results = ROOT / "results"
    print("\n".join(summarize(read(results / "sessions.csv"), read(results / "features.csv"), names)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
