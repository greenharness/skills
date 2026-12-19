+++
type = "task"
mode = "afk"
status = "open"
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
