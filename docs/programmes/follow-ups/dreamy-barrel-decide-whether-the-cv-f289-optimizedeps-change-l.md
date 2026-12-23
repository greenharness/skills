+++
type = "task"
mode = "afk"
status = "open"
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
