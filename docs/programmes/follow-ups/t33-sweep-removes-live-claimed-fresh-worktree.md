+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# The sweep removed a live ticket's fresh worktree

## Question

Filed by the fold of relais fleet-orchestrator t62 (relais PR #1283). On
2026-12-22/23 the worktree sweep removed `relais-wt-t62` while its ticket
session was live and held the ticket's claim; the branch had no commits
yet, and the sweep's reason was "HEAD on origin/main, nothing else held".
Why did the live-claim check (`live_claim`, held as `ticket claim live`)
not keep it, and how does the sweep keep a worktree with no commits whose
ticket has a live claim?

## Look at

- `~/.claude/worktree-sweep/sweep.log`: the `relais-wt-t62` removal and
  any `claim check unavailable` line for relais before it.
- `parts/workflow/skills/worktree-sweep/sweep.py`: the "nothing else held"
  path near line 649 and `live_claim` (lines 693 to 800, and the re-check
  near line 1717).
- [t30](t30-worktree-sweep-unreadable-board-keeps.md) and
  [t32](t32-worktree-sweep-log-claim-unavailable-audit.md): if the cause
  is a board timeout, this is one more case for them, and this ticket
  closes into t30.

## Answer looks like

A Resolution naming why the claim was missed, and either a merged change
with a test (a worktree at `origin/main`, no commits, a live claim on its
ticket, kept) or the case recorded in t32 and this ticket closed into t30.

## Resolution

gist: the board's `owner` is a per-worktree record a fresh ticket worktree does not have; the sweep now also asks relais which tickets are held.

The claim was missed for two reasons.

- The board call timed out: `sweep.log` has `claim check unavailable: relais`
  at 23:56:00 on 2026-12-22 and `REMOVED .../relais-wt-t62` at 23:56:12. That
  half is [t30](t30-worktree-sweep-unreadable-board-keeps.md)'s.
- A board that answered would not have kept it either. Its `owner` comes from
  greenbelay's per-worktree record. The session claimed the ticket from the
  main checkout, which records only the ticket
  (`owners/ticket/relais/fleet-orchestrator/t62-...json`), and it had not
  written in the worktree, so no worktree record existed. This ticket
  therefore does not close into t30.

The fix is a second gate in `sweep.py`: for a `prog/<slug>/<id>` branch,
`relais programme holders --json` at classify and again before the removal,
after rereading the branch. A held ticket is HOLD; no usable answer is UNKNOWN.
Plan: `docs/plans/2026-12-23-sweep-keeps-claimed-ticket-worktree.md`. Tests in
`tests/test_sweep_live_claim.py`. Real run on a fresh idle worktree with this
ticket's live claim: the previous script said `SWEEP`, the new one
`hold ticket claim live`.

