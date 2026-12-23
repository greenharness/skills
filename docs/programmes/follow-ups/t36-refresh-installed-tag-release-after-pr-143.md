+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills", "grh"]
+++
# Refresh the installed `tag-release` after skills PR #143

## Question

t25 released skills v0.38.4 and grh v0.16.19, and the installed
`merge-when-green` is now byte-identical to v0.38.4. `grh install` skipped the
installed `tag-release` because another session had edited it (skills PR
#143), so the installed copy is not refreshed. Once PR #143 is merged, cut a
skills release, move grh's pin to it, and refresh the installed `tag-release`
from that release.

The local edit must match PR #143 before it is overwritten: if the installed
file differs from #143 in any way, keep the difference and hold the ticket.

## Look at

- skills PR #143: its merge state and the diff to `parts/gate/skills/tag-release/SKILL.md`.
- `~/.claude/skills/tag-release/SKILL.md`: the installed copy and its diff to #143.
- grh's skills pin, and `grh install` for the refresh.

## Answer looks like

- PR #143 merged on origin/main. If it is still open, the ticket reports
  `HELD wait: PR #143 not merged` and stops.
- A skills release containing #143 is tagged and published with the
  `tag-release` skill, and grh's pin names that release, released by the
  grh `tag-release` path.
- The installed `~/.claude/skills/tag-release/SKILL.md` is byte-identical to
  the released file, and `git status` is clean in the `skills` checkout.
