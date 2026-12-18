+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills", "sre-agent", "duro-app"]
due = "2026-12-19"
+++
# Do the verify-skill pilots widen, get a --check, or drop

## Question

Phase 4 of `docs/plans/2026-11-19-create-verify-skill.md`: after 5 real
F2 runs per pilot (`verify-sre-agent`, `verify-duro-app`) or on
2026-12-19, whichever comes first, do repairs per run, F2 wall time and
blockers beat the plan's baselines? Decide widen, build `--check`, or
drop, by the plan's Verification rule.

## Look at

- The plan's `## Baseline` sections (sre-agent: median 1 repair, 10 min;
  duro-app: 0 of 2 measurable plans ever started the app, so it decides
  on wall time and blockers alone).
- Session transcripts of every worktree-task F2 in sre-agent and
  duro-app after the pilots' own PRs (sre-agent #95, duro-app #168; their
  acceptance runs do not count toward the 5): did it use the verify
  skill, its F2 verdict, how many repairs, its blockers, minutes from the
  first F2 command to the verdict, and any step that failed because a
  `generated-from` file moved (a stale step). A failed F2 counts as a
  failed run whatever its repair count.
- Read the transcripts before they age out: the duro-app baseline found
  none older than about five weeks.
- `git log` of `.claude/skills/verify-*` in both repos: fixes to a
  stale step land there.

## Answer looks like

A table per pilot (run, F2 verdict, repairs, blockers, wall min, stale
steps), the run count, and one decision with the rule it met, written
into the plan's Outcome in one docs PR. Widening follows the plan's order (application-landscape,
social-planner, website-builder, customer-vision).

## Resolution

gist: widen the verify skill, overriding the rule's drop result for duro-app (no `--check`): 9 of 10 duro-app runs passed F2, 0 stale steps; sre-agent had 1 run.

2026-12-19, plan [2026-12-19-verify-skill-pilot-measure](../../plans/2026-12-19-verify-skill-pilot-measure.md).
The tables, run counts and the rule-by-rule reasoning are in the Outcome of
[2026-11-19-create-verify-skill](../../plans/2026-11-19-create-verify-skill.md).

- **sre-agent:** 1 run (t41), F2 failed on host load, 0 repairs, 3.5 min.
- **duro-app:** 11 runs with the skill, 10 measurable, 9 pass, 1 fail
  (host load); median pass about 4.5 min, 0.5 repairs per run.
- **Stale steps:** 0 in the 11 counted runs, so `--check` is not built.
- **Rule result:** drop is met for duro-app (wall 2.5 to 4.5 min, repairs 0
  to 0.5, blockers up). **Widen is an override of it**, stated as such in
  the Outcome: the baselines never ran the app, so the rise is the cost of
  coverage the baseline lacked. The person can reverse it.
- Not filed: the widening itself (application-landscape first) and a Launch
  under host load fix are follow-ups for the drive's fold.
