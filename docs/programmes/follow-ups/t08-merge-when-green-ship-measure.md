+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
due = "2026-12-27"
+++
# Did merge-when-green's greengate ship path hold up over 14 days

## Question

Filed from t06's Resolution (PR #88, merged 2026-12-13, `be236d5`). The
measure the greengate ship plan scheduled for later: 14 days from the PR #88
merge date, does `merge-when-green` calling `greengate ship <n>` keep the
agent's hand-merges, polls and exit-code retries within the plan's
thresholds? Roll the skill text back if any threshold is crossed.

## Look at

- `docs/plans/2026-12-12-greengate-ship-wait-checks-merge.md` in greengate:
  its Measurement section (the baseline: 1,270 hand merges and 1,047
  `gh pr checks` polls in 14 days; the counting method).
- t06's Resolution in this map: the thresholds (polls under 30%, exit 13
  over 2%, exit 11 over 10%, any merge on an unjudged sha).
- Session transcripts after 2026-12-13 for `merge-when-green` runs: count
  `greengate ship` calls, hand merges, `gh pr checks` polls, exit codes.

## Answer looks like

A table of the counts over 14 days against the baseline and each threshold,
and one decision: keep the skill text, or roll it back, written into t06's
Resolution as a dated line.
