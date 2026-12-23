+++
type = "task"
mode = "afk"
status = "open"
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
