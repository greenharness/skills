+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: on 2026-12-24 the claim check answered for `skills`, and the sweep removed one worktree, `skills-wt-patchy`; under load the board still times out for other repositories until t31.

decided-by: agent (ADR-0080): the run is scoped to `skills`, the repository
this ticket names. The other repositories stay with the hourly sweep.

`sweep.py --repo skills --apply`, 2026-12-24 02:02, 65 s, exit 0, no
`claim check unavailable` line.

Removed:

- `/Users/fredericrous/Developer/Perso/skills-wt-patchy` (2.3M, `HEAD on
  origin/main, nothing else held`). PR #168 merged at its head, 5906966, and
  the session that owned it ended at 01:51; the board read that owner as `gone`.

Kept:

- `skills-wt-t28`: ticket claim live (this ticket's session, so the claim
  check read real claims).
- `skills-wt-hold-t29`: a live job runs there.
- `skills-wt-frank-jester`, `skills-wt-loyal-acorn`, `skills-wt-t29`: no pull
  request found.

The answer depends on the load. The audit one minute earlier timed out at 30 s
for `skills`, and a bare board took 44 s. An audit of every repository, started
at 02:03, timed out for at least 11 of them. Since
[t30](t30-worktree-sweep-unreadable-board-keeps.md) a timeout keeps the
worktree, so nothing is removed unchecked; it only waits. The lasting fix is
[t31](t31-worktree-sweep-board-no-siblings.md), which waits on greenbelay t104.
