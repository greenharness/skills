---
canonical: decisions:docs/plans/2026-12-25-install-released-worktree-task-skill.md
canonical-plan-id: p-01MAQ8WZT6VAEFZ51STCM95DJZ
phases: [1]
status: done
branch: docs/worktree-task-board-owner
repos: [skills]
ticket: decisions:mechanical-verbs/t17-install-worktree-task-skill
---
# Carry the board-owner paragraph into worktree-task

This repository's slice of the canonical plan: the paragraph "Message the
owner the board names", until now a hand edit of the installed copy, joins the
exit 1 step of `greenbelay worktree start` in
`parts/workflow/skills/worktree-task/SKILL.md`. No release.

## Code review
- skills: none — markdown only

## Verification
- `python3 -I -m unittest discover -s tests` → OK → 318 tests, OK.
- `git show HEAD:parts/workflow/skills/worktree-task/SKILL.md | grep -c 'Message the owner the board names'` → 1 → 1.

## Implementation review
- Round 1 (opus): approve-with-changes; the owner line's `[<ref>]` named and excluded from the address, fixed. 51k, 29 s.
- Delta (opus): approve. 18k, 9 s.
