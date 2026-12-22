# Plan

Compare four ways of splitting coding work between Claude Opus 5.6 and Claude Sonnet 5.6. Each setup builds the same app, and the results decide which workflow gets automated.

- **Status:** planning, nothing has been run yet
- **Last updated:** 2026-12-22
- **History and results:** [LOGBOOK.md](LOGBOOK.md)

Running a local model is postponed, see [Later](#later).

## Questions to answer

1. How much quality is lost, and how much is saved, when Sonnet codes instead of Opus?
2. Does Sonnet need Opus at all, or can it plan and build the app alone?
3. How much of Opus's support work can Sonnet take over?

## The four setups

| Setup | Design and task split | Specs and tests | Code | Review of each task | Final review |
|---|---|---|---|---|---|
| **1. All Opus** | Opus | Opus | Opus | Opus | Opus |
| **2. All Sonnet** | Sonnet | Sonnet | Sonnet | Sonnet | Sonnet |
| **3. Sonnet codes** | Opus | Opus | Sonnet | Opus | Opus |
| **4. Opus leads** | Opus, plus a list of edge cases for each task | Sonnet | Sonnet | Sonnet, sending high-risk changes to Opus | Opus |

What each comparison shows:

| Compare | Shows |
|---|---|
| 1 and 3 | What changes when only the coder changes |
| 3 and 4 | Whether Sonnet can also write the specs and tests and do the reviews |
| 2 and 4 | What Opus adds by leading |
| 1 and 2 | The full gap between the two models |

**Separate sessions for separate jobs.** Specs and tests, code, and review are each done in a new session, in every setup. The reviewer sees the spec, the code and the test results, but not the coder's reasoning. In setups 2 and 4 Sonnet still checks work done by Sonnet, so it may miss the same things twice. The hidden tests show whether that happens.

## Prices

Per million tokens, from [Anthropic's price list](https://platform.claude.com/docs/en/about-claude/pricing) on 2026-12-22. Both models cost the same as their 5.5 versions.

| Model | Input | Output | Cache write (5 min) | Cache read |
|---|---|---|---|---|
| Opus 5.6 | $4 | $20 | $5 | $0.20 |
| Sonnet 5.6 | $2 | $10 | $2.50 | $0.10 |

Sonnet costs half as much per token, but it can use more tokens or more attempts. That is why setups are compared by the cost of a finished feature.

## Rules for a fair test

1. **One set of requirements.** All setups get the same description of the app and the same public interface (commands, endpoints and data formats). The hidden tests use only this interface.
2. **One Opus design.** Setups 1, 3 and 4 share the same Opus design and task split, written once and then frozen. Setup 2 makes its own.
3. **Hidden acceptance tests.** They are written before any run and are the main quality score. Keep them **outside this repo**: it is public, and the agents can read it.
4. **Separate folders.** Each setup works in its own fresh clone and never sees another setup's code.
5. **No shared lessons.** Every setup starts with empty lessons. The learning loop is tested separately, later.
6. **Same limits everywhere:** retries, effort level and model versions. Write them down before the first run and do not change them midway.
7. **Log everything**, including failed and abandoned attempts.
8. **Repeat runs.** Every setup builds the same small set of features three times, see [Repeat set](#repeat-set). One run cannot show small differences.
9. **Same extras everywhere.** An improvement such as a cleanup pass or an add-on is either in all four setups or in none.

### Repeat set

- Choose 8 to 10 features of the app: some easy, some medium, some hard.
- Each feature can be built alone from the same frozen starting commit and has its own hidden tests.
- Each setup builds every feature **three times**, always in new sessions and a fresh clone.
- Results are compared per feature, not per task.

With 10 features and 3 repeats there are 30 results per setup. That is still a small sample: differences below roughly **20 to 25 percentage points** can be luck and count as a tie.

### Attempts

- Every task gets at most **three attempts** in every setup, always by the coder of that setup.
- After three failures the task is marked failed and the run continues. Nobody else fixes it, otherwise the result would no longer show what that setup can do.
- If a failed task blocks others, Opus writes the smallest replacement that unblocks them. The task still counts as failed, and this work is logged separately.

### Rules for coding sessions

- **New session for every task and every attempt.** What the coder needs is in files (spec, relevant code, last error), not in the chat history.
- **Stop at the first green run.** When all checks pass, the attempt is over.
- **Stop loops.** The same error twice in a row ends the attempt.
- **Time limit per attempt,** set after the trial run.

### How work is split

- **Complete slices.** Each feature goes through all layers (data, logic, interface) and works at the end. Not the whole database first, then all the logic.
- **Short outline first.** At most two pages for a feature. I read it before any specs are written.
- **The outline names** the rules that must always hold, what "done" means, and the checks for risky parts.

## Checks for every task

### Protected files

Agents sometimes weaken a check instead of fixing the code. The coder may not change:

- tests and test helpers, such as `conftest.py`
- settings for the tests, linter and type checker, **including `pyproject.toml`**
- the list of dependencies and its lock file
- the check scripts themselves

A script compares these files with the starting commit after every attempt. Any change fails the attempt. The script also fails code that newly switches a check off, for example with `# noqa`, `# type: ignore` or a skipped test. If a task really needs a new dependency or setting, the planner makes that change before the task starts.

### Checks matched to risk

The planner gives each task a risk level when it splits the work. Setups 1, 3 and 4 share the same levels.

| Risk | Examples | Checks |
|---|---|---|
| Low | One function with clear rules, no shared code | Automatic checks only |
| Medium | Several functions, or code that other parts use | Automatic checks, then the setup's reviewer |
| High | Login, permissions, money, deleting or changing stored data, the main algorithm | Automatic checks, then an Opus review. In setup 2 a second Sonnet review instead |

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
| Opus tokens | Input, output, cache writes and cache reads |
| Sonnet tokens | The same four numbers |
| Total time | |
| My rating, 1 to 5 | Code quality and how the app feels to use |

The two success scores:

$$
\text{First try} = \frac{\text{passed on attempt 1}}{\text{all tasks}} \times 100\%
$$

$$
\text{Within three} = \frac{\text{passed on attempt 1, 2 or 3}}{\text{all tasks}} \times 100\%
$$

A big gap between them means the retries are doing the work, so better specs could save time.

Setup 2 splits the work itself, so its number of tasks can differ. To compare setups, use the hidden tests passed per feature. The two scores above explain why a setup did well or badly.

Claude cost of a run, where the four token types are input, output, cache write and cache read:

$$
C_{\text{run}} = C_{\text{shared}} + \sum_{\text{model}} \; \sum_{\text{token type}} \text{tokens} \times \text{price}
$$

The shared Opus design is added in full to setups 1, 3 and 4. On a subscription there is no bill per token, but the same calculation still shows which setup uses less.

A cheap setup that often fails is not cheap, so setups are compared by the cost of a **finished** feature:

$$
C_{\text{finished}} = \frac{\text{total Claude cost of the setup}}{\text{number of features that pass all hidden tests}}
$$

Savings compared with setup 1:

$$
\text{Saving} = \left( 1 - \frac{C_{\text{finished}}}{C_{\text{finished, setup 1}}} \right) \times 100\%
$$

Check that the cost tool knows the 5.6 prices before the first run.

## Steps

### Phase 1: Shared material

- [ ] Choose the app
- [ ] Write the requirements and the public interface, then freeze them
- [ ] Opus writes the design and task split for setups 1, 3 and 4, then freeze them
- [ ] Write the hidden acceptance tests and store them outside the repo
- [ ] Choose the repeat set and make its starting commit
- [ ] Write the automatic checks, including the protected-files script
- [ ] Test the checks on purpose: change a test, loosen `pyproject.toml`, add a `# noqa`. Each one must fail
- [ ] Update the planner manual (`OPUS_PLANNER.md`) to match this plan and add it to the repo
- [ ] Fix the limits, effort levels and model versions
- [ ] Write the instructions for each role (planner, spec and test writer, coder, reviewer), the same text for both models

**Done when:** a new setup can start without any further decisions.

### Phase 2: Trial run

- [ ] Build **one** easy and **one** hard feature once with every setup
- [ ] Fix problems in the checks, the instructions and the logging
- [ ] Use the measured tokens and time to estimate the full test, then decide between 8 and 10 features
- [ ] Set the time limit per attempt

These results do not count. The two features are not part of the repeat set.

**Done when:** a full run needs no manual help and every number in the results table is logged.

### Phase 3: Runs

Repeat set, three runs of each:

- [ ] Setup 1
- [ ] Setup 3
- [ ] Setup 4
- [ ] Setup 2

Then the whole app, once per setup. This shows integration problems and the total cost:

- [ ] Setup 1
- [ ] Setup 3
- [ ] Setup 4
- [ ] Setup 2

**Done when:** all four have a row in both results tables in the logbook.

### Phase 4: Compare

- [ ] Fill in the results
- [ ] Pick the cheapest setup whose quality is a tie with the best one

### Phase 5: Improve the winner

Add one change at a time and rerun the repeat set, so it is clear what helped.

- [ ] Turn on the learning loop: record failures, turn repeated ones into lessons, use them in new specs
- [ ] Give every lesson a confidence score, see below
- [ ] Add a cleanup pass: after the tests pass, a new session removes unneeded code and all tests run again
- [ ] Try several attempts per task and keep the best one
- [ ] Give the coder examples of accepted code
- [ ] Let Opus take over a task after Sonnet fails twice
- [ ] Send only the hard tasks to Opus and the rest to Sonnet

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

### Phase 6: Automate

- [ ] Write a script that picks the next task, runs it, checks it and asks for a review
- [ ] Keep two manual approvals: the plan at the start and the release at the end

## Later

Not part of this test:

- **Local model.** The laptop has an RTX 3060 with 6 GB and 16 GB of RAM, which is too little for a model that codes well. This could change with 32 GB of RAM.
- **A much cheaper coder through an API,** such as Claude Haiku 5.5 or Qwen4-35B. It can replace Sonnet as the coder in the winning setup, with the same features and the same hidden tests.

## Open decisions

| Decision | Proposal |
|---|---|
| Which app to build | A course schedule planner in Python: an API and a small command-line tool, no web interface. 30 to 60 tasks |
| Effort level | Medium for both models. It is their default |
| Size of the repeat set | 10 features, 3 repeats. Drop to 8 features if the trial run shows it is too expensive |
| Order of runs | 1, 3, 4, 2 |

## Risks

| Risk | What to do |
|---|---|
| The full test uses too much of the budget or the usage limits | Estimate it from the trial run. Use fewer features before using fewer repeats |
| The setups are so close that nothing can be concluded | Include hard features. If quality is a tie, the cheaper setup wins |
| Weak tests let bugs through | List the edge cases first, and let the hidden tests catch the rest |
| Writing specs costs more than writing the code | Track the tokens for specs per task and make tasks larger if needed |
| Pieces pass alone but fail together | Add integration tests for each milestone |
| A model is updated during the test | Use the exact model names and write them in the logbook for every run |
