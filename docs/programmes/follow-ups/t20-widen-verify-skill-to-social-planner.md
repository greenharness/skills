+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["social-planner"]
+++
# Widen the verify skill to social-planner

## Question

Filed 2026-12-19 from t17's Resolution: the next repository in the widening
order after application-landscape. Does `create-verify-skill` produce a
working `verify-social-planner` that replaces or sits beside any e2e setup
social-planner already has, with one real F2 run?

## Look at

- skills' `docs/plans/2026-11-19-create-verify-skill.md`, Outcome: the
  widening order and the tables.
- application-landscape's `.claude/skills/verify-application-landscape`
  (merged as application-landscape PR #362): the reference result.
- social-planner's own e2e or verify setup, if any.
- skills' `t19-verify-launcher-overload-verdict-in-application-landscape.md`:
  the launcher should print the host-overload verdict from the start.

## Answer looks like

A `verify-social-planner` skill merged in social-planner, with its one real F2
run recorded (Launch, Doctor, journeys, Cleanup). Any existing e2e setup is
kept with a pointer to the new skill, or folded in, with the reason stated.

## Resolution

gist: social-planner already has a merged `verify-social-planner` with real F2 runs; no e2e setup exists to fold; only the host-overload verdict is missing.

Checked on social-planner `origin/main` (0337281), 2026-12-19:

- `.claude/skills/verify-social-planner/` (SKILL.md, `scripts/verify.py`, `features/`) is merged: f154 (plan `docs/plans/2026-12-12-social-planner-verify-skill.md`) and f235's fresh-agent fix (PR #102).
- Its F2 run is recorded in that plan's Verification: Launch, Doctor, Drive, Cleanup as separate calls, a refused second Launch, an interrupted Launch torn down, and a `browser-check` of `/queue` at 390 px. f235 then had a fresh agent run it from SKILL.md alone and fixed the guesses it hit.
- social-planner has no e2e, Playwright or other verify setup (`git ls-tree` finds none), so there is nothing to keep, point to or fold.
- Gap: `verify.py` has no host-overload verdict (no load check, no `fail: overloaded:`, no exit 75). The f154 run saw a PGlite worker time out under load 450 and handled it only with a SKILL.md note. Same change as t19, filed as follow-up: give social-planner's launcher the verdict (30 or more load per CPU, exit 75, clean teardown, a test that fails first).

No code changed here, so no plan.
