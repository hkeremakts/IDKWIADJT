# IDKWIADJT

Which mix of Claude Opus 5.6 and Claude Sonnet 5.6 builds the best app for the money? Four setups build the same few features of a test product, a robot warehouse simulator. The winner then builds a different product that is sold.

| File | What it is for |
|---|---|
| [PLAN.md](PLAN.md) | The setups, the rules and the steps |
| [LOGBOOK.md](LOGBOOK.md) | What was done, decided and learned |
| [TEST_PRODUCT.md](TEST_PRODUCT.md) | Rulebook of the test product, the same for all setups |
| [PRODUCT.md](PRODUCT.md) | What we sell, and the checklist before the first sale |
| `setups.json` | Which model does which job in each setup |
| `checks.json` | Protected files, forbidden markers and test commands |
| `roles/` | Instructions for each job, the same for both models |
| `templates/task.md` | Template for a task |
| `tools/` | Run a job, check an attempt, add up the results |
| `results/` | Tokens, cost and test results |

## Folders on the laptop

```
claudeapps/
├── IDKWIADJT/            this repo
├── IDKWIADJT-app/        frozen starting code of the test product
├── IDKWIADJT-hidden/     hidden tests, never shown to a setup
└── IDKWIADJT-runs/
    ├── setup1-run1/      a fresh clone of the app for every run
    └── ...
```

## Set up the laptop once

Needs Git, Python 3.9 or newer, and Claude Code 2.1.259 or newer, signed in.

```bash
claude --version
python3 --version
python3 -m unittest discover tests
```

The app also needs `pytest`, `ruff` and `mypy` if it is written in Python. For another language, change the commands in `checks.json` and `setups.json`.

## Usage limits

The tests stop at 70% of the 5-hour limit and 75% of the weekly limit, so the rest of the plan stays free. This counts everything on the account. See where you are, without using tokens:

```bash
python3 tools/usage_limit.py
```

This must show two percentages before the first run. `run_role.py` does the same check before and during every session:

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Session finished | Continue |
| 1 | Session failed or ran out of time | Counts as an attempt |
| 2 | Usage could not be read, or a wrong option | Fix it. Nothing was started |
| 3 | Limit reached | Not an attempt. Undo the changes of this session and run the same command again after the reset |

With `--wait` it waits for the 5-hour limit by itself. It never waits for the weekly limit.

## One task, step by step

Run these from the root of this repo. The example is setup 3, first run.

```bash
RUN=../IDKWIADJT-runs/setup3-run1

# 1. Fresh copy of the app, once per run
git clone ../IDKWIADJT-app "$RUN"

# 2. Complete the spec and write the tests, then save them as the starting point
python3 tools/run_role.py --setup 3 --role spec_writer --feature F01 --task T-001 \
  --workdir "$RUN" --input "$RUN/outline/F01.md" "$RUN/tasks/T-001.md"
git -C "$RUN" add -A && git -C "$RUN" commit -m "T-001 spec and tests"
BASE=$(git -C "$RUN" rev-parse HEAD)

# 3. Write the code
python3 tools/run_role.py --setup 3 --role coder --feature F01 --task T-001 \
  --workdir "$RUN" --input "$RUN/tasks/T-001.md"

# 4. Automatic checks. If they fail, save the output to a file and
#    repeat step 3 with --attempt 2 and that file as a second input
python3 tools/check.py --workdir "$RUN" --base "$BASE" --task "$RUN/tasks/T-001.md"

# 5. Review, for medium and high risk
git -C "$RUN" add -A && git -C "$RUN" diff --cached "$BASE" > /tmp/T-001.diff
python3 tools/run_role.py --setup 3 --role reviewer --feature F01 --task T-001 \
  --workdir "$RUN" --input "$RUN/tasks/T-001.md" /tmp/T-001.diff
```

For high risk, use `--role high_risk_reviewer`. Answers are saved in `results/output/`, which is not committed.

After a feature is finished, run its hidden tests, add a row to `results/features.csv` and print the totals:

```bash
python3 tools/summary.py
```

This prints two tables: the results per setup, and the tokens per setup and model. For the trial, use `python3 tools/summary.py --results results/trial`.

Run the design that setups 1, 3 and 4 share once, with `--setup all --role planner`. Its cost is then added to all three setups.

For the trial run, add `--results results/trial` to every command, so it is not counted in the main test.

`--dry-run` prints the command without starting a session. Costs are estimates, not a bill. If Claude's prices change, update `prices_per_million` in `setups.json`. They are used for sessions that did not finish.
