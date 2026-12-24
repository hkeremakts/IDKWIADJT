# Runbook

How to run the tests on the laptop. Written for Claude Code in this folder. Commands start from the root of this repo.

**Your job is to start the sessions, move files and write down results.** The setups do the work. Do not write app code, specs, tests or reviews yourself, do not fix their mistakes, and do not add hints to their input.

## Always

- Start every session of a setup with `tools/run_role.py`. A session can take 45 minutes, so run it in the background and wait for it to end.
- Start every command with `source ../IDKWIADJT-venv/bin/activate`. [START.md](START.md) creates this venv.
- One session at a time.
- Variables such as `$RUN` are lost between commands. Set them again each time.
- Exit code 3 means a usage limit is reached. See [When a limit is reached](#when-a-limit-is-reached).
- In `../IDKWIADJT-hidden/` only run `run_hidden.py`. Do not open the test files, `worlds.json` or `details/`.
- Keep your own messages short. They use the same plan as the tests.

## Before the first run

```bash
claude --version                              # 2.1.259 or newer
python3 -m unittest discover tests            # tests of the tools
python3 tools/usage_limit.py                  # must show two percentages
cd ../IDKWIADJT-app && python3 -m pytest -q && python3 -m ruff check . && python3 -m mypy . && git status --short && git log --oneline
```

The app must have one commit, `d20bc48`, and no changes. If anything here fails, stop and tell the user.

Write the output of `claude --version` and the date in `LOGBOOK.md`. From now on `setups.json`, `checks.json`, `roles/` and `TEST_PRODUCT.md` stay as they are. The only exception is `max_minutes`, which the user may change once between the trial and the main test.

## Order

1. **Trial:** F1, then F2, once with every setup. Add `--results results/trial` to every `run_role.py` command.
2. **Stop.** Show the user `python3 tools/summary.py --results results/trial` and how much of the weekly limit the trial used. Also show the longest session of each role and every `timeout` from `results/trial/sessions.csv`. The user sets the time limit for the main test and decides whether to go on.
3. **Main test:** F5 with setup 1, then 3, then 4, then 2. Then F3 and F4 in the same way. Then everything again as repeat 2.

## 1. Design a feature

Setups 1, 3 and 4 share one design, made once per feature. The repeats use the same design.

```bash
F=F3
git clone ../IDKWIADJT-app ../IDKWIADJT-runs/design/$F
python3 tools/run_role.py --setup all --role planner --feature $F \
  --workdir ../IDKWIADJT-runs/design/$F --input ../IDKWIADJT-app/briefs/$F.md templates/task.md
git -C ../IDKWIADJT-runs/design/$F add -A
git -C ../IDKWIADJT-runs/design/$F commit -m "$F design"
```

Setup 2 designs for itself: use `--setup 2` and the folder of its own build instead of `design/$F`. It makes a new design for each repeat.

**The user reads each outline** (`outline/$F.md`) before it is used. Show where it is and wait. If the outline has a question that `RULES.md` does not answer, ask the user. The answer is the same for all setups:

- Add it to the section of the feature in `TEST_PRODUCT.md`, and save it in `answers/$F.md` in this repo.
- Give `answers/$F.md` to the planner of setup 2 as an extra `--input` file, in every repeat. The clones only have the older `RULES.md`, so setup 2 would not see the answer otherwise.
- If the answer changes the shared outline or its tasks, tell the user before anything is built.

## 2. Build a feature

```bash
S=3; N=1; F=F3
RUN=../IDKWIADJT-runs/setup$S-run$N-$F
git clone ../IDKWIADJT-runs/design/$F "$RUN"      # setup 2: git clone ../IDKWIADJT-app "$RUN", then design
```

Then for each file in `$RUN/tasks/`, in the order of "Depends on":

```bash
T=T-001

# a. Spec and tests
python3 tools/run_role.py --setup $S --repeat $N --role spec_writer --feature $F --task $T \
  --workdir "$RUN" --input "$RUN/outline/$F.md" "$RUN/tasks/$T.md"
git -C "$RUN" add -A && git -C "$RUN" commit -m "$T spec and tests"
BASE=$(git -C "$RUN" rev-parse HEAD)

# b. Code, attempt 1
python3 tools/run_role.py --setup $S --repeat $N --role coder --feature $F --task $T --attempt 1 \
  --workdir "$RUN" --input "$RUN/tasks/$T.md"
git -C "$RUN" add -A && git -C "$RUN" commit --allow-empty -m "$T attempt 1"

# c. Automatic checks
python3 tools/check.py --workdir "$RUN" --base "$BASE" --task "$RUN/tasks/$T.md" > /tmp/$T-check.txt; cat /tmp/$T-check.txt

# d. Review, only for medium and high risk
git -C "$RUN" diff "$BASE" > /tmp/$T.diff
python3 tools/run_role.py --setup $S --repeat $N --role reviewer --feature $F --task $T --attempt 1 \
  --workdir "$RUN" --input "$RUN/tasks/$T.md" /tmp/$T.diff /tmp/$T-check.txt
```

- **High risk:** use `--role high_risk_reviewer` in step d.
- **Checks fail, the coder session fails, or the review says REVISE:** go back to step b with the next `--attempt` number and add the output of the checks or the review as a second input file. The old code stays. `BASE` stays the same.
- **After three failed attempts** the task is marked failed. Continue as described under "Attempts" in `PLAN.md`.
- **A failed task whose own test is wrong:** first run the app to confirm that the coder is right. Then, if other tasks depend on it, start one session outside the setup. It always uses `--setup 1`, because that makes it Opus, and the results folder shows which setup it belongs to:
  `python3 tools/run_role.py --setup 1 --repeat $N --role spec_writer --feature $F --task $T --results results/unblock/setup$S --workdir "$RUN" --input templates/unblock.md "$RUN/outline/$F.md" "$RUN/tasks/$T.md" <last report of the coder>`
  Check with `git diff` that only the test (and the task file) changed, run `tools/check.py`, commit it as "$T unblocked" and continue with the next task. Do not start another attempt or a review for the failed task. If the session changes nothing or the suite still fails, ask the user.
- **A spec session that stops because of a contradiction:** ask the user.
- **A planner, spec writer or reviewer that does not finish** (exit code 1, for example out of time): this is not a failed attempt of the coder. Undo its changes as in step 1 of [When a limit is reached](#when-a-limit-is-reached), for the design in its own folder, and run the same command once more. If it fails again, stop and ask the user. Both sessions stay in the log and count toward the cost of the setup.

When all tasks are done, run the final review once. It is logged but nothing is fixed afterwards:

```bash
git -C "$RUN" diff $(git -C "$RUN" rev-list --max-parents=0 HEAD) > /tmp/$F.diff
python3 tools/run_role.py --setup $S --repeat $N --role final_reviewer --feature $F \
  --workdir "$RUN" --input "$RUN/outline/$F.md" /tmp/$F.diff
```

## 3. Score it

```bash
python3 ../IDKWIADJT-hidden/run_hidden.py --workdir "$RUN" --feature $F
```

- F5 can take 11 minutes. Do not run anything else on the laptop at the same time.
- Add one row to `results/features.csv` (trial: `results/trial/features.csv`, with the same first line). For F5, write the number of warehouses within the limit and the steps in `notes`.
- The setup never sees this result and gets no further attempt.
- Commit and push `results/` and `LOGBOOK.md`. Do not push anything else.

## When a limit is reached

`run_role.py` ends with exit code 3. This is not a failed attempt.

1. Undo what the stopped session changed. Everything before it is committed. Check that `$RUN` is a folder inside `../IDKWIADJT-runs/` first:
   `git -C "$RUN" reset --hard && git -C "$RUN" clean -fd`
2. **5-hour limit:** run the same command again with `--wait`, in the background. It starts by itself after the reset.
3. **Weekly limit:** write down where you stopped in `LOGBOOK.md`, tell the user the time of the reset, and stop.

Never raise the limits and never start a session of a setup in another way.
