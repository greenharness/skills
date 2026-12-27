---
status: done
branch: prog/follow-ups/t08-merge-when-green-ship-measure
repos: [skills]
adrs: []
ticket: skills:follow-ups/t08-merge-when-green-ship-measure
plan-id: p-01MATVRFY673RMEHN3N6SFWB1J
---
# Roll merge-when-green back off `greengate ship`

## Review panel

👉 **Decide:** none — approve if the written roll-back rule outranks the doubt that rolling back lowers polls.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet-5-6), codex.
**Changed by review:** judged head recorded in step 1 and pinned on merge; both test files; which threshold decides.
**Verdicts:** 2 approve (final); 1 carried; words 400 → 699 (×1.75), from blocking and correctness fixes; remove 0, merge 0.

## Picture

```
today:  GitHub maintenance PR -> greengate ship <n> -> exit table
        every other PR        -> manual path (steps 2-6) or R&D

after:  every PR              -> manual path (steps 2-6) or R&D
        record <head-sha>; wait: greengate ci wait; after step 1d, head unchanged:
        merge: gh pr merge --match-head-commit <head-sha>
```

The picture shows that one branch of the skill goes away and the manual path gains the head pin.

## Goal

The greengate ship plan set a 14-day measure with a roll-back rule
(`greengate:docs/plans/2026-12-12-greengate-ship-wait-checks-merge.md`,
Measurement), and ticket t08 says: roll the skill text back if any threshold
is crossed. Two are crossed, so GitHub `maintenance` PRs go back to the manual
path of `merge-when-green`.

Counted over agent `Bash` calls, 2026-12-13 16:09 to 2026-12-27 05:11, against
the 14 days before:

- `gh pr checks` polls: 3,516 before, 3,657 after. The rule needs a 30% fall.
- Pending at the cap, which the plan numbered exit 11 and greengate now numbers
  75: 38% of 2,465 `ship` calls. The rule allows 10%.
- Not crossed: exit 13 none; no merge on an unjudged sha through `ship`.

The poll threshold alone decides. The 38% counts pending at a 540 s cap, not
the planned hour, and `greengate ci wait` has the same cap. The 3,516 baseline
is a recount with the same method as 3,657; the ticket's earlier figure was
1,047, and the threshold is crossed against either.

Known cost, stated once: hand merges rise. On GitHub step 4 keeps the
judged-head pin with `--match-head-commit`. Step 1d (base check) and
`greengate ci wait` stay.

## Changes

In `parts/gate/skills/merge-when-green/SKILL.md`:

- 1c: remove the path choice. Every PR takes steps 2 to 6, or the R&D branch. Reword "1c's path" in 1a and "The Manual path's step 3" in 1d.
- 1d: keep, without the sentences about the One call.
- Steps 1, 2 and 4: record `headRefOid` as `<head-sha>` once in step 1, before mode selection or the docs-only exemption. Use that exact SHA for step 1a's mode/workflow reads, step 1b's exemption checks, and subsequent judgement. Step 2 uses the recorded SHA without recapturing it. Every restart at step 1, including after a rebase and push, repeats mode selection and exemption checks for the newly recorded head. A later `headRefOid` read, step 1d's in step 3 included, never replaces it: one that differs goes back to step 1 without merging. After 1d's own rebase and push, the new head is recorded anew. On GitHub merge with `--match-head-commit <head-sha>`; a merge rejected because the head moved goes back to step 1, at most 3 times; any other rejection is reported and stops.
- Remove the **One call: `greengate ship`** section and its exit table, and
  the "Manual path" paragraph that introduces the fallback.
- Keep everything added since PR #88 that does not depend on `ship`: step 1d's
  round counts, the DRAFT rule, `greengate ci wait`, the R&D rules.

In `tests/`: `test_merge_when_green_ship.py` pins that the skill makes no
`greengate ship` call, that step 4 is the merge, that the step 4 slice (up to `5. **If any check`) contains `--match-head-commit <head-sha>`, that step 1 records `<head-sha>` before mode selection and exemption checks, that those decisions use the recorded SHA, that step 2 retains it, and that the equality rule is there, and keeps the two tests of
`--auto` and of `greengate ci wait`. `test_merge_when_green_base_current.py`
ends its slice at `2. **Wait for the checks` and drops the pin "a base that moves during its poll is not caught". The `--auto` test drops its assertion on "Never run `gh pr merge` or `--auto`" and keeps the standing-rule one.

## Phases

- [x] Phase 1: edit `parts/gate/skills/merge-when-green/SKILL.md`, `tests/test_merge_when_green_ship.py` and `tests/test_merge_when_green_base_current.py`. The dated line in t06's Resolution is left to the programme fold (a ticket session touches no other ticket).

## Verification

- `python3 -m unittest discover -s tests -p 'test_merge_when_green*.py'` passes.
- `scripts/check.sh` passes.
- ``grep -cE 'greengate ship|`ship`|One call|Manual path|1c' parts/gate/skills/merge-when-green/SKILL.md`` prints 0.

## Non-goals

- greengate's `ship` verb, its docs and its other callers.
- Refreshing the installed skill (filed by the fold).

## Code review

- skills: none — markdown and a text test only

## Verification results

- `test_merge_when_green*.py`: 30 tests pass.
- `scripts/check.sh`: exit 0, `Ran 319 tests … OK`.
- The `grep -cE` above prints 0.
- relais run `run-66395fdce78f1-576b`: accepted, one attempt.

## Implementation review

- Round 1: approve-with-changes (1 medium, 3 low): the unjudged-sha row says how it was checked; moved-head restarts capped at 3; the queued-merge clauses pinned; check output recorded.

## Full reviews (reference)

- backend round 1: approve-with-changes (head pin, tests, dangling references, deciding threshold, files); 37k tokens, 37 s. Round 2: approve-with-changes (pin overwritten by a re-read; picture; backticks). Final deltas: approve.
- lang:python: approve-with-changes (recorded sha replaced or unset; unbounded restart; no failing test for the pin); 36k tokens, 48 s. Delta: approve.
- codex: approve-with-changes. High, applied: capture the head before mode selection and the docs-only check.
- Carried into implementation (codex#2, medium): after step 4 read the PR's state and merged head before the fast-forward and handoff; a queued or unreadable outcome is reported and stops.

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=0b80a94cd3ca -->
