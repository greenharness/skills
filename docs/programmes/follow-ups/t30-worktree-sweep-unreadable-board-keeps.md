+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Keep the worktree when the sweep cannot read the board

## Question

From greengate f93 (greengate#834). In `parts/workflow/skills/worktree-sweep/sweep.py`, `live_claim()` turns an unreadable `greenbelay board` (a timeout, a missing `greenbelay`, a parse failure) into "no claims", both at classify time and again right before the removal, so the sweep removes a worktree without its claim check. On 2026-12-22 the 30 s timeout hit greengate, homelab, decisions, greenrack, homelab-preview-operator, relais and skills.

Make both places give UNKNOWN (`claim check unavailable: <cause>`) and keep the worktree, for every cause. Update `SKILL.md` ("leaves the verdict to the other gates") and `test_stale_no_owner_and_unreadable_board_pass_the_gate` in `tests/test_sweep_live_claim.py` to match. This reverses the choice "absence of claim data never blocks" of this repository's plan `2026-12-11-sweep-keeps-live-ticket-claim.md`, in favour of greengate f62's rule (a probe that cannot answer keeps the worktree). It does not wait for greenbelay t104's flag.

## Look at

- `live_claim()` and `read_board()` in `parts/workflow/skills/worktree-sweep/sweep.py`.
- `tests/test_sweep_live_claim.py`, `parts/workflow/skills/worktree-sweep/SKILL.md`.
- greengate `docs/programmes/follow-ups/f93-board-timeout-in-worktree-sweep-claim.md`, its Resolution.

## Answer looks like

A merged PR in which an unreadable board keeps the worktree at both checks, with a test per cause (timeout, missing binary, unparsable output) that failed first, and the installed copy refreshed.

## Handoff

2026-12-23, held: relais run-66345aca3d0d6-e1b6 ended `blocked
(baseline_unrunnable)`: `./scripts/check.sh` passed its 120 s limit on the
base tree too (host load 375 to 815). Its candidate is committed on this
branch (`fix(sweep): keep on unanswered board`). By hand: the new tests fail
on the old `sweep.py` (31 failures, 1 error) and the 95 `test_sweep_*` tests
pass on the new one.

Next, per the plan `docs/plans/2026-12-23-sweep-keeps-on-unreadable-board.md`:
its Verification rows not yet run (`scripts/check.sh` with and without
greenbelay on PATH, the two dry runs), implementation-review and the
`lang:python` profile, this file's Resolution, land, merge, refresh the
installed copy. t33 also edits `sweep.py`'s claim gates: rebase first.
