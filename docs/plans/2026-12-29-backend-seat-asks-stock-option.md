---
status: active
branch: prog/follow-ups/f415-skills-plan-review-backend-reads-custom-code
repos: [skills]
ticket: decisions:follow-ups/f415-skills-plan-review-backend-reads-custom-code
users: the backend seat of plan-review, on every plan
plan-id: p-01MB1CPS1MAVS6319T8SV69H2S
---
# The backend seat asks for a stock option

## Review panel
👉 **Decide:** none — approve if one more subtract question is enough, with no hook gate.
**Changed by review:** test-path exclusion restored; empty section counts as absent; verification runs the unreleased prompt.
📍 skills · 1 phase · 354 words · next: Phase 1. Panel: backend (sonnet-5-6).
**Verdicts:** 1 approve; 1 carried; words 260 → 354 (×1.36).
Codex (default model, high): approve-with-changes, 2 medium carried.

## Picture
none: one question added to one prompt; nothing changes how anything flows.

## Goal
The backend seat asks a plan that adds custom code, and weighs no stock tool,
why it does not use one. greenbelay 6.39.0 (installed) already puts
`custom-code:<phases|->` and `stock-option:yes|no` in `counts=`; the prompt
does not read them.

## Phases
### Phase 1: the prompt
- `parts/workflow/agents/plan-review-backend.md`: a fourth "Then subtract"
  question.
  - It reads `custom-code:` and `stock-option:` from the brief's `counts=`;
    with no `counts=` in the prompt (round 2, delta), it reads the plan's
    Phases and `## Stock option` itself; a section with no text counts as
    absent.
  - A non-empty `custom-code:` is not a finding by itself.
  - It asks only when `stock-option:no` and the plan adds a new script,
    service, operator or wrapper: a new source file (test and fixture paths
    excluded) or Dockerfile in a listed phase, or a CRD, operator manifest
    or service directory in any phase, even with `custom-code:-`.
  - A file is new when the phase says so or Glob does not find it in the
    repository.
  - The finding is `[high]` and asks for a `## Stock option` section naming
    the stock tool and why it is not used; "None, because X" is accepted.

## Verification
A general-purpose `sonnet` agent followed the worktree's prompt on fixture plans.

| Input | Expected | Actual |
|---|---|---|
| `sh scripts/check.sh` | exit 0 | exit 0, 344 tests OK |
| new `.sh`, no `## Stock option` | `[high]` | `[high]` |
| new `.sh`, empty section, no `counts=` | `[high]` | `[high]` |
| new CRD manifest, without `counts=` and with `custom-code:-` | `[high]` | `[high]` both |
| edited `.py` plus `tests/test_x.py` | none | none |
| new `.css` only | none | none |
| new `.sh`, section naming a stock tool, with and without `counts=` | none | none both |
| new `.sh`, "None, because X", with and without `counts=` | none | none both |

## Decision log
- relais run `run-663c8f60c8daa-ceb2` ended `blocked (baseline_unrunnable)`:
  `relais.toml` caps `check.sh` at 120 s and it took 157 s here. Its candidate
  was applied by hand and checked as above; the ticket is held, not closed.

## Implementation review
approve, no findings (tree `5b4b546065a6`, 29k tokens, 46 s). Left: PR, merge and ticket closure.

## Non-goals
No greenbelay change, no hook or gate, no new release of the skills tarball
in this plan. Installed seats ask only once the next skills tag is pinned in
grh's `catalog.toml`.

## Code review
- skills: none — markdown only

## Full reviews (reference)
backend round 1: approve-with-changes, 36.6k tokens, 62 s. 1 [high] trigger dropped test/fixture exclusion, new-vs-edited, manifests under `custom-code:-`; 2 [medium] empty section counted as present; 3 [high] no release for installed seats; 4 [medium] verification did not run the unreleased prompt. All applied.
backend round 2: approve, 18.3k tokens, 17 s. 1-4 resolved; 5 [low] "listed phase" undefined without `counts=`, carried into implementation.
codex (high effort): approve-with-changes. 1 [medium] enumerate the five extensions; 2 [medium] verify an accepted Stock option, both reasons, both brief modes. Both carried into implementation.

<!-- panel: repos=skills adds= reviewers=backend body-sha=d08397f248f0 -->
