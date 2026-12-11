---
status: active
branch: prog/follow-ups/f51-skills-check-runs-python-tests
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f51-skills-check-runs-python-tests
plan-id: p-01M9KHT0XF3CVAN6EYYEKCFZH0
---
# `scripts/check.sh` runs the Python tests CI runs

## Review panel

👉 **Decide:** none — approve if check.sh and CI should be one command.
📍 skills · 1 PR · next: land. Panel: backend (sonnet).
**Changed by review:** step names echoed; verification gained output and python3-missing checks.
**Verdicts:** 1 approve-with-changes, then approve; words 158 → 208 (×1.32, all fixes).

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
  `python3 -m unittest discover -s tests` (default `test*.py` pattern); a failure sets rc 1. Its output
  names each step (an `echo "check: ..."` line before each). Missing `python3` fails the check (exit 2), never skips.
- CI's three steps collapse to `./scripts/check.sh`, so the two cannot drift.

## Verification

- `scripts/check.sh` exits 0 on main and its output has `Ran 175 tests` and `OK`; `git status` stays clean (`__pycache__` ignored).
- With python3 off PATH, `scripts/check.sh` exits 2.
- Red proof: add a failing test file, `check.sh` exits 1; remove it.
- `scripts/check.sh <dir>` of the tree still skips the tests: exit 0, no `Ran` line.
- Every file in `tests/` matches `test*.py` (else it is not run).

<!-- panel: repos=skills reviewers=backend body-sha=19a0e8bb2f92 -->
