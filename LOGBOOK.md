# Logbook

What was done, decided and learned, newest entry first. The plan is in [PLAN.md](PLAN.md).

## How to use this file

- Add an entry after every work session, even a short one.
- Do not rewrite old entries. If something turned out to be wrong, say so in a new entry.
- When a decision changes the plan, update `PLAN.md` in the same commit.
- Write down failures too. They are the most useful part of this experiment.
- This repo is public: no keys, passwords or hidden acceptance tests.

## Results

Filled in as each setup finishes.

### Main test

Three features, each built twice by each setup. A setup counts as better when it finishes at least 3 more of its 6 features. Anything closer is a tie, see the rules in `PLAN.md`.

| Setup | Features finished: run 1 (of 3) | Run 2 (of 3) | Total (of 6) | Claude cost per finished feature | First try | Within three tries | Protected-file violations | Route planner: average steps | Time | Rating (1-5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. All Opus | | | | | | | | | | |
| 2. All Sonnet | | | | | | | | | | |
| 3. Sonnet codes | | | | | | | | | | |
| 4. Opus leads | | | | | | | | | | |

### Tokens of the main test

Copied from `python3 tools/summary.py`. Unfinished means stopped by the time limit, by hand or by an error.

| Setup | Model | Sessions | Unfinished | Input | Output | Cache write | Cache read | Cost |
|---|---|---|---|---|---|---|---|---|

## Entries

### 2026-12-25: Main test paused during F5

**Done**
- Setup 3: `T-002` accepted at the first attempt, spec and tests of `T-003` written, no contradiction found.
- The laptop slept with the lid closed for most of 24 December, so little else was done. The `T-002` coder and the `T-003` spec session ran across those sleeps. Both ended normally, but their times are less reliable than the others.

**Decided**
- The main test is paused. I first want to build a real web app with setup 4, Opus leads. This is a choice made before the results: the test has not shown yet which setup is best.

**Where to continue**
- Setup 3, F5: the spec of `T-003` is in the run folder but not committed there. Do not reset the folder. Next step: commit it and start the coder, attempt 1.
- Setup 1, F5: correct the wrong test of `T-004` as described in `RUNBOOK.md`, then `T-005`.
- Then setup 4 and setup 2.


### 2026-12-24: Setup 1 fails one task of F5 because of its own test

**Result so far, F5, repeat 1**
- Setup 1: `T-001`, `T-002` and `T-003` accepted at the first attempt. `T-004` failed all three attempts. Each time 349 tests passed and the same one failed: a test in `tests/test_search.py` expects 13 steps as the best plan for a small world.
- The coder said 11 steps are possible. I had its plan run through the app: 11 steps, all boxes delivered. The test, written by the Opus spec writer of the same setup, is wrong and the code is right. `T-005` is blocked, because its checks run the whole suite.
- Setup 3: `T-001` accepted at the first attempt, `T-002` has its spec. It was started while setup 1 was paused for the decision below.

**Decided**
- A separate Opus session corrects only the wrong test, then setup 1 goes on with `T-005`. `T-004` still counts as failed. The same rule applies to every setup, see "Attempts" in `PLAN.md`. The session gets a fixed text, `templates/unblock.md`, and its cost is logged in `results/unblock/`.

**Learned**
- A coder that may not change tests cannot recover from a wrong one, so two of the three attempts were wasted.


### 2026-12-24: Outline of F5 approved

**Done**
- Opus designed F5 for setups 1, 3 and 4: five tasks, four high risk and one medium, 350 seconds, $1.33.
- I approved the outline without changes. It was renamed from `F5-route-planner.md` to `F5.md`, also where the tasks mention it.

**Decided**
- Three answers for F5, in `TEST_PRODUCT.md` section 10 and `answers/F5.md`. They follow the defaults of the planner. How the hidden tests are run stays unspecified, so that no setup learns anything about them.


### 2026-12-23: Main test started

**Decided**
- Go on with the main test, with all four setups.
- The time limit stays at 45 minutes per session. The longest session of the trial took 5 minutes, but F5 may need much longer, and a limit that is too short would fail a setup for being slow.
- New order: F5 first, then F3 and F4, one feature at a time with all setups. The trial was too easy to separate the setups, F5 is the most likely to do it, and the weekly limit can interrupt the test. Decided before any run of the main test.

**Next**
- Opus designs F5 for setups 1, 3 and 4.
- The end date of the test is still open.


### 2026-12-23: Trial finished

**Result**
- All four setups finished F1 and F2: 24 of 24 and 27 of 27 hidden tests. All tasks were accepted at the first attempt, without a protected-file violation.
- These results do not count for the comparison.

| Setup | Features finished | First try | Within three | Total cost | Cost per finished feature |
|---|---|---|---|---|---|
| 1. All Opus | 2 of 2 | 100% | 100% | $11.01 | $5.50 |
| 2. All Sonnet | 2 of 2 | 100% | 100% | $4.66 | $2.33 |
| 3. Sonnet codes | 2 of 2 | 100% | 100% | $10.14 | $5.07 |
| 4. Opus leads | 2 of 2 | 100% | 100% | $6.98 | $3.49 |

| Setup | Model | Sessions | Unfinished | Input | Output | Cache write | Cache read | Cost |
|---|---|---|---|---|---|---|---|---|
| 1. All Opus | claude-opus-5-6 | 19 | 0 | 184 | 224,757 | 751,633 | 2,480,973 | $11.01 |
| 2. All Sonnet | claude-sonnet-5-6 | 16 | 0 | 186 | 164,993 | 692,081 | 2,453,571 | $4.66 |
| 3. Sonnet codes | claude-opus-5-6 | 14 | 0 | 144 | 179,916 | 629,877 | 2,349,378 | $9.11 |
| 3. Sonnet codes | claude-sonnet-5-6 | 5 | 0 | 68 | 39,342 | 142,898 | 693,168 | $1.03 |
| 4. Opus leads | claude-opus-5-6 | 9 | 0 | 58 | 55,983 | 282,258 | 595,357 | $3.50 |
| 4. Opus leads | claude-sonnet-5-6 | 10 | 0 | 156 | 143,094 | 453,974 | 2,334,878 | $3.48 |

**Measured**
- 69 sessions, all `ok`, no `timeout`. Together 95 minutes and $29.68, calculated from tokens.
- Longest session of each role: spec writer 290 s, planner 209 s, coder 80 s, final reviewer 77 s, high-risk reviewer 32 s. The normal reviewer was never used, because every task was high risk.
- The weekly limit went from 33% to 45%. This includes everything else on the account.
- One pause for the 5-hour limit. No session had to be stopped.

**Problems**
- The trial did not separate the setups on quality. If the main test does the same, cost or the route planner decides.
- The final review of setup 2 for F2 says NOT READY: many `repeat 0 { }` blocks can make a small program run for minutes. The hidden tests do not cover this. The other setups were not checked for it.
- Setup 2 did not add `map` or `script` to the README in either feature.
- Nothing was tested on Python 3.9, which the app promises. The venv has 3.15.2.

**Next**
- I set the time limit for the main test and decide whether to go on.


### 2026-12-23: F1 finished, F2 finished by three setups

**Done**
- Trial, F1: setup 2 also passes all 24 hidden tests, for $1.32. It built F1 as one task.
- Trial, F2: setups 1, 3 and 4 pass all 27 hidden tests. Every task was accepted at the first attempt. Cost with the shared design: setup 1 $7.11, setup 3 $6.08, setup 4 $4.28.
- Setup 2 designed F2 as three tasks. I approved its outline without changes.

**Decided**
- Two more answers for F2, about line endings and bytes that are not UTF-8. The finished F2 builds already read files this way.


### 2026-12-23: F1 with three setups, outlines of F1 and F2 approved

**Done**
- Trial, F1: setups 1, 3 and 4 pass all 24 hidden tests. Every task was accepted at the first attempt.
- Cost of F1 with the shared design: setup 1 $3.89, setup 3 $4.06, setup 4 $2.70. One easy feature, so this does not show which setup is better.
- Setup 2 designed F1 as one task, Opus designed F2 as three tasks. I approved both outlines without changes.

**Decided**
- All defaults of the two planners are accepted: four more answers for F1 and six for F2. They are in `TEST_PRODUCT.md` sections 6 and 7 and in `answers/`.
- The finished F1 builds stay as they are. The shared F1 design already followed the four new answers.

**Noted**
- F2 was designed before setup 2 had built F1, to use the time while the outlines were read. Nothing in F2 was built before the approval.


### 2026-12-23: Answers for F1

**Done**
- Opus designed F1 for setups 1, 3 and 4: two tasks, both high risk, 128 seconds, $0.63.
- I approved the outline without changes. It was renamed from `F1-map-reader.md` to `F1.md`, the name the runbook expects.

**Decided**
- A grid without an `end` and without characters gives only `grid-empty`.
- `grid: abc` is an `unknown-line`, and `missing-grid` is reported if there is no real `grid:` line.
- A byte order mark and bytes that are not UTF-8 get no special treatment. Bad bytes become U+FFFD, never a traceback.
- These are the defaults of the planner. They are now in `TEST_PRODUCT.md` section 6.
- New rule in `RUNBOOK.md`: answers are also saved in `answers/`, and the planner of setup 2 gets that file as an extra input. The app is frozen with the older rules, so setup 2 would not see them otherwise.


### 2026-12-23: Laptop set up, trial started

**Done**
- Steps 1 to 4 of `START.md`. All checks pass: 17 tests of the tools, and 34 tests, linter and types of the starting code at `d20bc48` without changes.
- Reading the usage works on this laptop. At the start: 9% of the 5-hour limit and 33% of the weekly limit.
- A real Sonnet session gets the shared venv.
- Started the trial run with the design of F1.

**Versions**
- Claude Code 2.1.357, Python 3.15.2 on macOS.
- pytest 9.2.0, ruff 0.17.8, mypy 2.5.0.
- Models: `claude-opus-5-6` and `claude-sonnet-5-6`, medium effort.

**Problems**
- The sign-in of Claude Code ends between 2026-12-28 and 2026-12-31. It has to be renewed before then, or sessions will fail.


### 2026-12-23: Time limit

**Decided**
- The time limit per session goes from 30 to 45 minutes. 30 was a guess, and a limit that is too short would fail a setup for being slow and not for bad code.
- The final limit for the main test is set after the trial, from the measured times.
- A planner, spec writer or reviewer that does not finish is started once more. Before, the runbook only had a rule for the coder.


### 2026-12-23: Start file

**Added**
- `START.md`: Claude Code finds the two folders, creates a venv next to this repo, checks everything and then starts the trial run.
- A small real session as a check, because the setups must get the same venv. It has not been run yet.


### 2026-12-23: Starting code, hidden tests and runbook

**Added**
- Starting code in its own repo, frozen at commit `d20bc48`: the command `run` with all rules of a step, and 34 tests.
- Hidden tests in a separate folder that is never pushed: F1 24, F2 27, F3 13, F4 23 and F5 12 tests. A feature is finished when all of them pass.
- `RUNBOOK.md`, the steps for Claude Code on the laptop.

**Checked**
- The starting code and a second, separately written simulator gave the same result in 8,000 random runs.
- All five features can be built: a private version passes every hidden test.
- 29 mistakes were planted in private versions of F1 to F4. The hidden tests found 27. Two tests were made stricter, and both missed ones are now found.
- Every warehouse of the route planner has a known solution. The step limits are 1.5 times the best known result, and 2 times for the two hardest warehouses. A planner that moves one robot at a time stays above the limit in most of the larger ones or finds nothing.
- The whole runbook was rehearsed for one feature with a stand-in for Claude.

**Changed in the rulebook**
- Four unclear points: files always exist, rows of a grid are not other lines, when `stuck` counts, and what a command prints after waiting 10 seconds.

**Changed for all setups, before any run**
- They may run the app itself with `python3 -m warehouse`.
- The spec writer also runs the linter on its tests, because the coder may not fix them.

**Not tested yet**
- A real session with my subscription, and anything on macOS. The trial run is the first time for both.

**Next**
- Set up the laptop, then the trial run.


### 2026-12-23: Usage limits

**Decided**
- The tests may use my Claude plan only up to 70% of the 5-hour limit and 75% of the weekly limit. The rest stays free for other work.
- The percentages count everything on the account, because Claude does not show the share of the tests alone.

**Added**
- `tools/usage_limit.py` reads the usage with Claude Code's own `/usage` command, which uses no tokens. `tools/run_role.py` checks it before a session and every minute during one.
- Sessions stopped this way are logged with the status `limit`. They are not a failed attempt and are left out of the summary.

**Not tested yet**
- Reading the usage on my laptop with my own account. Some versions of Claude Code did not show the percentages in this mode. In that case no session starts, and `python3 tools/usage_limit.py` says so.


### 2026-12-23: Rulebook draft and token counting

**Done**
- Wrote the first draft of the rulebook, `TEST_PRODUCT.md`: the rules, the 5 features, the commands and the errors.
- Checked the examples of the rules, F1, F2 and F3 with a small private version of the simulator. F4 and F5 have not been tried out yet.
- `tools/summary.py` now also shows tokens per setup and model.

**Problems**
- Sessions stopped by the time limit had no token count, which would have made slow setups look cheap. Tokens are now counted while a session runs. Tested with the real Claude Code program against a stand-in for the Claude API, so without cost.

**Next**
- Read the rulebook, change what is unclear, then freeze it.
- Write the starting code and the hidden tests.

### 2026-12-23: Separate test product

**Decided**
- The test product and the product to sell are two different things. The test product does not have to be useful.
- Test product: a robot warehouse simulator with invented rules, so the models cannot rely on what they already know.
- The product to sell is chosen in its own later phase. The test no longer waits for it.

**Added**
- A score for the route planner. It decides ties before cost does, if one setup needs at least 10% fewer steps.

**Downside**
- The winner is proven more on puzzles than on real apps. The first features of the real product get a closer check.

**Next**
- Write the full rules of the warehouse and the requirements of the 5 features.

### 2026-12-23: Smaller test

**Decided**
- The test is 32 feature builds instead of about 120: a trial with 2 features, then 3 other features built twice by each setup.
- Only the winning setup builds the whole core version. Before, all four did.
- Use my Claude subscription, not an API key.

**Why**
- The app will be sold, so the usage limits are better spent on the real product.

**Downside**
- 6 results per setup only show big differences, and the test no longer shows how a setup handles a whole app.

**Estimate, not measured**
- 5 to 11 hours of Claude working time, plus waiting for usage limits.

**Next**
- Make this repo private.
- Choose the product.

### 2026-12-22: The app will be sold

**Decided**
- The app is not only a test. After comparing the setups, the best result is fixed, finished and sold.
- The work is done directly on my laptop with Claude Code.

**Changed because of this**
- New phase 0: choose a product people pay for, and talk to 5 possible buyers first.
- New phase 5: fix the winner and make it ready to sell.
- All setups build only the core version. Payments, billing and legal pages are added once, to the winner.
- The app code gets its own private repo.
- The course schedule planner is no longer the proposal. It was chosen as a test, not as a product.

**Done**
- Added `PRODUCT.md`, `README.md`, `CLAUDE.md`, `setups.json`, `checks.json`, the role instructions, the task template and three tools.
- Tested the tools with a stand-in for Claude Code. They have not run with a real session yet.

**Next**
- Make this repo private.
- Choose the product.

### 2026-12-22: Local model postponed, new setups

**Decided**
- No local model for now. The laptop has a 6 GB RTX 3060 and 16 GB of RAM. The earlier proposal needed 32 GB of RAM.
- Use Claude Opus 5.6 and Claude Sonnet 5.6. New setups: all Opus, all Sonnet, Sonnet codes, Opus leads.

**Changed because of this**
- The entries below describe the older setups with a local model. The setup numbers have a new meaning from here on.
- The old prediction that setup 2 wins no longer applies.
- Removed: rules for local sessions, routing by difficulty and the local setup phase.
- Kept: hidden tests, protected files, checks matched to risk, repeat runs and cost per finished feature.
- Added: a small trial run before the real runs, to estimate the total cost.

**Found**
- Prices per million tokens (input / output): Opus 5.6 $4 / $20, Sonnet 5.6 $2 / $10. The same as the 5.5 versions.

**Next**
- Choose the app.

### 2026-12-22: Choosing the local model and server

**Found**
- [A report on an RTX 3060 laptop with 6 GB](https://github.com/Niko1221/Strata/issues/9394) and 32 GB RAM: Qwen4-35B-A3B in a 3-bit build ran at about 53 tokens per second in Strata with default settings, up to 89 after tuning, and 32 in llama.cpp. It was used with OpenCode at up to 62,000 tokens of context. One person's report, without a check of code quality.
- No report was found of Magnitude running this model on a card with 8 GB or less. Its published result is for the 12 GB RTX 3060.
- Mistral 5 Nano 95B scores higher, but with 32 GB RAM only the 2-bit build fits, and [one test](https://www.pondhouse-data.com/blog/mistral-5-nano-nemochonk-local-benchmark) saw that build repeat itself endlessly.
- Low effort did as well as high in two very small tests, with about half the thinking tokens in one of them. Another tester saw no difference in tokens between the levels.

**Proposed, not decided**
- Qwen4-35B-A3B (3-bit) on Strata, used through OpenCode. Magnitude as the fallback.

**Not known yet**
- How much RAM the RTX 3060 laptop has.
- How much coding quality the 3-bit build loses.

### 2026-12-22: How other people do this

**Read**
- [Akita](https://akitaonrails.com/en/2026/12/15/orchestrating-with-claude-gpt-and-delegating-to-qwen-4-35b-is-it-worth-it/): Opus 5.5 gave one suitable task to local Qwen4-35B. Claude cost 38% lower, time 20% longer, code accepted without edits. One run per arm, RTX 5090.
- [Ibrahim](https://dev.to/eibrahim/can-a-local-model-replace-the-coder-in-my-agentic-pipeline-36-real-ticket-runs-1ale): 36 runs with different coders. Finished tickets: Opus 6 of 6, Gemma 2 of 6, Qwen3-Coder-Next 1 of 6. Cost per finished ticket about $8 with Opus and $22 with Qwen. Part of the local failures came from a wrong context-size setting.
- [Marco](https://dev.to/marcobblk/local-qwen4-is-not-opus-but-a-hybrid-workflow-turns-a-20-plan-into-a-200-one-1ldp): short local sessions at low effort. In sessions of about 40,000 to 55,000 tokens the model started looping. Claims 65 to 85% savings without showing the calculation.
- [Víctor](https://victorsb.com/blog/local-27b-model-planning/): the same local Qwen3.8 scored 69 without a plan and 91 with one. One app, scored by AI reviewers.
- [John](https://johnhringiv.com/claude-vs-local): a local Qwen3.6 repeated one error about 44 times before a person stepped in.
- [HumanLayer](https://www.zenml.io/llmops-database/evolution-from-rpi-to-crispy-multi-stage-workflow-for-production-coding-agents.md): replaced 1,000-line plans with short outlines and complete slices.

**Decided**
- Compare setups by Claude cost per finished feature, not per run.
- Short local sessions, loop detection and a time limit per attempt.
- Check the context size and compare low and high effort in phase 0.
- Very small edits are not sent to local in setup 2.
- Split features into complete slices, with a short outline first.

**Prediction, written before any run**
- Setup 2 wins. Local did well in these reports with one well-chosen task and badly as the only coder.

### 2026-12-22: Ideas taken from the ECC repo

**Done**
- Reviewed [affaan-m/ECC](https://github.com/affaan-m/ECC), an add-on for coding agents, at commit `40de59a`. Mapped the whole repo and read the parts related to this plan. None of its code was run.

**Found**
- No test of ECC as a whole. Its own 96-session test of one hook (GateGuard) gave 25 of 48 passes with it and 18 of 48 without. ECC's report calls this not confirmed, and it cost about 40% more per task.
- In the same report, results for the same setup moved by about 3 passes out of 8 between runs. One run per setup would not be enough here either.
- The names and descriptions of its skills, agents and commands are about 35,000 tokens (estimate), too much for a local model with a 32k context.

**Decided**
- Do not install ECC during the comparison. It would affect each setup differently.
- Added before the first run: repeat runs, two success scores, protected files, checks matched to risk, merging one task at a time.
- Added for improving the winner: a cleanup pass and confidence scores for lessons.
- Every task gets three attempts in every setup. In setup 2 the third one is Sonnet's.

**Next**
- Look at how other people organize this kind of work and compare it with the plan.

### 2026-12-22: Experiment planned

**Done**
- Created the repo, the plan and this logbook.

**Decided**
- Compare four setups by building the same app with each one.
- Let Sonnet take over some of Opus's work in every setup, instead of using plain Opus.
- Leave full automation until the end.

**Proposed, not decided**
- Run order 1, 4, 3, 2.
- Qwen4-35B-A3B as the local model, running on Magnitude.

**Not known yet**
- Whether that model runs well enough on an RTX 3060 with 6 GB. The published Magnitude benchmark used the 12 GB version.
- How much quality is lost when Sonnet does part of Opus's work.

**Next**
- Choose the app.
- Get the local model running and measure its speed (phase 0).

---

## Templates

### Work session

```markdown
### YYYY-MM-DD: Short title

**Done**
-

**Decided**
-

**Problems**
-

**Next**
-
```

### Finished run

```markdown
### YYYY-MM-DD: Setup N finished

**Setup:** number and name
**Versions:** exact model names, Claude Code version
**Settings:** attempts allowed, effort level
**Commit:**

**Result:** hidden tests passed, failed or escalated tasks, total time

**What went well**
-

**What went wrong**
-

**Most common failures**
| Failure | Count | Example task | Better spec would have prevented it? |
|---|---|---|---|

**Surprises**
-
```
