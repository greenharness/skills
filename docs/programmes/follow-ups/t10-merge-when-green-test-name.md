+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Should test_alone_and_foreground be renamed to say what it pins

## Question

Filed from t06's review. `tests/test_merge_when_green_ship.py` has a test
named `test_alone_and_foreground`, which keeps its old name: renaming it
would have changed the reviewed tree. Should it be renamed to say what it
pins (the `greengate ship` call stands alone in its command and runs in the
foreground)?

## Look at

- `tests/test_merge_when_green_ship.py`: the test and its assertion.

## Answer looks like

The test renamed to name what it pins, in a docs-only or test-only PR, or the
reason the old name stays. Low priority: it does not change behaviour.

## Resolution

gist: renamed to `test_ship_call_alone_and_foreground`; assertions unchanged.

The test pins the skill's wording that the `greengate ship` call stands alone
in its command and runs in the foreground, so its name now says so. A
test-only change; the old name stays in the historical plan
`docs/plans/2026-12-13-merge-when-green-greengate-ship.md` and in this ticket's
question.
