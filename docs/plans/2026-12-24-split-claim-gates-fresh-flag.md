---
status: done
branch: prog/follow-ups/fiery-crow-split-the-fresh-flag-of-live-claim-and-ticket-cl
repos: [skills]
adrs: []
ticket: skills:follow-ups/fiery-crow-split-the-fresh-flag-of-live-claim-and-ticket-cl
plan-id: p-01MAK0KBV9ZRP0YFR1J5SW3M0Y
---
# Split the claim gates' fresh flag

## Review panel

👉 **Decide:** none — approve if two named functions per gate read better than a flag.
📍 skills · 1 phase · 1 PR · next: Phase 1. Panel: backend, lang:python (sonnet-5-6). ⚠ codex: usage limit, did not run.
**Changed by review:** tests that the uncached variants write no cache and report each failure; exact grep path; dry run against `origin/main`.
**Verdicts:** 1 approve, 1 approve-with-changes; 0 carried; words 468 → 526 (×1.12); remove 0, merge 0.
📄 Full reviews: [reviews](2026-12-24-split-claim-gates-fresh-flag.reviews.md)

## Picture

```
 today                              after this plan
 local_gates -> gate(wt)            local_gates -> gate(wt)      cached read
 remove -> gate(wt, fresh=True)     remove      -> gate_now(wt)  new read
                                                    \_ one shared verdict
```

Each gate becomes two functions, one per moment it is asked, over one shared verdict.

## Goal

In `sweep.py`, `live_claim` and `ticket_claim_gate` take a `fresh` bool that
picks between two behaviours: the per-pass cached read for classify, and the
uncached re-check right before a removal. Each becomes two named functions, so
a call site says which one it wants. Behaviour is unchanged.

## Non-goals

- Any change to a verdict, reason, log line, timeout, cache or lock scope.
- Merging the board gate and the relais gate.
- `SKILL.md`: it names none of these functions.

## Code review

- skills: lang:python (backend left out: a refactor inside one script, no service, data or contract change)

## Behaviour

All in `parts/workflow/skills/worktree-sweep/sweep.py`:

| today | classify (cached) | before removal (uncached) | shared |
|---|---|---|---|
| `live_claim(wt, fresh)` | `live_claim(wt)` | `live_claim_now(wt)` | `board_verdict(wt, answer)`, and a read that reports its failure |
| `ticket_claim_gate(wt, fresh)` | `ticket_claim_gate(wt)` | `ticket_claim_gate_now(wt)` | `ticket_of(wt)`, `holders_verdict(...)` |
| `holders(fresh)` | `holders()` | `holders_now()` | a read that reports its failure |

`holders` is split too: otherwise the flag only moves down one level.

Kept exactly:
- a failed read is logged and printed once per read, and cached by the cached
  variant only; the `_now` variants neither read nor write a cache;
- both board variants hold only the repo's lock across the board call; both
  holders variants hold `_holders_lock` across relais's;
- a branch that is not `prog/<slug>/<id>` never asks relais.

`remove()` calls the two `_now` variants; `local_gates()` the other two. No
function in the file keeps a `fresh` parameter.

## Phases

- [x] Phase 1 — split the functions, move the two callers in `remove()`, and
  stub `live_claim_now` beside `live_claim` where tests stub it:
  `parts/workflow/skills/worktree-sweep/sweep.py`,
  `tests/test_sweep_live_claim.py`, `tests/test_sweep_interrupted_remove.py`,
  `tests/test_sweep_procs.py`

After the merge, copy the merged `sweep.py` over
`~/.claude/skills/worktree-sweep/sweep.py` when that file equals a
committed version (no hand edits); otherwise leave it and report it. Today it is
the version before PR #168, so the copy also brings that merged change.

## Decision log

- 2026-12-24 — the cached variants keep their names and the uncached ones get
  `_now`, because the tests' existing calls then stay valid.
  `decided-by: agent (ADR-0080)`.

## Verification

- `scripts/check.sh` exits 0. The existing assertions are unchanged: the
  stubs gain the new name, and new tests in `tests/test_sweep_live_claim.py`
  call `live_claim_now` and `ticket_claim_gate_now` twice each with a failing
  read: `_board_cache` and `_holders_cache` stay empty, and each call reads
  and logs once.
- `grep -n 'fresh: bool\|fresh=' parts/workflow/skills/worktree-sweep/sweep.py`
  prints nothing and exits 1.
- Mutation: with `remove()` calling the cached variants, the re-check tests of
  both gates fail; restored, they pass.
- The old (`origin/main`, not the installed copy) and the new
  `sweep.py --repo skills`, dry run one after the other: the same verdict and
  reason per worktree, with at least one `prog/<slug>/<id>` worktree reaching
  the claim gates. This covers the classify path only; the `_now` variants
  are covered by the tests.

## Verification results

- `scripts/check.sh` on the branch rebased onto `ee3096e`: exit 0, 320 tests OK in 157 s.
- `grep` for `fresh: bool` or `fresh=` in `sweep.py`: no match.
- Mutation, before the rebase (`sweep.py` did not move on main): `remove()` calling
  the cached variants gives 27 failures in the re-check tests of both gates;
  `_now` variants writing a cache fail the two new tests.
- Dry run, `origin/main` against the new file, `--repo skills`: identical output,
  three `prog/` worktrees past both gates. The board's real JSON was replayed
  through a stub (the live call took 30 s, at the sweep's limit).
- relais run `run-66358a065274d-622d` wrote the code and ended `blocked`
  (`admission_wait_exhausted`: no host slot for 1800 s, no check failed). Its
  candidate was applied by hand and verified as above.

## Implementation review

- implementation-review (opus): approve on the rebased tree, no findings, 36k tokens, 18 s.
  Before the rebase: approve-with-changes, 41k; missing suite result and phase tick, both fixed.
- lang:python (sonnet): approve-with-changes, 28k, 16 s. low: a `HoldersAnswer`
  alias; deliberate: the spelled-out type predates this split.

## Outcome

Shipped as planned. No function in `sweep.py` takes a `fresh` flag.

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=7da4cf7d4869 -->
