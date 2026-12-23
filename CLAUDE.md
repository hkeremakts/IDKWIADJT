# Instructions for Claude in this repo

This repo compares four ways of building the same features with Opus 5.6 and Sonnet 5.6. The features belong to a test product, a robot warehouse simulator. The winning setup then builds a different product that is sold.

- On a new laptop, or when asked to start, begin with `START.md`.
- To run the tests, follow `RUNBOOK.md` exactly.
- Read `PLAN.md` and the newest entries of `LOGBOOK.md` before you start.
- The tests may use the Claude plan only up to 70% of the 5-hour limit and 75% of the weekly limit. Start every test session with `tools/run_role.py`, which checks this. Never go around the check or raise the limits. On exit code 3, stop or wait for the reset.
- After each work session, add an entry at the top of the entries in `LOGBOOK.md`. Do not rewrite old entries.
- When a decision changes the plan, update `PLAN.md` in the same commit.
- Run the tools' own tests after changing anything in `tools/`: `python3 -m unittest discover tests`
- Once the runs have started, do not change `setups.json`, `checks.json` or `roles/`. It would make the results impossible to compare.
- Never commit hidden tests, keys, passwords or customer data.
- Never open the test files, `worlds.json` or `details/` in `../IDKWIADJT-hidden/`, and never tell a setup anything about them. Only run `run_hidden.py`.
- App code does not belong here. Every setup works in its own folder outside this repo.
