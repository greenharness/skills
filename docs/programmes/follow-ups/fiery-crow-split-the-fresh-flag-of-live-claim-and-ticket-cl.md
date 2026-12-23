+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Split the fresh flag of live_claim and ticket_claim_gate

## Question


From t30 (PR #164), a design finding left unfixed that predates that branch. In `parts/workflow/skills/worktree-sweep/sweep.py`, `live_claim` takes a `fresh: bool` that picks between two behaviours; split it into two functions. `ticket_claim_gate` has the same shape and gets the same split.

## Answer looks like

A merged PR with the two functions split, callers updated, behaviour unchanged, and `scripts/check.sh` passing.
