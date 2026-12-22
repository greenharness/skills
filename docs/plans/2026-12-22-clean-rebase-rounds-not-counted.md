---
status: done
branch: prog/follow-ups/t23-merge-when-green-three-round-cap
repos: [skills]
adrs: []
ticket: skills:follow-ups/t23-merge-when-green-three-round-cap
plan-id: p-01MAFPZ64BJVWYVHRFV1N0QMWK
---
# Clean rebase rounds are not counted

## Review panel

👉 **Decide:** none — approve if a rebase round where only the base moved should not count toward the hand-over.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet). codex: not installed.
**Changed by review:** clean defined positively; counts survive the return to step 1; report is `HELD wait:`, which the drive judges and relaunches.
**Verdicts:** 2 approve-with-changes; 1 carried; words 563 → 693 (×1.23); remove 0, merge 0.
📄 Full reviews: [reviews](2026-12-22-clean-rebase-rounds-not-counted.reviews.md)

## Picture

```
step 1d, rc=1 (head behind its base)
        |
   rebase, land, new checks, review re-check
        |
        +-- conflict, red gate/check, review finding --> counted round
        |                                     3 counted --> the person
        |
        +-- no conflict, all green --------> clean round
                                              back to step 1
                                              10 clean --> "WAIT: base
                                              keeps moving", run again later
```

The picture shows the one split this plan adds: a round that found a problem
counts toward the hand-over, a round where only the base moved does not.

## Goal

`merge-when-green` step 1d allows 3 rebase rounds, then hands the PR to the
person. A green PR (head `6578612`) used all 3 only because siblings merged
while its checks ran, and its session ended held; a later run merged it
unchanged. After this change, only a round that found a problem counts toward
the 3. A PR whose base only moved keeps going, and at worst ends with a wait
that is run again, never with a hand-over. A head that does not contain its
base is still never merged.

## Non-goals

- No merge of a head behind its base, even when the base moved by docs only.
- No merge queue or turn-taking between ready PRs: it needs a lock shared by
  sessions and machines, too much for a rare case.
- No bound by elapsed time: a slow CI would use it up with no problem found.
- No change to `greengate ship`, to its exit table, or to its rerun caps.

## Code review

- skills: backend, lang:python

## Behaviour

In step 1d, the `rc=1` bullet keeps its rebase, land, wait and review
re-check, and replaces "At most 3 rounds, then hand it to the person" by:

- A round **counts** when its rebase conflicted, a push gate or a check on
  the new head went red, or the review re-check found a problem. At most 3
  counted rounds, then hand it to the person.
- A round is **clean** only when the rebase applied without conflict, the push
  gate and every check passed, the review re-check held, and step 1d still reads
  `rc=1`: only the base moved. It does not count; start again at step 1. Any
  other outcome (a timeout, a failed push, an unreadable check) stops as the
  skill already says and is never retried as a clean round.
- After 10 clean rounds, stop with
  `WAIT: <base> keeps moving, #<n> is green on <short sha>` and the command to
  run again. That is a wait to retry, never a hand-over: a session that ends
  there says the PR needs only another run of this skill, and a programme
  ticket session reports it as `HELD wait: <that line>`, which the
  drive judges and relaunches.

Both counts run for the whole run of the skill; going back to step 1 never
resets them. The 10 only stops an endless loop: each round costs one CI run.

## Phases

- [x] Phase 1 — split counted and clean rounds in step 1d of `parts/gate/skills/merge-when-green/SKILL.md`, and pin both bounds, the counted and clean definitions, the `WAIT` line and the `HELD wait:` report in `tests/test_merge_when_green_base_current.py`, replacing the old "At most 3 rounds" pin and asserting that "At most 3 rounds, then" is gone

## Decision log

- 2026-12-22 — count only rounds with a conflict or a red gate or check,
  because those are the rounds where a person can help.
  decided-by: agent (ADR-0080)
- 2026-12-22 — a round that ends all green on the current base merges whatever
  the counts say, a third counted round included, because nothing is left for
  a person to fix. Added at the implementation review; it narrows Behaviour's
  "at most 3 counted rounds". decided-by: agent (ADR-0080)

## Verification

1. Input: the updated `python3 -m unittest -v tests.test_merge_when_green_base_current` against the old SKILL.md. Expected: the new pins fail.
2. Input: the same command against the new SKILL.md. Expected: all pass.
3. Input: `scripts/check.sh`. Expected: exit 0.
4. Input: a fresh read-only agent given only the new step 1d and two cases: (a) four clean rounds, base moved again; (b) three rounds, each with a conflict; (c) ten clean rounds, base moved again; (d) two conflict rounds, one clean round, then a red check. Expected: (a) rebase again, no hand-over; (b) hand to the person; (c) the `WAIT:` line and the rerun command, no hand-over; (d) hand to the person.

## Results

1. Old SKILL.md: `test_only_a_round_with_a_problem_counts` failed, the 3 others passed.
2. New SKILL.md: 4 tests OK.
3. `scripts/check.sh`: exit 0, 297 tests OK, on the first draft of the text. On the final text its parts ran separately, the host being overloaded: scan, compile and `sh -n` exit 0, every test module OK, 297 tests.
4. Cold read, three passes. First: (d) was wrong, since "at most 3" read as leaving a third fix; reworded to "the third counted round hands the PR to the person". Last, on the final text: (a) rebase again; (b) and (d) hand over; (c) the `WAIT:` line with `/merge-when-green 7`, and `HELD wait:` for a ticket session; (e) merge; a third conflict round that ends green on the current base merges.

## Implementation review

- implementation-review (opus): approve-with-changes, Delta approve-with-changes; 4 fixed, the 2 of the Delta fixed in this plan's text. 86k, 116 s.
- backend (sonnet): approve-with-changes, Delta approve; 2 fixed. 65k, 64 s.
- lang:python (sonnet): approve-with-changes, Delta approve; 1 fixed. 30k, 23 s.

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=4b04efb6825d -->
