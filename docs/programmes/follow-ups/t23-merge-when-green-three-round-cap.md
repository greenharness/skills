+++
type = "task"
mode = "afk"
status = "open"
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
