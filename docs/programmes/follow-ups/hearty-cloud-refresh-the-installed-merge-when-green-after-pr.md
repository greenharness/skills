+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Refresh the installed merge-when-green after PR #183

## Question

Filed 2026-12-27 from t08's leftovers (skills PR #183). PR #183 rolled
`merge-when-green` back off `greengate ship`, but the installed copy in
`~/.claude/skills/merge-when-green/` still says to call `ship`: t08's own PR
was merged that way. Once a skills release holds PR #183, is the installed
copy refreshed from it?

## Look at

- `parts/gate/skills/merge-when-green/SKILL.md` on origin/main, against
  `~/.claude/skills/merge-when-green/SKILL.md`.
- The skills release tag that holds PR #183 (cut it with `tag-release` if
  none does), then `grh install` for the `gate` part.

## Answer looks like

- The installed `merge-when-green` matches the release holding PR #183 byte
  for byte, and names no `greengate ship` call.
- The `skills` checkout is clean after the refresh.
