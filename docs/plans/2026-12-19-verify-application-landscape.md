---
status: approved
branch: prog/follow-ups/t17-widen-verify-skill-to-application-landscape
repos: [skills, application-landscape]
programme: follow-ups
ticket: skills:follow-ups/t17-widen-verify-skill-to-application-landscape
adrs: []
---
# verify-application-landscape, folding author-e2e

## Goal

Widen `create-verify-skill` to application-landscape (t01's decision; first
in the order application-landscape, social-planner, website-builder,
customer-vision): a working `verify-application-landscape` skill merged
there, one real F2 run recorded, and `author-e2e` folded in or kept with the
reason.

## Steps

1. In an application-landscape worktree, follow `create-verify-skill` (steps
   1 to 5): investigate (build, then `scripts/serve-isolated.mjs` on a free
   port; `LANDSCAPE_DATA` and `LANDSCAPE_AUTH_DB` in a `mktemp -d` state
   directory; `AUTH_DEV=1` login at `/auth/dev`; env built from nothing so the
   real `.env` Stripe, SMTP and OpenAuth values never reach the server), write
   `.claude/skills/verify-application-landscape/` (SKILL.md, `scripts/verify.py`
   adapted from duro-app's, features) and add the `.gitignore` negation.
2. Run it once: Launch, Doctor+Drive, Cleanup as separate calls; check the
   decoy, the empty group, the gone state directory, a second Launch refused.
3. Decide `author-e2e`: it authors Playwright specs (scout, oracle, write,
   prove) where verify drives a running app for F2. Fold its Phase A scouting
   gotchas (hydration marker, French locale, cold-start reload, dev-login
   gating) into the feature gotchas and keep `author-e2e` for spec authoring,
   unless the run shows otherwise. The reason goes in the ticket Resolution.
4. Open the application-landscape PR and merge it; write the ticket's
   Resolution here (run record, fold decision, next ticket: social-planner).

## Verification

Input: the skill in a fresh run. Expected: Launch ready, Doctor exits 0, one
journey passes with evidence outside the worktree, Cleanup leaves no process
in the group, a same-named decoy alive, state directory gone; `git status`
clean. A skipped precondition is a failure.
