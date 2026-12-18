+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills", "application-landscape"]
+++
# Write application-landscape's verify skill, folding author-e2e

## Question

Filed 2026-12-19 from t01's Resolution (PR #115, merged). t01 decided to
widen the verify skill, overriding the drop result for duro-app. The plan's
order is application-landscape (folding `author-e2e`), then social-planner,
website-builder, customer-vision. Does `create-verify-skill` produce a
working `verify-application-landscape` that replaces `author-e2e`, with one
real F2 run?

## Look at

- `docs/plans/2026-11-19-create-verify-skill.md`, Outcome: the widening
  order and the tables.
- `parts/workflow/skills/create-verify-skill/SKILL.md`.
- application-landscape's `.claude/skills/author-e2e`.

## Answer looks like

A `verify-application-landscape` skill merged in that repository, its run
recorded, and `author-e2e` folded in or kept with the reason. The next
repository in the order gets its own ticket from this one's fold.

## Resolution
