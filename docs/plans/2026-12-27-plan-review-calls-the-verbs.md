---
status: active
branch: prog/mechanical-verbs/t15-seat-prompt-prose-cut
repos: [skills]
ticket: decisions:mechanical-verbs/t15-seat-prompt-prose-cut
plan-id: p-01MAV18YW74Y11ENXJ0NFNNGMA
---
# The plan-review skill calls the seat and section verbs

## Review panel

👉 **Decide:** none, approved with the programme.
📍 skills · 494 words · next: edit the skill. Panel: backend (sonnet-5-6).
**Changed by review:** Full reviews above the comment; section limits, brief slot and carried notes stated; phases merged.
**Verdicts:** 1 approve; 1 carried; words 311 → 494 (×1.59).

## Picture

```
plan-review skill          before              after
  step 0 comment           typed by hand  -->  plan-panel --write-comment
  steps 2,3,5 prompts      assembled      -->  plan-panel --seats
  step 4 dispositions      flags or JSON  -->  flags only
  step 7 counts, verdicts  typed by hand  -->  plan-review section
```

Each hand-typed or hand-assembled step of the skill becomes one verb call.

## Goal

G4: skills and `~/.claude/CLAUDE.md` drop the prose each verb absorbs. No verb
takes a judgement (N1): the skill keeps only the decision each verb leaves open.

## Phases

1. In `parts/workflow/skills/plan-review/SKILL.md`, replace hand procedures
   with the verbs greenbelay 6.34.0 released:
   - step 0: `plan-panel --write-comment --repos a,b [--adds=x]` writes the
     machine comment, BEFORE `plan-panel --code-review` (which reads it);
   - steps 2, 3 and 5: `plan-panel --seats --round N [--brief --terms w]`
     prints the shared brief and each seat's prompt. The session pastes the brief
     over each `{shared brief}` line, runs the design lookup when the brief asks
     and replaces that instruction with its block, and leaves `unavailable:`
     lines visible to the seats. Kept: the terms, the
     round, the design lookup, the parallel launch, and in round 2 the
     round-1 findings, the plan diff and a `rework` seat the verb omits;
   - step 4: drop the stdin JSON fallback of `record` and `plan-apply`;
     `plan-apply`'s stdin `patch` object stays;
   - step 7: `plan-review section --next` writes the counts and verdicts
     lines and `--write-comment` refreshes the comment. `## Full reviews` goes
     ABOVE the comment written at step 0 (the verb exits 1 on a comment that
     is not the last line). Kept: Decide, Changed
     by review, Codex, earlier-round seats, the `remove`/`merge` clause. These
     are added AFTER the verb, and again after any rerun (step 8), because it
     replaces both lines. When it exits 1 for no recorded reviews (skip,
     failed `record`), both lines are written by hand. Step 5 records a
     carried finding with a disposition flag plus its note (`--accept role#n
     --note role#n='carried …'`), or it counts 0. `record` takes no Codex
     finding, so 6b's carried ones are added to the count by hand.
   Then, in the same phase: release the next skills tag, install it on this
   machine, and record the lines removed and added per change, and the install
   date, in the Resolution of
   `docs/programmes/mechanical-verbs/t15-seat-prompt-prose-cut.md` (decisions).

## Non-goals

- No greenbelay change, and no edit of `~/.claude/CLAUDE.md` (ticket t18).
- Step 8 (a person's change) keeps `plan-sha --block`: `--seats` prints
  `Round N.`, never `Delta.`.

## Verification

- `scripts/check.sh` exits 0. Observed: exit 0 (319 tests on the first edit).
- On a scratch plan: `--write-comment --repos skills` leaves the comment as the last line; `--seats --round 1 --brief --terms x` prints one `=== shared brief ===` and one section per `plan-panel` seat; after `record`, `section --next y` writes the `📍` and `**Verdicts:**` lines; with Full reviews added above the comment, `--write-comment` exits 0.
- The installed `~/.claude/skills/plan-review/SKILL.md` equals the released file. Checked after the release, recorded in the ticket's Resolution.
- Observed on a copy of this plan (greenbelay 6.38.0): `--write-comment` kept the comment last; `section --next y` wrote both lines; `--seats --round 1 --brief --terms x` printed the brief and one seat. `record` with no flags and an open stdin hangs: the skill says to end it with `</dev/null`.

## Code review

- skills: none — markdown only
- decisions: none — markdown only

## Implementation review

- Round 1 (opus): approve-with-changes; hand-written line shape and recording late rounds, both fixed. 72k, 62 s.
- Delta (opus): approve. 21k, 12 s.

## Full reviews (reference)

- r1 backend (sonnet): approve-with-changes; 5 findings, all accepted; 60k, 65 s.
- r2 backend (sonnet): approve-with-changes; 1 accepted, 1 carried (run the checks on a scratch copy of this plan); 49k, 55 s.
- delta backend (sonnet): approve; 13k, 7 s.
- codex: not run (optional).

<!-- panel: repos=skills adds= reviewers=backend body-sha=815ed636ee3c -->
