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

| Setup | Date | Hidden tests passed | First-attempt passes | Average attempts | Failed or escalated | Opus tokens (in / out) | Sonnet tokens (in / out) | Time | Rating (1-5) |
|---|---|---|---|---|---|---|---|---|---|
| 1. Sonnet, Sonnet-sized tasks | | | | | | | | | |
| 2. Sonnet + local, by difficulty | | | | | | | | | |
| 3. Local, small tasks | | | | | | | | | |
| 4. Local, Sonnet-sized tasks | | | | | | | | | |
| Winner with Opus support only | | | | | | | | | |

## Entries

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
