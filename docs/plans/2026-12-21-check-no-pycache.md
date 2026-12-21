---
status: done
branch: prog/follow-ups/f321-skills-check-pycache-from-py-compile
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f321-skills-check-pycache-from-py-compile
---
# scripts/check.sh leaves the tree as it found it

## Goal

A source-tree run of `scripts/check.sh` writes no `__pycache__`. The
`py_compile` step wrote bytecode only as a side effect; the check needs a
syntax verdict, not bytecode.

## Non-goals

- Changing the release-directory run (scan only) or the `.gitignore` entry.

## Code review

none (one shell script, a two-line change)

## Behaviour

The sweep.py step compiles the source in memory with the builtin `compile()`
(`python3 -B -c`), and the unittest step runs with `-B`, so neither writes
bytecode. Syntax errors still fail the step.

## Verification

Remove every `__pycache__`, run `scripts/check.sh`, expect exit 0 and
`find . -name __pycache__` empty; with a syntax error injected into
sweep.py, expect a non-zero exit.

## Result

Observed: with all `__pycache__` removed, `sh scripts/check.sh` exited 0 (293
tests OK) and `find` listed none; `git status` showed only check.sh changed.
With `def (` appended to sweep.py the check exited 1.
