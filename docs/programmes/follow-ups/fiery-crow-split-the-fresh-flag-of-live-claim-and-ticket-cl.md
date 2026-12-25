+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Split the fresh flag of live_claim and ticket_claim_gate

## Question


From t30 (PR #164), a design finding left unfixed that predates that branch. In `parts/workflow/skills/worktree-sweep/sweep.py`, `live_claim` takes a `fresh: bool` that picks between two behaviours; split it into two functions. `ticket_claim_gate` has the same shape and gets the same split.

## Answer looks like

A merged PR with the two functions split, callers updated, behaviour unchanged, and `scripts/check.sh` passing.

## Resolution

gist: `sweep.py` has no `fresh` flag left: classify calls `live_claim` and `ticket_claim_gate` (cached), the re-check before a removal calls `live_claim_now` and `ticket_claim_gate_now` (a new read).

- Each pair shares one verdict function (`board_verdict`, `holders_verdict`). `holders` took the same flag and is split the same way (`holders`, `holders_now`).
- Verdicts, reasons, log lines, caches and locks are unchanged. Two new tests check that the `_now` variants read each time, report each failure and write no cache.
- `scripts/check.sh` passes: 320 tests.
- Plan: `docs/plans/2026-12-24-split-claim-gates-fresh-flag.md`.
