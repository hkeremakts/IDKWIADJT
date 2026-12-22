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

### If the local model gets stuck

- **Setup 2:** the task goes to Sonnet after two failed attempts, and this is logged.
- **Setups 3 and 4:** the task is marked failed and the run continues. If Opus or Sonnet fixed it, the result would no longer show what local can do. If a failed task blocks others, Opus writes the smallest replacement that unblocks them, and it still counts as failed.

## What to measure

| Metric | Notes |
|---|---|
| Hidden tests passed | Main quality score |
| Tasks passed on the first attempt | Shows how well the tasks fit the coder |
| Average attempts per task | |
| Failed or escalated tasks | |
| Opus tokens, input and output | Kept separate from Sonnet |
| Sonnet tokens, input and output | |
| Total time | Local runs will be much slower |
| My rating, 1 to 5 | Code quality and how the app feels to use |

Claude cost of a run, using the token prices on the day:

$$
C_{\text{run}} = C_{\text{shared}} + \sum_{m \in \{\text{Opus},\, \text{Sonnet}\}} \left( T_{\text{in},m}\, p_{\text{in},m} + T_{\text{out},m}\, p_{\text{out},m} \right)
$$

Shared work (the architecture, plus the common specs and tests of setups 1 and 4) is added in full to every setup that uses it.

Savings compared with setup 1:

$$
\text{Saving} = \left( 1 - \frac{C_{\text{run}}}{C_{\text{setup 1}}} \right) \times 100\%
$$

One run per setup is noisy, so treat small differences as a tie. Repeat the closest ones if there is time.

## Steps

### Phase 0: Local model

- [ ] Choose the machine: the RTX 3060 (6 GB) or the PC with 32 GB RAM and Intel graphics
- [ ] Install the local server and load the model
- [ ] Measure tokens per second and memory use on that machine
- [ ] Connect it to a coding tool and finish one tiny task from start to finish

**Done when:** the local model can edit a file, run a test and fix a failure by itself.

### Phase 1: Shared material

- [ ] Choose the app
- [ ] Opus writes the architecture and interfaces, then freeze them
- [ ] Write the hidden acceptance tests and store them outside the repo
- [ ] Write the automatic checks: tests, linter, allowed files, tests unchanged
- [ ] Fix the limits, effort levels and model versions
- [ ] Prepare the Sonnet-sized tasks for setups 1 and 4

**Done when:** a new setup can start without any further decisions.

### Phase 2: Runs

- [ ] Setup 1
- [ ] Setup 4
- [ ] Check: use these two results to write the routing rule for setup 2
- [ ] Setup 3
- [ ] Setup 2

**Done when:** all four have a row in the results table in the logbook.

### Phase 3: Compare

- [ ] Fill in the results and pick a winner
- [ ] Rerun the winner with Opus doing all the support work, to see whether using Sonnet for it hurts

### Phase 4: Improve the winner

- [ ] Turn on the learning loop: record failures, turn repeated ones into rules, use them in new specs
- [ ] Try several attempts per task and keep the best one
- [ ] Give the local model examples of accepted code

### Phase 5: Automate

- [ ] Write a script that picks the next task, runs it, checks it and asks for a review
- [ ] Keep two manual approvals: the plan at the start and the release at the end

## Open decisions

| Decision | Proposal |
|---|---|
| Which app to build | 30 to 60 tasks: some CRUD, some glue code, one real algorithm, little UI |
| Local model | Qwen4-35B-A3B. It has to be tested on my hardware first |
| Local server | Magnitude, with llama.cpp as the fallback |
| Coding tool for the local model | Not chosen |
| Order of runs | 1, 4, 3, 2 |
| Attempts per task | 3, or 2 before a task goes to Sonnet in setup 2 |
| Sonnet effort | Medium or high, the same in every setup |

## Risks

| Risk | What to do |
|---|---|
| The model does not fit or is too slow on 6 GB of VRAM | Phase 0 finds out before anything depends on it. Fall back to a smaller model |
| Local runs take days | Start with a small app and run overnight |
| Weak tests let bugs through | Opus lists the edge cases, and the hidden tests catch the rest |
| Writing specs costs more than writing the code | Track Opus tokens per task and make tasks larger if needed |
| Pieces pass alone but fail together | Add integration tests for each milestone |
