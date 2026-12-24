+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: skills v0.38.4 and grh v0.16.19 are released, and the installed `merge-when-green` carries the new step 1d.

- skills `v0.38.4` tags 3e14a20, which contains PR #136; its release run is
  green and its assets are published.
- grh compiles the skills pin into its binary, so the refresh needed a grh
  release: grh PR #98 pins v0.38.4, released as `v0.16.19`.
- After `brew upgrade` and `grh install greengate`, the installed
  `merge-when-green` is byte-identical to v0.38.4: "At most 3 rounds" counts 0,
  and step 2 waits with `greengate ci wait` instead of the hand-written loop.
  The `skills` checkout is clean.
- grh left the installed `tag-release` alone, because another session had
  edited it (skills PR #143). The `workflow` part was not installed: its
  copies are at v0.38.2 with hand edits.

Plan: [release the clean round rule](../../plans/2026-12-23-release-clean-round-rule.md).
decided-by: agent (ADR-0080)
