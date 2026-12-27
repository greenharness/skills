+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: rolled `merge-when-green` back off `greengate ship`: `gh pr checks` polls did not fall.

decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/t08-merge-when-green-ship-measure.md.

2026-12-27: **roll the skill text back.** Plan `docs/plans/2026-12-27-merge-when-green-ship-rollback.md`.

Window: from the PR #88 merge (2026-12-13 16:09 +01:00) to 2026-12-27 05:11, which is 13.5 days, not 14. "Before" is the 14 days ahead of the merge, counted the same way.

| Count (agent Bash calls) | Plan baseline | Before | After |
| --- | --- | --- | --- |
| `gh pr checks` | 1,047 | 3,516 | 3,657 |
| `gh pr merge`, `gh api` and curl merges | 1,270 | 1,519 | 1,620 |
| `greengate ship` | 0 | 8 | 2,469 |
| PRs merged by `ship` (success lines) | 0 | not counted | 897 |
| `greengate ci wait` | | 0 | 1,162 |

The plan's audit is gone (`/tmp/detaudit`) and counted differently: this method finds 3,516 polls in the window before. Compare "Before" with "After".

| Threshold | Value | Crossed |
| --- | --- | --- |
| Polls fall under 30% | rose 4% | yes |
| Exit 13 over 2% | 0 of 2,465 `ship` calls | no |
| Exit 11 over 10%, as the plan numbered it (pending included) | 38.5% (exit 75 37.8%, exit 11 0.7%) | yes |
| Any merge on an unjudged sha | none seen: `ship` pins the head it judged, and no call's output reports another or foreign head | no |

Two readings would have kept the skill, and both were chosen after seeing the numbers, so neither was used: per successful merge, polls fell 35% (2.51 to 1.63); and exit 11 as numbered now is 0.7%. `ship` had no merge with an unknown outcome. The rollback brings hand `gh pr merge` calls back; step 4 now pins the judged head and reads the outcome.

Seen on the way: `ship` reads a cancelled macOS job as red. Four hand merges followed such a verdict (greenbelay #556 and #598, greengate #758, relais #1165).

How it was counted: every `Bash` tool call in `~/.claude/projects/**/*.jsonl`, subagents included, deduplicated by tool-use id; heredoc bodies and quoted text dropped; a verb counted only at the start of a command segment; `ship` exits read from the exit status or the output.

Line for t06's Resolution (that ticket was not edited by this session):
`2026-12-27: the 14-day measure crossed two thresholds (polls, pending exits); the ship path was rolled back (t08).`

