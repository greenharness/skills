+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# reword the merge_turn leave success line

## Question


`parts/gate/skills/merge-when-green/merge_turn.py leave` prints `left: #N is not in line on main` and exits 0, whether it
just removed the entry or found none. The spicy-jar session read that line, printed 13 s after a merge, as a failed
merge check. Reword it so it does not read as a check, for example `left: #N gave up its place on main`, and assert
the text in `tests/test_merge_turn.py` (the tests check only the exit status today). Source: leftover of dapper-ribbon
(relais programme fleet-orchestrator).

## Look at

- `parts/gate/skills/merge-when-green/merge_turn.py`, `leave`.
- `tests/test_merge_turn.py`, the `leave` cases for a present and an absent entry.

## Answer looks like

The success line of `leave` no longer states or implies a check of the merge; a test fails if the text changes back.
