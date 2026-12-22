# Plan

Compare four ways of splitting coding work between Opus, Sonnet and a local model. Each setup builds the same app from the same architecture, and the results decide which workflow gets automated.

- **Status:** planning, nothing has been run yet
- **Last updated:** 2026-12-22
- **History and results:** [LOGBOOK.md](LOGBOOK.md)

Items marked **(proposed)** are not decided yet. They are collected under [Open decisions](#open-decisions).

## Questions to answer

1. How close does a local model get to Sonnet on the same tasks?
2. Do small tasks written for the local model beat Sonnet-sized tasks?
3. How much Claude usage does each setup save, and what does it cost in quality and time?
4. Does moving some of Opus's work to Sonnet hurt the result?

## The four setups

| Setup | Who codes | Task style |
|---|---|---|
| 1 | Sonnet | Written for Sonnet |
| 2 | Sonnet + local | Divided by difficulty |
| 3 | Local | Small, written for local |
| 4 | Local | Written for Sonnet, same tasks as setup 1 |

What each comparison shows:

| Compare | Shows |
|---|---|
| 1 and 4 | Sonnet against local on identical tasks |
| 3 and 4 | Whether small tasks help the local model |
| 1 and 2 | What sending the easier tasks to local saves |
| 2 and 3 | What Sonnet adds as a second coder |

## Who does what

| Job | Model |
|---|---|
| Architecture and interfaces | Opus |
| Splitting tasks, and routing them in setup 2 | Opus |
| Listing edge cases for each task | Opus |
| Expanding the outline into full specs | Sonnet |
| Tests and review for tasks **local** codes | Sonnet, sending risky changes to Opus |
| Tests and review for tasks **Sonnet** codes | Opus |
| Failure records | Sonnet |
| Final review of the whole app | Opus |

**Sonnet never tests or reviews its own code.** It would miss the same things twice.

**Exception for setups 1 and 4:** they share the same specs and tests, so Opus writes the tests and reviews both. Otherwise the comparison would also measure the reviewer. The side effect is that 3 and 4 differ in who tests and reviews as well as in task size, so read that comparison with care.

## Rules for a fair test

1. **One architecture.** Opus writes it once. It is frozen before the first run and used by all four setups.
2. **Hidden acceptance tests.** They are written before any run and are the main quality score. Keep them **outside this repo**: it is public, and the agents can read it.
3. **Separate folders.** Each setup works in its own fresh clone and never sees another setup's code.
4. **No shared lessons.** Every setup starts with empty lessons. The learning loop is tested separately, later.
5. **Same limits everywhere:** retries, review depth, effort levels and model versions. Write them down before the first run and do not change them midway.
6. **Routing rule first.** The rule for setup 2 is written before it starts.
7. **Log everything**, including failed and abandoned attempts.
8. **Repeat runs.** Every setup builds the same small set of features three times, see [Repeat set](#repeat-set). One run cannot show small differences.
9. **Same extras everywhere.** An improvement such as a cleanup pass or an add-on is either in all four setups or in none.

### Repeat set

- Choose 8 to 10 features of the app: some easy, some medium, some hard.
- Each feature can be built alone from the same frozen starting commit and has its own hidden tests.
- Each setup splits a feature into tasks in its own style, so results are compared per feature, not per task.
- Each setup builds every feature **three times**, always in a new session and a fresh clone.
- The routing rule for setup 2 describes **types** of tasks. It never names a feature from this set, otherwise setup 2 would be tuned to its own test.

With 10 features and 3 repeats there are 30 results per setup. That is still a small sample: differences below roughly **20 to 25 percentage points** can be luck and count as a tie.

### If the local model gets stuck

Every task gets at most **three attempts** in every setup.

- **Setup 2:** if local fails twice, Sonnet makes the third attempt, and this is logged.
- **Setups 3 and 4:** all three attempts are local. After that the task is marked failed and the run continues. If Opus or Sonnet fixed it, the result would no longer show what local can do. If a failed task blocks others, Opus writes the smallest replacement that unblocks them, and it still counts as failed.

### Rules for local sessions

Local models lose discipline in long sessions, so each attempt is short and has a hard stop:

- **New session for every attempt.** What the model needs is in files (spec, relevant code, last error), not in the chat history.
- **At most about 40,000 tokens of context.** If a task needs more, it is too big and must be split.
- **Low reasoning effort** to start with. Phase 0 compares it with high. Qwen4 has low, high and xhigh, but no medium.
- **Stop at the first green run.** When all checks pass, the attempt is over. No extra polishing.
- **Stop loops.** The same error twice in a row ends the attempt.
- **Time limit per attempt,** set in phase 0 from the measured speed.

Sonnet also gets a new session for every task and the same loop rule, so the comparison stays fair.

### How work is split

- **Complete slices.** Each feature goes through all layers (data, logic, interface) and works at the end. Not the whole database first, then all the logic.
- **Short outline first.** Opus writes at most two pages for a feature, and I read it before any specs are written.
- **The outline names** the rules that must always hold, what "done" means, and the checks for risky parts.
- **Setup 2 only:** edits under about 15 lines are not sent to local. Writing the spec costs more than the edit.

## Checks for every task

### Protected files

Agents sometimes weaken a check instead of fixing the code. The coder may not change:

- tests and test helpers, such as `conftest.py`
- settings for the tests, linter and type checker, **including `pyproject.toml`**
- the list of dependencies and its lock file
- the check scripts themselves

A script compares these files with the starting commit after every attempt. Any change fails the attempt. The script also fails code that newly switches a check off, for example with `# noqa`, `# type: ignore` or a skipped test. If a task really needs a new dependency or setting, Opus makes that change before the task starts.

### Checks matched to risk

Opus gives each task a risk level when it splits the work. The levels are the same in every setup.

| Risk | Examples | Checks |
|---|---|---|
| Low | One function with clear rules, no shared code | Automatic checks only |
| Medium | Several functions, or code that other parts use | Automatic checks, then the normal review |
| High | Login, permissions, money, deleting or changing stored data, the main algorithm | Automatic checks, then an Opus review |

Automatic checks are always: allowed files only, protected files unchanged, linter, types, the task's tests, then all existing tests.

### Merging

1. Merge one task at a time, in dependency order.
2. Update the task's branch to the latest main version first, then run **all** tests again.
3. If something breaks, do not merge. Send the task back with the conflict or the test output. This counts as an attempt.

## What to measure

| Metric | Notes |
|---|---|
| Hidden tests passed | Main quality score |
| **Claude cost per finished feature** | Main cost score, formula below |
| Passed on the first try | Shows how well the tasks fit the coder |
| Passed within three tries | Shows whether the setup gets there in the end |
| Spread between repeats | How much the three runs of the same feature differ |
| Average attempts per task | |
| Failed or escalated tasks | |
| Protected-file violations | How often the coder tried to change a check |
| Opus tokens, input and output | Kept separate from Sonnet |
| Sonnet tokens, input and output | |
| Total time | Local runs will be much slower |
| My rating, 1 to 5 | Code quality and how the app feels to use |

The two success scores:

$$
\text{First try} = \frac{\text{passed on attempt 1}}{\text{all tasks}} \times 100\%
$$

$$
\text{Within three} = \frac{\text{passed on attempt 1, 2 or 3}}{\text{all tasks}} \times 100\%
$$

A big gap between them means the retries are doing the work, so better specs could save time. In setup 2, also note how many of the third attempts were done by Sonnet.

The number of tasks differs between setups because the tasks differ in size. To compare setups, use the hidden tests passed per feature. The two scores above explain why a setup did well or badly.

Claude cost of a run, using the token prices on the day:

$$
C_{\text{run}} = C_{\text{shared}} + \sum_{m \in \{\text{Opus},\, \text{Sonnet}\}} \left( T_{\text{in},m}\, p_{\text{in},m} + T_{\text{out},m}\, p_{\text{out},m} \right)
$$

Shared work (the architecture, plus the common specs and tests of setups 1 and 4) is added in full to every setup that uses it.

A cheap setup that often fails is not cheap, so setups are compared by the cost of a **finished** feature:

$$
C_{\text{finished}} = \frac{\text{total Claude cost of the setup}}{\text{number of features that pass all hidden tests}}
$$

Savings compared with setup 1:

$$
\text{Saving} = \left( 1 - \frac{C_{\text{finished}}}{C_{\text{finished, setup 1}}} \right) \times 100\%
$$

Local tokens are logged separately at zero Claude cost. Check that the cost tool does not charge an unknown local model at Claude prices.

## Steps

### Phase 0: Local model

- [ ] Check how much RAM and free SSD space the RTX 3060 laptop has. The proposed model needs 32 GB RAM and about 30 GB of disk
- [ ] Install the local server and load the model with default settings first. Tune only if it is too slow
- [ ] Measure tokens per second and memory use on that machine, with a short prompt and with about 30,000 tokens of code
- [ ] Check that the coding tool and the server use the **same context size**. If the tool assumes more than the server has, sessions overflow without a clear error
- [ ] Compare low and high effort on three small tasks: tests passed, tokens used and time. Then fix one setting
- [ ] Set the time limit per attempt
- [ ] Connect it to a coding tool and finish one tiny task from start to finish

**Done when:** the local model can edit a file, run a test and fix a failure by itself.

### Phase 1: Shared material

- [ ] Choose the app
- [ ] Opus writes the architecture and interfaces, then freeze them
- [ ] Write the hidden acceptance tests and store them outside the repo
- [ ] Choose the repeat set and make its starting commit
- [ ] Write the automatic checks, including the protected-files script
- [ ] Test the checks on purpose: change a test, loosen `pyproject.toml`, add a `# noqa`. Each one must fail
- [ ] Update the planner manual (`OPUS_PLANNER.md`) to match this plan and add it to the repo
- [ ] Fix the limits, effort levels and model versions
- [ ] Prepare the Sonnet-sized tasks for setups 1 and 4

**Done when:** a new setup can start without any further decisions.

### Phase 2: Runs

Repeat set first, because it is smaller and shows problems early. Three runs of each:

- [ ] Setup 1
- [ ] Setup 4
- [ ] Check: use these two results to write the routing rule for setup 2
- [ ] Setup 3
- [ ] Setup 2

Then the whole app, once per setup. This shows integration problems and the total cost:

- [ ] Setup 1
- [ ] Setup 4
- [ ] Setup 3
- [ ] Setup 2

**Done when:** all four have a row in both results tables in the logbook.

### Phase 3: Compare

- [ ] Fill in the results and pick a winner
- [ ] Rerun the winner with Opus doing all the support work, to see whether using Sonnet for it hurts

### Phase 4: Improve the winner

Add one change at a time and rerun the repeat set, so it is clear what helped.

- [ ] Turn on the learning loop: record failures, turn repeated ones into lessons, use them in new specs
- [ ] Give every lesson a confidence score, see below
- [ ] Add a cleanup pass: after the tests pass, a new session removes unneeded code and all tests run again
- [ ] Try several attempts per task and keep the best one
- [ ] Give the local model examples of accepted code

#### Confidence of a lesson

| Event | Change |
|---|---|
| New lesson | Starts at 0.3 |
| The failure happens again without the lesson in the spec | +0.2 |
| The lesson was in the spec and the failure did not happen | +0.1 |
| The lesson was in the spec and the failure happened anyway | -0.2 |

- The score stays between 0 and 0.9.
- **0.5 or more:** used in every spec it fits.
- **From 0.2 to below 0.5:** only used when the task closely matches the original failure.
- **Below 0.2:** retired. It moves to an archive with the reason, and is not deleted.

These numbers are starting values, not measured ones. Adjust them after the first 20 lessons.

### Phase 5: Automate

- [ ] Write a script that picks the next task, runs it, checks it and asks for a review
- [ ] Keep two manual approvals: the plan at the start and the release at the end

## Open decisions

| Decision | Proposal |
|---|---|
| Which app to build | 30 to 60 tasks: some CRUD, some glue code, one real algorithm, little UI |
| Local model | Qwen4-35B-A3B in a 3-bit build (IQ3_XXS), if the laptop has 32 GB RAM. With 64 GB, also test Mistral 5 Nano 95B in 4-bit |
| Local server | Strata first, because it has been tested on the same 6 GB card. Magnitude as the fallback. My first idea was Magnitude, so this still has to be confirmed |
| Coding tool for the local model | OpenCode, which was used in the test on the same card |
| Order of runs | 1, 4, 3, 2 |
| Size of the repeat set | 10 features, 3 repeats. Drop to 8 features if local is too slow |
| Sonnet effort | Medium or high, the same in every setup |

## Risks

| Risk | What to do |
|---|---|
| The model does not fit or is too slow on 6 GB of VRAM | Phase 0 finds out before anything depends on it. Fall back to a smaller model |
| Local runs take days, and the repeat set adds more | Measure the speed in phase 0, run overnight, and use fewer features before using fewer repeats |
| The 3-bit build codes worse than the full model | Nobody has measured this for coding yet. If results are weak, run the same tasks on the full model through an API to see whether compression is the cause |
| Weak tests let bugs through | Opus lists the edge cases, and the hidden tests catch the rest |
| Writing specs costs more than writing the code | Track Opus tokens per task and make tasks larger if needed |
| Pieces pass alone but fail together | Add integration tests for each milestone |
