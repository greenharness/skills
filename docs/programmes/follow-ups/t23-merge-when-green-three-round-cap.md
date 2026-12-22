+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# A green PR runs out of rebase rounds when its base moves during CI

## Question

Filed 2026-12-22 from homelab follow-ups t188 (homelab PR #2420).
`merge-when-green` step 1d allows 3 rebase rounds, then hands the PR over.
That PR used all 3: on head `6578612` every check was green, then a docs-only
PR (#2422) moved `main`, and the ticket session ended `HELD`. A later run
merged it unchanged once its next checks were green.

How should step 1d treat a base that keeps moving while checks run, without
merging a head that does not contain its base?

## Look at

- `parts/gate/skills/merge-when-green/SKILL.md`, step 1d, and
  `tests/test_merge_when_green_base_current.py`, which pins "At most 3 rounds".
- The plan `docs/plans/2026-12-14-merge-on-a-current-base.md`, for why the
  bound is 3.
- Options: count only rounds with a conflict or a red check; bound by elapsed
  time instead; or have one repository's ready PRs merge in turn.

## Answer looks like

A merged change to step 1d with its test, or a recorded reason to keep the
bound at 3. Either way a green PR whose base only moved ends with a wait that
is retried, not with a hand-over to the person.

## Resolution

gist: only a rebase round that hit a conflict, a red gate or check, or a review finding counts toward the 3; a base that only moved ends in a retried wait.

`merge-when-green` step 1d keeps two counts for the whole run. The third
counted round (a conflict, a red push gate or check, or a review finding)
hands the PR to the person, unless it ends green on the current base, which
merges. A clean round, where only the base moved, does not
count: the skill rebases again. After 10 clean rounds it stops with
`WAIT: <base> keeps moving, …`, which a ticket session reports as
`HELD wait: …`, the form the drive judges and relaunches. A head that does not
contain its base is still never merged.

Not taken: a bound by elapsed time (a slow CI would use it up with no problem
found), and merging one repository's ready PRs in turn (it needs a lock shared
by sessions and machines).

Plan: [clean rebase rounds are not counted](../../plans/2026-12-22-clean-rebase-rounds-not-counted.md).
decided-by: agent (ADR-0080)
