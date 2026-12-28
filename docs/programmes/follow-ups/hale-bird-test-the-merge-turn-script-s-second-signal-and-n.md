+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# test the merge-turn script's second-signal and nohup guards

## Question

`merge_turn.py` (v0.41.0) has a second-signal guard and a `nohup` guard. No test in `tests/test_merge_turn.py` fails
when either is removed; a probe by the nice-pearl session showed both work. Add a test for each that fails without
the guard.

## Look at

- homelab `docs/programmes/follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving.md`, "Known gap".

## Answer looks like

Two tests that fail when the guard is removed, and pass with it.
