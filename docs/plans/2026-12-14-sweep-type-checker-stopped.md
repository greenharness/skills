---
status: done
branch: prog/follow-ups/t14-sweep-skill-md-type-checker-stopped
repos: [skills]
ticket: skills:follow-ups/t14-sweep-skill-md-type-checker-stopped
plan-id: p-01M9SYKSKFZCKET9EGJGTS7Y9Z
---
# Say in worktree-sweep that a one-off type-checker run is stopped

## Review panel

👉 **Decide:** none — approve if documenting the stop, not changing it, is the bet.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet).
**Changed by review:** verification names input and a mutation check; code review gets reasons.
**Verdicts:** 2 approve-with-changes after round 2; 4 carried (assert `_is_language_server`, picture wording, mutation target); words 165 → 224 (×1.36, edits were verification detail).

## Picture

```
node .../bin/pyright src
  | matches LSP_NAMES
  v
"language server" -> stopped, not held
SKILL.md: names this case (was silent)
```

The picture shows a `pyright src` run reaching the stop verdict, and the doc gap.

## Goal

The sweep's language-server test matches by name or by a script argument, so a
one-off `pyright src` run under `node` is stopped, not held. Decision: keep the
classifier (a type-checker run is short and restarts for free; telling it from
a server needs a flag list that rots) and state the case in `SKILL.md`, with a
test that pins it.

## Non-goals

No change to `classify_proc`, `_is_language_server` or `LSP_NAMES`.

## Code review

- skills: backend, lang:python (ui, ops, cli, contract left out: one doc sentence and one unit test)

## Phases

- [x] Phase 1 — add the test in `tests/test_sweep_live_job.py` (asserts the process is classed as a language server and the verdict is stop, not hold), the sentence in `parts/workflow/skills/worktree-sweep/SKILL.md`, and close the ticket

## Verification

`python3 -m unittest -v tests.test_sweep_live_job`: input `node /x/node_modules/.bin/pyright src` gives verdict stopped (language server), the new test passes and the others are unchanged. Run it once with `"pyright"` removed from `LSP_NAMES`: the new test must fail; restore it. `grep -n pyright parts/workflow/skills/worktree-sweep/SKILL.md` finds the sentence.

## Full reviews (reference)

Round 1: backend approve-with-changes (4 low/medium), lang:python approve-with-changes (3 low). Round 2: both approve-with-changes, carried into implementation.

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=b5358f2e580e -->
