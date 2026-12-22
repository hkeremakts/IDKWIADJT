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

### Repeat set

The same features, built three times by each setup. Differences below roughly 20 to 25 points count as a tie.

| Setup | Hidden tests passed: run 1 | Run 2 | Run 3 | Average | First try | Within three tries | Protected-file violations |
|---|---|---|---|---|---|---|---|
| 1. Sonnet, Sonnet-sized tasks | | | | | | | |
| 2. Sonnet + local, by difficulty | | | | | | | |
| 3. Local, small tasks | | | | | | | |
| 4. Local, Sonnet-sized tasks | | | | | | | |

### Whole app

| Setup | Date | Hidden tests passed | First try / within three | Average attempts | Failed or escalated | Opus tokens (in / out) | Sonnet tokens (in / out) | Time | Rating (1-5) |
|---|---|---|---|---|---|---|---|---|---|
| 1. Sonnet, Sonnet-sized tasks | | | | | | | | | |
| 2. Sonnet + local, by difficulty | | | | | | | | | |
| 3. Local, small tasks | | | | | | | | | |
| 4. Local, Sonnet-sized tasks | | | | | | | | | |
| Winner with Opus support only | | | | | | | | | |

## Entries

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

**Setup:** coder, task style
**Versions:** Opus, Sonnet, local model and quantization, server, coding tool
**Machine:**
**Settings:** attempts allowed, effort levels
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
