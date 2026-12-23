# IDKWIADJT

Which mix of Claude Opus 5.6 and Claude Sonnet 5.6 builds the best app for the money? Four setups build the same few features of a test product, a robot warehouse simulator. The winner then builds a different product that is sold.

| File | What it is for |
|---|---|
| [PLAN.md](PLAN.md) | The setups, the rules and the steps |
| [RUNBOOK.md](RUNBOOK.md) | How to run the tests, step by step |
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
    ├── design/F3/        the design that setups 1, 3 and 4 share
    ├── setup1-run1-F3/   a fresh clone of the app for every feature build
    └── ...
```

## Set up the laptop once

Needs Git, Python 3.9 or newer, and Claude Code 2.1.259 or newer, signed in.

```bash
claude --version
python3 --version
python3 -m unittest discover tests
```

The app also needs `pytest`, `ruff` and `mypy`:

```bash
python3 -m pip install pytest ruff mypy
```

Then unpack `IDKWIADJT-app.zip` and `IDKWIADJT-hidden.zip` next to this repo.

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

## Run the tests

[RUNBOOK.md](RUNBOOK.md) has every step. Open Claude Code in this folder and tell it: "Follow RUNBOOK.md and start with the trial run."

`python3 tools/summary.py` prints the results so far: one table per setup, and the tokens per setup and model. For the trial, use `python3 tools/summary.py --results results/trial`.

`--dry-run` on `run_role.py` prints the command without starting a session. Costs are estimates, not a bill. If Claude's prices change, update `prices_per_million` in `setups.json`. They are used for sessions that did not finish.
