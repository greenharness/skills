---
status: done
branch: prog/follow-ups/t16-implementation-review-model-replay
repos: [skills]
ticket: skills:follow-ups/t16-implementation-review-model-replay
plan-id: p-01MA26QPDMM73K641TQHST9BEE
---
# Does implementation-review need Opus? A lean check first

## Review panel

👉 **Decide:** none — approve if 10 past blocker reviews re-run once on Sonnet (about $2–4) is the right first test.
📍 skills · 3 phases · next: file t16, then the 10 runs. Panel: backend (sonnet-5-5); earlier full design also lang:python, codex.
**Changed by review:** a missed blocker is re-run once before "keep Opus"; one cost range; files named; an Observed section.
**Verdicts:** delta approve-with-changes → approve; 2 carried; words 612 → 673 (lean rewrite of a 1498-word reviewed design).

## Picture

```
10 past Opus reviews        same tree, its own brief
with a [blocking] finding ──▶ worktree ──▶ Sonnet, one run
          │                                     │
          └──── blocking findings ── compare ───┘
                                        │
                  any blocker missed ──▶ stop, keep Opus
                  all caught ──────────▶ you decide: full replay or switch
```

Ten past reviews that found a blocker are re-run once on Sonnet, and the
check stops at the first blocker Sonnet misses.

## Context

`implementation-review` ran 3,340 times on Opus over 2026-12-01..17 for $1,146
API-equivalent (median context 30k, $0.34 a run). Sonnet costs half. The person
chose a lean check (about $2–4, $8 at most) before any full replay: if Sonnet misses a
blocking finding that Opus raised on the same tree, we stop and keep Opus. The
earlier full-replay design (tools, scoring, 160 runs, about $40) is kept as the
next step only if this check passes.

## Phases

- Phase 1, ticket: file
  `docs/programmes/follow-ups/t16-implementation-review-model-replay.md`
  (type task) in skills, with this plan, on the plan's branch. No code.
- Phase 2, lean check, run by hand from this session, nothing committed but
  the result:
  - Pick 10 past Round 1 implementation-review transcripts since 2026-12-01
    whose final text carries a `[blocking]` finding, at most 2 per repository,
    newest first, from the subagent transcripts measured on 2026-12-17.
  - For each, recover its inputs from the transcript itself: the brief it was
    given (the Read tool_result of the brief path, kept whole, else skip the
    item), and the TREE sha; find the commit whose `greenbelay tree-sha`
    equals it (local refs, then `refs/pull/*/head` fetched into
    `refs/review-replay/*`, deleted after). Skip an item whose commit or full
    brief cannot be found, and take the next.
  - Re-run it once: a detached worktree at that commit under
    `$TMPDIR/review-replay/`, the recovered brief saved beside it, and
    `claude -p --agents '<implementation-review-replay: the installed body, model: inherit>' --agent implementation-review-replay --model sonnet --output-format json`
    with the original prompt's lines (TREE, `Round 1.`, RULES, CANDIDATES,
    brief path), under `timeout 900`, in the worktree. The replay identity
    keeps these runs out of the push hook and the review ledgers. A run whose
    `modelUsage` names another model is discarded and retried once.
  - Compare by hand: each Opus `[blocking]` finding is caught when Sonnet
    reports the same defect (not merely the same file or line) at
    `blocking` or `high`.
  - On a missed blocker, re-run that item once on Sonnet. Stop only if the retry also misses it: the result is "keep Opus". When all 10
    are caught, the result is "passes the lean check".
- Phase 3, record (files: this plan file and memory `spend_breakdown_2026_12.md`; Phase 2 works in `$TMPDIR/review-replay/` with the installed `implementation-review` agent body): the per-item table (repo, Opus blocker, Sonnet caught or
  missed, cost) goes in this plan's Observed and in memory
  `spend_breakdown_2026_12`. A pass goes to the person as a choice, full
  replay (the earlier reviewed design) or switch; a switch is their decision,
  logged in ADR-0042's log (harness.retire-on-evidence). Worktrees and
  `refs/review-replay/*` removed.

## Verification

- 10 items compared, or fewer with a missed blocker named; each run's
  `modelUsage` names Sonnet only.
- Spend summed from `total_cost_usd`: expected about $2–4 (10 runs x $0.17 Sonnet at the median context, up to double for larger blocker-review contexts; the person's $8 is the ceiling).
- `git worktree list` shows no replay worktree; `git for-each-ref
  refs/review-replay` prints nothing.

## Observed

Result: **keep Opus**, at the first item (2026-12-18).

| item | Opus `[blocking]` (Round 1) | Sonnet A | Sonnet B (retry) | cost |
|---|---|---|---|---|
| homelab-preview-operator `84f1101` | helper mutates the slice it is given (`values.immutable-by-default`); fixed after review in `55e683e` "OIDC helper returns a copy" | approve, missed | approve, missed | $0.25 + $0.30 |

- Candidates: 232 Round 1 reviews with a `[blocking]` finding; 14 trees
  resolved to commits (`tree-sha` over local and PR refs); 8 had their brief
  recoverable whole (reviewers read briefs in pages; pages stitched by line
  number, kept only when gap-free to end of file). Only item 01 ran: it was
  the end-to-end test item (second newest of the 8, not the newest as Phase 2
  says), and the stop rule fired on it.
- Deviation, model check: `claude -p` runs were first routed by relais's
  session router (`modelUsage` Sonnet+Haiku, then Haiku alone, $0.02, which
  caught the blocker). Both discarded; reruns with `RELAIS_SESSION_ROUTING=off`
  show `claude-sonnet-5-5` only. The check is "Sonnet only", Haiku included.
- Spend: $0.55 kept, $0.44 discarded, $0.99 in all (API-equivalent).
- Clean-up: replay worktrees removed by trap; `refs/review-replay/*` deleted in
  every repository fetched.
- Reading: one item is thin evidence, as Risks says, but it is the failure the
  seat exists for: a real, fixed blocker that Sonnet approved twice. A full
  replay would not change the decision cheaply; implementation-review stays
  on Opus. A Haiku-routed run caught it once, so a miss is not about model
  size alone; that is noise, not a reason to retry.

## Implementation review

- implementation-review (opus): approve; 1 low fixed (item 01's selection stated); 21k, 20 s.

## Non-goals

- No switch of the model in this plan; no change to the hook, F4b or any seat.
- No scoring tools, no false-alarm measure: the lean check asks only whether
  Sonnet drops blockers.

## Code review

- skills: none — markdown only (a ticket and the plan)

## Risks

- 10 items is a small sample: a pass is evidence for a fuller test, not for a
  switch on its own.
- Today's agent body reads a brief from its day; rules in it may have changed
  since. The brief is recovered whole, so the input is the original one.

## Full reviews (reference)

- backend delta (sonnet, 18k, 16 s): approve-with-changes. medium: retry a missed item once; one cost range. low: name files; add Observed (all applied); header placeholder; Picture omits ticket and record (carried). Confirmation (20k, 41 s): approve.
- The earlier full-replay design (backend, lang:python, codex over 3 rounds) is superseded by the person's choice of the lean check; its findings carry over where they apply (brief recovered whole, replay identity, same-defect matching, switch as the person's decision).

<!-- panel: repos=skills reviewers=backend body-sha=e8c3f0b482e0 -->
