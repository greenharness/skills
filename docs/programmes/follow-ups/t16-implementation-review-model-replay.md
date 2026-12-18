+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Does implementation-review need Opus

## Question

Filed 2026-12-18 from a cost breakdown of 2026-12-01..17 transcripts.
`implementation-review` ran 3,340 times on Opus for $1,146 API-equivalent
(median context 30k, $0.34 a run). On 2026-11-29 (`e1906f8`) every other review
seat moved to Sonnet; implementation-review stayed on Opus as the gating
advisor, unmeasured. Does Sonnet catch the blocking findings Opus raises on the
same tree?

## Look at

- The plan `docs/plans/2026-12-18-implementation-review-model-replay.md`: a
  lean check of 10 past reviews with a `[blocking]` finding, one Sonnet run
  each, stop at a blocker missed twice.
- `parts/workflow/agents/implementation-review.md`: `preferred-model: opus`.
- ADR-0042 `harness.retire-on-evidence`: a seat is judged by replay, and a
  switch is the person's decision, logged.

## Answer looks like

A per-item table in the plan's Observed: "keep Opus" with the missed blocker
named, or "passes the lean check", handed to the person as a choice between
the full replay and a switch.

## Resolution

gist: keep Opus; Sonnet approved a real, fixed blocker twice on the first item.

The lean check (plan `docs/plans/2026-12-18-implementation-review-model-replay.md`,
Observed) re-ran the homelab-preview-operator review of `84f1101` on Sonnet
with relais routing off: both runs approved, missing the Opus blocker (a helper
mutating its slice argument), which the author fixed in `55e683e`. Spend $0.99
API-equivalent. No switch, so nothing to log in ADR-0042.
