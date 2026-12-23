+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Re-run the worktree sweep once its claim check answers

## Question

Filed 2026-12-22 from t24's leftovers (skills PR #137). The worktree sweep
that ran after t24 removed nothing, because its claim check timed out on
`greenbelay board`. The same timeout is greengate's open f93, which measured
`greenbelay board --repo greengate --json` at over 30 s. Once the claim check
answers, run the worktree sweep, which removes only merged and released
worktrees. Did it remove any, and which?

If the claim check still times out, report `HELD wait: claim check timed out
(greengate f93)`.

## Look at

- The `worktree-sweep` skill and its `sweep.py`, in `~/.claude/skills/worktree-sweep/`.
- greengate `docs/programmes/follow-ups/f93-board-timeout-in-worktree-sweep-claim.md`.

## Answer looks like

The sweep's output with its removed and kept worktrees listed, and a claim
check that answered rather than timed out. Recorded in the Resolution with the
date and the list of removed paths, or `none` if the sweep removed nothing.

## Attempts

- 2026-12-23: held, nothing removed. The audit (`sweep.py`, no `--apply`)
  logged `claim check unavailable` for 19 repositories, each a `greenbelay
  board --repo <name> --json` over the sweep's 30 s limit, at a load average
  of 473. A bare `greenbelay board --repo skills` answered in 59 s. `--apply`
  was not run: an unreadable board still lets a removal through
  ([t30](t30-worktree-sweep-unreadable-board-keeps.md)). The audit's two
  SWEEP verdicts, neither claim-checked, were `greenbelay-wt-f565` and a
  prunable `relais` `greengate-push-24229-76c128e320be6419` entry.
