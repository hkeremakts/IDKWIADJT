# Start here

For Claude Code, opened in this folder. Set up the laptop, then run the tests. Do the steps in order and stop if one fails.

## 1. Check the folders

`../IDKWIADJT-app` and `../IDKWIADJT-hidden` must exist. If one is missing, look in `~/Downloads` for the folder or its `.zip` file with the same name. Move or unpack it next to this folder. Never overwrite an existing folder. If you cannot find it, ask the user.

Do not open the files in `../IDKWIADJT-hidden`.

## 2. Create the venv

It is outside this repo and shared by all setups. If it already exists, keep it.

```bash
test -d ../IDKWIADJT-venv || python3 -m venv ../IDKWIADJT-venv
source ../IDKWIADJT-venv/bin/activate
python3 -m pip install pytest ruff mypy
python3 --version && python3 -m pip freeze
```

Python must be 3.9 or newer. **The venv is not kept between commands.** Start every later command, also those in `RUNBOOK.md`, with:

```bash
source ../IDKWIADJT-venv/bin/activate
```

## 3. Check everything

```bash
source ../IDKWIADJT-venv/bin/activate
claude --version
python3 -m unittest discover tests
(cd ../IDKWIADJT-app && python3 -m pytest -q && python3 -m ruff check . && python3 -m mypy . && git status --short && git log --oneline)
python3 tools/usage_limit.py
```

- Claude Code must be 2.1.259 or newer.
- The app must have one commit, `d20bc48`, and no changes.
- The last command must show two percentages. If it does not, stop and show the user its output.

## 4. Check a real session

The setups must use the same venv. This small session shows which Python they get. It uses a few tokens, so only run it if step 3 said that a new session can start.

```bash
source ../IDKWIADJT-venv/bin/activate
(cd ../IDKWIADJT-app && echo 'Run exactly this command and show its output: python3 -m pytest --version --verbose' | \
  claude -p --model claude-sonnet-5-6 --setting-sources project --strict-mcp-config \
  --no-session-persistence --permission-prompts none --tools Bash --allowedTools "Bash(python3 -m pytest *)")
command -v python3
```

The session must show a pytest version, not "No module named pytest". If it does not, stop and tell the user that the setups do not get the venv.

## 5. Run the tests

Write the versions from steps 2 and 3 in `LOGBOOK.md`. Then follow [RUNBOOK.md](RUNBOOK.md) and start with the trial run. "Before the first run" there is already done.

If the setup was finished earlier, skip to this step and continue where the newest entry of `LOGBOOK.md` stopped.
