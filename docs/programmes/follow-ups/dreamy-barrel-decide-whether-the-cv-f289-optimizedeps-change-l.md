+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["customer-vision"]
+++
# Decide whether the cv-f289 optimizeDeps change lands, then remove the worktree

## Question

Filed by the fold of glib-falcon (skills PR #159), from its leftovers. The
session da7ba798 left the detached worktree `/private/tmp/cv-f289` at
`68f40a3` in customer-vision, with an uncommitted 3-line `optimizeDeps`
addition to `vite.config.ts`. The directory no longer exists, so the worktree
record is `prunable`. The change was decided not to land (see the map's
Decisions so far). What is left is to remove the stale worktree record.

## Look at

- `git -C /Users/fredericrous/Developer/Perso/customer-vision worktree list`:
  the `cv-f289` line, marked `prunable`.

## Answer looks like

- `git -C /Users/fredericrous/Developer/Perso/customer-vision worktree prune`
  run, then `worktree list` no longer shows `cv-f289`.
- The Resolution records the prune and its output.

## Resolution

gist: the stale `cv-f289` worktree record was already gone from customer-vision; `git worktree prune` found nothing left to remove, and the optimizeDeps change does not land.

decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/dreamy-barrel-decide-whether-the-cv-f289-optimizedeps-change-l.md

Checked on 2026-12-24:

- `git -C /Users/fredericrous/Developer/Perso/customer-vision worktree list`
  printed only the main checkout (`0e52959 [main]`); there was no `cv-f289` line,
  prunable or not. `.git/worktrees` no longer exists, and neither does
  `/private/tmp/cv-f289`. Something removed the record between the
  glib-falcon fold and this session, most likely git's own automatic prune.
- `git worktree prune -v` ran anyway and printed nothing, exit 0. Running
  `worktree list` again shows only `customer-vision 0e52959 [main]`.
- The 3-line `optimizeDeps` addition was uncommitted in the deleted
  directory, so no diff survives. The decision stands: it does not land.
- `greenbelay board --repo customer-vision` showed no work in flight that
  touches the worktree, just the main checkout (session 03581d02, last seen
  6 days ago).
