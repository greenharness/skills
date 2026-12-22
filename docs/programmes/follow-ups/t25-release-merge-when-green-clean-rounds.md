+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Release skills and refresh the installed merge-when-green

## Question

t23 (PR #136, merged as 2a684b9) changed `merge-when-green` step 1d so that
a rebase round where only the base moved does not count toward the cap. The
released version and the installed copy still carry the old rule: the
installed `~/.claude/skills/merge-when-green` still says "At most 3 rounds"
and keeps the older hand-written poll loop in step 2. Sessions will not follow
the new rule until a release is cut and the installed copy is refreshed.

Cut the release with the `tag-release` skill, then refresh the installed copy
from that release, and verify it reads the new step 1d.

## Look at

- `parts/gate/skills/merge-when-green/SKILL.md`, step 1d and step 2, on
  origin/main at 2a684b9 or later.
- `~/.claude/skills/merge-when-green/SKILL.md`: the installed copy, to compare.
- `tests/test_merge_when_green_base_current.py`, which pins the new step 1d.

## Answer looks like

- A tag for the release that carries PR #136, pushed after the commit it
  names, with the artifact published by CI.
- `grep -c "At most 3 rounds" ~/.claude/skills/merge-when-green/SKILL.md`
  prints `0`, and the installed step 2 no longer carries the hand-written poll
  loop.
- The `skills` checkout's `git status` is clean after the refresh.
