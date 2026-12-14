---
status: open
branch: prog/follow-ups/t14-sweep-skill-md-type-checker-stopped
repos: [skills]
ticket: skills:follow-ups/t14-sweep-skill-md-type-checker-stopped
---
# Say in worktree-sweep that a one-off type-checker run is stopped

## Picture

```
node .../bin/pyright src  --matches LSP_NAMES-->  "language server"  -->  stopped, worktree not held
SKILL.md: silent today  ->  names this case; a test pins it
```

## Goal

The sweep's language-server test matches by name or by a script argument, so a
one-off `pyright src` run under `node` is stopped, not held. Decision: keep the
classifier (a type-checker run is short and restarts for free; telling it from
a server needs a flag list that rots) and state the case in `SKILL.md`, with a
test that pins it.

## Non-goals

No change to `classify_proc`, `_is_language_server` or `LSP_NAMES`.

## Code review

- skills: none — one test and one sentence of skill text

## Phases

- [ ] Phase 1 — add the test in `tests/test_sweep_live_job.py`, the sentence in `worktree-sweep/SKILL.md`, and close the ticket

## Verification

`python3 -m unittest -v tests.test_sweep_live_job`: the new test passes and the others are unchanged.
