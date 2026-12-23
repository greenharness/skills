+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Rename data and w in the sweep's parse_board

## Question


From t30 (PR #164), a low naming finding left unfixed. In `parts/workflow/skills/worktree-sweep/sweep.py`, `parse_board` names its variables `data` and `w`. Rename them to `board_rows` and `row` (near lines 713 and 733), with no behaviour change.

## Answer looks like

A merged PR with the rename and `scripts/check.sh` passing.
