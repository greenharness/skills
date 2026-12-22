---
status: done
branch: prog/follow-ups/f355-worktree-task-measure-before-reading-images
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f355-worktree-task-measure-before-reading-images
---
# worktree-task: measure before reading images

## Goal

The main session stops reading delegable debug PNGs (53 of 65 in f60's window)
and opens at most one sanctioned F7 pair, after measuring.

## Non-goals

- A greenbelay `Read` rule (f60 decision 1 is wording only).

## Code review

none (two wording changes and a test)

## Behaviour

F2 says a debug probe is never read back (a `browser-check` question). F7
step 2 says measure first (`cmp`, or `browser-check` with named properties),
open at most one pair for what numbers cannot show, never a probe.

## Verification

`python3 -B -m unittest tests.test_worktree_task_measure_first`, then
`scripts/check.sh`.

## Result

- `python3 -B -m unittest tests.test_worktree_task_measure_first` → expected
  3 tests OK → observed `Ran 3 tests`, `OK`.
- `sh scripts/check.sh` → expected exit 0 → observed exit 0, 26 checks passed.
