---
status: active
branch: prog/follow-ups/f51-skills-check-runs-python-tests
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f51-skills-check-runs-python-tests
---
# `scripts/check.sh` runs the Python tests CI runs

## Goal

One local command, `scripts/check.sh`, does what CI does: the scan, the notice
check, `sweep.py` compiling and `tests/*.py`. A failing test fails it. A local
check missed the model-pin test CI caught (2026-11-12).

## Non-goals

- Changing any test.
- Running tests on an unpacked release: `check.sh <dir>` stays the scan only.

## Code review

- skills: lang:python (shell script and workflow only)

## Behaviour

- With no argument (the source tree), `check.sh` also runs
  `python3 -m py_compile` on `sweep.py` and
  `python3 -m unittest discover -s tests`; a failure sets rc 1. Its output
  names each step. Missing `python3` fails the check (exit 2), never skips.
- CI's three steps collapse to `./scripts/check.sh`, so the two cannot drift.

## Verification

- `scripts/check.sh` exits 0 on main.
- Red proof: add a failing test file, `check.sh` exits 1; remove it.
- `scripts/check.sh <dir>` of the tree still skips the tests.
