+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: an unreadable `greenbelay board` now keeps the worktree as UNKNOWN (`claim check unavailable: <repo>: <cause>`) at classify and at the re-check before removal.

`read_board()` returns a cause for every way of not answering: greenbelay not
on PATH, a failed or timed-out command, unparsable or malformed JSON (no list,
no `worktrees` list, a bad row, path or owner), and no row for the repository.
`live_claim()` returns the gate's `(verdict, reason)`, and both `local_gates`
and `remove` keep the worktree on it. An owner whose state the board cannot
tell (`unknown`, from an unreadable owner record; missing; or a state the sweep
does not know) is UNKNOWN too, found by the implementation review. This reverses "absence of claim data never
blocks" of `2026-12-11-sweep-keeps-live-ticket-claim.md`, after greengate f62.
The tests per cause failed first on the old `sweep.py` (31 failures, 1 error).
`scripts/check.sh` passes with and without greenbelay on PATH (313 tests). A dry
run with greenbelay off PATH reads UNKNOWN on every worktree that reaches the
gate. A dry run fed the board's real output for skills reads no unavailable
check. On 2026-12-23 the live board took 46 s against the 30 s limit, so under
that load the sweep keeps every worktree until t31. Plan:
`docs/plans/2026-12-23-sweep-keeps-on-unreadable-board.md`.
