---
status: done
branch: prog/follow-ups/t01-verify-skill-pilot-measure
repos: [skills]
ticket: skills:follow-ups/t01-verify-skill-pilot-measure
---
# Measure the verify-skill pilots and decide

## Goal

Apply the Verification rule of `2026-11-19-create-verify-skill.md` to the
F2 runs of `verify-sre-agent` and `verify-duro-app` since their pilot PRs
(sre-agent #95, duro-app #168), and write the decision into that plan's
Outcome. Docs only: one PR, no code or config change.

## Steps

1. Count runs from session transcripts (Skill call of `verify-<app>` in a
   worktree-task F2), per pilot: verdict, repairs, blockers, wall minutes,
   stale steps.
2. Compare with the plan's `## Baseline` sections by the Decision rule.
3. Write the tables and decision into the plan's Outcome, tick Phase 4,
   and close the ticket with a Resolution.

## Verification

`relais programme check docs/programmes/follow-ups` exits 0; the repo's
`scripts/check.sh` passes.

Observed: `relais programme check docs/programmes/follow-ups` exit 0;
`scripts/check.sh` OK (275 tests).
