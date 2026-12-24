---
status: done
branch: prog/follow-ups/t33-sweep-removes-live-claimed-fresh-worktree
repos: [skills]
adrs: []
ticket: skills:follow-ups/t33-sweep-removes-live-claimed-fresh-worktree
plan-id: p-01MAGR58KQ6HE94S0NAXPKNH1T
---
# The sweep keeps a fresh worktree whose ticket is claimed

## Review panel

👉 **Decide:** none — approve if a relais work claim alone should keep a `prog/` worktree.
📍 skills · next: Phase 1. Panel: backend, lang:python (sonnet-5-5), codex.
**Changed by review:** unreadable claims keep the worktree; failures never cached as empty; `remove()` rereads the branch.
**Verdicts:** 6 approve-with-changes; 6 carried; words 444 → 580 (×1.31, fail-open fixes); remove 0, merge 0.
📄 Full reviews: [reviews](2026-12-23-sweep-keeps-claimed-ticket-worktree.reviews.md)

## Picture

```
 worktree on prog/<slug>/<id>, no commits, never written in

 today   board owner (worktree record): none ----------> REMOVED

 after   board owner: none
         relais holders: <slug>/<id> is held ----------> KEPT
         relais holders: no answer --------------------> KEPT (unknown)
```

A ticket claim is now read from relais itself, not only from the worktree's owner record.

## Goal

`worktree-sweep` keeps a `prog/<slug>/<id>` worktree while relais holds a work
claim on that ticket, whether or not any session has written in the worktree.
Two causes removed `relais-wt-t62` on 2026-12-22: the board call timed out, and,
even had it answered, its `owner` is greenbelay's per-worktree record, which
did not exist (the claim was taken from the main checkout, so only the ticket
was recorded). t30 fixes the first; this plan fixes the second.

## Non-goals

- The board timeout and what the board gate does without an answer (t30).
- Changing relais or greenbelay, or relais's liveness rule.
- Worktrees not on a `prog/<slug>/<id>` branch.

## Code review

- skills: lang:python (one new gate in sweep.py plus its tests)

## Behaviour

In `parts/workflow/skills/worktree-sweep/sweep.py`, after the board's claim
gate, both at classify (`local_gates`) and right before removal (`remove()`):

- Only for a branch of the exact shape `prog/<slug>/<id>`; any other branch
  runs no holders command.
- `remove()` rereads the worktree branch first: a branch other than the
  classified one gives HOLD, an unreadable one UNKNOWN.
- `relais programme holders --json` (relais's read-only list of held claims;
  0.07 s measured, 10 s timeout). One call per classify pass, cached under a lock,
  a failure cached as a failure (never as an empty list); `remove()` reads afresh.
- A hold whose ticket `slug` and `id` equal the branch's gives HOLD
  `ticket claim live: <slug>/<id> / <session>`. `repo_key` is not compared: a
  ticket's map may live in another repository, and a same-named ticket
  elsewhere only keeps one worktree longer.
- relais missing, a failed or timed-out call, or output without a `holds` list
  gives UNKNOWN `claim check unavailable: relais holders: <cause>`, logged once per
  pass, and the worktree stays.
- `skipped` (claim files or programme directories relais could not read) gives
  the same UNKNOWN when an entry is `<repo_key>/<slug>/<id>` for this ticket or
  `<repo_key>/<slug> (<error>)` for its programme; so does a ticket hold without
  `slug` and `id`. `complete: false` alone is normal and is not UNKNOWN.
- Which claims count is relais's rule: released claims, ended sessions and
  claims not refreshed for 8 hours are not listed.

`SKILL.md` names the second gate.

## Phases

- [x] Phase 1 — the gate, its tests and its text:
  `parts/workflow/skills/worktree-sweep/sweep.py`,
  `parts/workflow/skills/worktree-sweep/SKILL.md`,
  `tests/test_sweep_live_claim.py`, `tests/test_sweep_procs.py`

## Verification

- A real git worktree at `origin/main` with no commits and a held claim on its
  ticket is HOLD at classify and refused by `remove()`; both tests fail first.
- Unavailable causes (missing, non-zero, timeout, bad JSON, no `holds`) give
  UNKNOWN; a branch that is not a ticket's makes no call.
- `LiveClaim.setUp` stubs the holders read; the sweep tests pass with no `relais`
  on PATH.
- `holds: []` with this ticket, or its programme, in `skipped` gives UNKNOWN;
  another ticket in `skipped`, or `complete: false` alone, passes.
- Piloted run: a scratch repository with an idle worktree on this ticket's
  branch name, dry run with this session's live claim: old `sweep.py` says
  SWEEP, new says HOLD.
- Two ticket worktrees and one failing call: both are UNKNOWN, one call, one log
  line.
- `scripts/check.sh`.

## Decision log

- 2026-12-23: a partial answer of any kind but `local_only` or `not_supported`
  is UNKNOWN (round 2), and `skipped` entries match whatever the `repo_key`.
- 2026-12-23: only a failed holders call is logged; other UNKNOWN causes show in
  the verdict's reason.
- 2026-12-23: `tests/test_sweep_procs.py` added to Phase 1: its fake worktree
  needs a branch stub.

## Verification results

- New tests on the previous `sweep.py`: the claim tests error (the gate does
  not exist). The behavioural red is the piloted run below.
- Piloted run, fresh idle worktree, live claim: previous script `SWEEP`, new
  script `hold ticket claim live`.
- `scripts/check.sh`: exit 0, 308 tests OK.
- Sweep tests with no `relais` on PATH: 103 run, OK, 1 skipped.
- Dry run `--repo skills` with the board timing out: this ticket's worktree held
  by its claim.

## Implementation review

- implementation-review: approve-with-changes; fixed: phase tick, results, plan text, one-line stderr, names (50k, 73 s).
- implementation-review: deliberate: `fresh` flag kept, the shape `live_claim` beside it already has; no decided code rules.
- lang:python: approve-with-changes; fixed: `subTest` in table-driven tests (27k, 31 s).
- Delta: implementation-review approve-with-changes, only the deliberate `fresh` flag left (42k, 72 s); lang:python approve (18k, 11 s).

## Outcome

Shipped as planned: a second claim gate in `sweep.py`. The installed sweep
picks it up with the next skills release.

<!-- panel: repos=skills reviewers=backend,lang:python,codex body-sha=57b5ca122563 -->
