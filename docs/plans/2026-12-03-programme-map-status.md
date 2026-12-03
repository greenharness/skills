---
canonical: decisions:docs/plans/2026-12-03-programme-map-status.md
phases: [5]
status: done
---
# A programme runs only once approved (pointer)

Part of [A programme runs only once approved](https://github.com/fredericrous/decisions/blob/main/docs/plans/2026-12-03-programme-map-status.md).
This repository carries Phase 5: the worktree-task skill names the map's
`status = "approved"` as the programme's approval, and writes follow-ups
maps as `standing`.

## Code review

- skills: none — one skill's text, two paragraphs

## Implementation review
- implementation-review: approve after one delta; the legacy (no front matter) case was added to the approval sentence; Phase 5's observed check is recorded in the canonical plan after merge; 25k + 26k tokens, 87 s.

## Verification
- `grep -n 'standing' parts/workflow/skills/worktree-task/SKILL.md` → observed: line 124 (approval sentence) and line 795 (`status = "standing"` for follow-ups maps); `scripts/check.sh` → exit 0.
