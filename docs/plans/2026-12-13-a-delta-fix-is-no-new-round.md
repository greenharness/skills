---
status: done
branch: prog/follow-ups/f209-review-round-after-a-comment-only-fix
repos: [skills]
adrs: [ADR-0035]
ticket: decisions:follow-ups/f209-review-round-after-a-comment-only-fix
plan-id: p-01M9RQQZEKJKT1PK0K58TXQXZV
---
# A Delta's fix is no new review round

## Review panel

👉 **Decide:** none — approve if a fix of a Delta's findings gets one confirming Delta and never a fresh round 1.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet-5-5), codex (gpt).
**Changed by review:** the confirming Delta named as the one exception to "no third pass"; correctness defects in comments go to the person; the test's slice and phrases.
📄 Full reviews: [reviews](2026-12-13-a-delta-fix-is-no-new-round.reviews.md)
**Verdicts:** round 1 2 approve-with-changes; round 2 backend approve-with-changes, lang:python approve; codex 1 high applied; 5 carried; words 490 → 604 (×1.23); remove 0, merge 0.

## Picture

none: one wording rule in one skill has no shape to draw.

## Goal

On greengate #430 (then amont) code review took four passes beyond the
first, each behind a ~17 min commit gate: round 1, Delta, then a "fresh
round 1 on the fix", then another Delta, for findings that were mostly
comment wording. worktree-task F4b step 6 says what a round-1 fix
triggers (the Delta) and what a surviving `rework` triggers (the person),
but not what a fix of a **Delta's** `approve-with-changes` finding
triggers, so the agent restarted at round 1 and the "no third pass" bound
never closed. This plan closes that gap in the skill text.

## Non-goals

- No hook change. greenbelay's implementation-review hook binds a pass to
  a tree or a branch patch, not to a round number (round words appear
  only in its tests), so the rule needs no hook. A comment-blind patch
  carry is ruled out: Rust `///` comments are doctests, and comments carry
  directives (`// SAFETY:`, `//go:build`, `# noqa`, `// eslint-disable`),
  so a carry that ignored them would pass an unreviewed behaviour change.
- No greengate gate change. A comment-only commit still runs the commit
  gate, for the same reason. A plan-line fix already skips both: the
  gate's canonical key and the review's branch patch leave out
  `docs/plans/` (ADR-0035).
- The red-CI fix in F9 and `Fix` after the marked question keep their
  fresh round 1.

## Code review

- skills: backend (lang:python left out: a text-pinning unittest with no logic)

## Behaviour

worktree-task F4b step 6 gains one rule after the Delta sentence:

- A Delta that says `approve-with-changes` ends the rounds. Its findings
  never start a round 1. The one confirming Delta below is the only pass
  after it, and the one exception to "no third pass".
- A finding that asks only for a comment or wording change rides in the
  same commit as another fix when there is one. Otherwise it is fixed
  when the comment states something false, and recorded
  `deliberate: wording, after the Delta` when it is style or placement.
- A fix of a Delta finding is reviewed by one more Delta on the
  interdiff (`review-brief --interdiff <head>`), never a fresh round 1.
  A `rework`, or a correctness defect in code, comments, documentation
  or instructions (a doctest, a directive, a false claim), found there
  goes to the person with the marked question, as a surviving `rework`
  does. Only a cosmetic style or placement finding it raises is named
  deliberate, or fixed only in `docs/plans/`: it starts no further pass.
- Each round's fixes land as one commit (a lone wording fix is its own
  commit), so the gate runs once per round.
- A fix confined to `docs/plans/` needs no pass: the push carries the
  review by patch.

## Phases

- [x] Phase 1 — the rule and its test: `parts/workflow/skills/worktree-task/SKILL.md`, `tests/test_worktree_task_delta.py`
  The test slices F4b step 6 (`6. \`approve\`, or` up to the next step) with a `section()` helper like tests/test_merge_when_green_ship.py. It asserts the new phrases ("never start a round 1", `deliberate: wording, after the Delta`, "one commit", the `docs/plans/` exemption). It also asserts "no third pass" is still in the slice.

## Verification

- Input: `python3 -m unittest tests.test_worktree_task_delta`. Expected:
  passes on HEAD; fails with SKILL.md reverted to `origin/main` (`git checkout origin/main -- parts/workflow/skills/worktree-task/SKILL.md`, run, then restore).
- Input: `python3 -m unittest discover tests`. Expected: every test OK.

**Observed (2026-12-13, on 2b7b0b4):** `tests.test_worktree_task_delta` ran
7 tests OK; with SKILL.md copied from `origin/main` it gave
`FAILED (failures=6, errors=1)`, every test red, then the file was restored.
`python3 -m unittest discover tests` ran 253 tests OK in 403 s.

**Observed (2026-12-13, on 6696b98, after CI's content scan refused the
ADR id in SKILL.md):** `./scripts/check.sh` exit 0, no machine-specific
match, 253 tests OK.

## Decision log

- 2026-12-13 — skill rule, not hook or gate: the hook already binds per
  tree, and a comment-blind skip is unsafe (see Non-goals).
- 2026-12-13 — the shipped rule is wider than Behaviour, from the review:
  a Delta ends the rounds for each seat (profiles too), and any finding
  of the confirming Delta beyond cosmetic style or placement (a missed
  case included, not only a correctness defect) goes to the person. The
  bound test checks that the confirming Delta is named as the exception
  before "There is no third pass".

## Implementation review

- implementation-review (opus): approve-with-changes, then Delta approve-with-changes. Fixed: every fix of a Delta's findings gets the confirming Delta; the Delta's plan-only findings land here (22k + 22k, 57 s).
- implementation-review (opus), on the CI fix 6696b98: approve (21k, 24 s); finding fixed: the `check.sh` run recorded.
- backend (sonnet): approve-with-changes, then Delta approve. Fixed: non-cosmetic findings go to the person, "for each seat", an order test. Deliberate: "ends the rounds" stays, its exception named first (18k + 14k, 28 s).

<!-- panel: repos=skills adds= reviewers=backend,lang:python,codex body-sha=c36dda6c0eac -->
