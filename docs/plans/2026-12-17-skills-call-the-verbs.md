---
status: active
branch: prog/mechanical-verbs/t07-skills-prose-cut
repos: [skills]
ticket: decisions:mechanical-verbs/t07-skills-prose-cut
---
# Skills call the mechanical verbs

## Goal

G4: skills and `~/.claude/CLAUDE.md` drop the prose each verb absorbs. No verb
takes a judgement (N1): each skill keeps only the decision its verb leaves open.

## Phases

1. `worktree-task`: replace "Check what is in flight", "Create the worktree"
   and "Bootstrap dependencies" with `greenbelay worktree start`; keep the
   overlap decision and the lockfile-changed rule. F10 step 1 and Cleanup call
   `greenbelay worktree finish [--abandon]`. F4 calls `greengate commit`.
2. `plan-review`: record and apply with `role#n` flags
   (`plan-review record --accept/--reject/--decision`, `plan-apply --accept`),
   and `plan-panel --code-review --repos`.
3. `worktree-sweep`: name `worktree finish` as the one-off removal.
4. `~/.claude/CLAUDE.md` is outside a repository: its proposed diff goes in the
   PR description.

## Code review

- skills: none — prose only, no code
