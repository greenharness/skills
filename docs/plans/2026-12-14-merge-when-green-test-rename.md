---
status: done
branch: prog/follow-ups/t10-merge-when-green-test-name
repos: [skills]
ticket: skills:follow-ups/t10-merge-when-green-test-name
plan-id: p-01M9RZPQHXR3HEXAHV1VJV9ZTY
---
# Rename the merge-when-green ship-call test

## Review panel

👉 **Decide:** none — approve if a one-line test rename is all it is.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet).
**Changed by review:** verification uses `-v` and a grep; phases merged; old name in history noted.
**Verdicts:** 2 approve after round 2; 1 carried (ticket file keeps old name by design); words 109 → 171.

## Picture

```
test_alone_and_foreground  ->  test_ship_call_alone_and_foreground
(same three assertions, same file)
```

The picture shows the one method renamed, with its assertions untouched.

## Goal

`tests/test_merge_when_green_ship.py::test_alone_and_foreground` says what
it pins only by its position. Rename it to
`test_ship_call_alone_and_foreground`: it pins that the skill text says the `greengate ship` call
stands alone in its command and runs in the foreground (a wording test, not a run of the call).

## Non-goals

No change to its assertions or to any skill text. The old name stays in the historical plan `docs/plans/2026-12-13-merge-when-green-greengate-ship.md` (a record, not a reference).

## Code review

- skills: none — a one-line test rename, no behaviour

## Phases

- [x] Phase 1 — rename the test method in `tests/test_merge_when_green_ship.py` and close the ticket with its Resolution in `docs/programmes/follow-ups/t10-merge-when-green-test-name.md`

## Verification

Input: `python3 -m unittest -v tests.test_merge_when_green_ship`. Expected: the output has the line `test_ship_call_alone_and_foreground ... ok`, all tests pass, and the test count is unchanged. Input: grep for `test_alone_and_foreground` in `tests/`. Expected: no match.

Actual: 9 tests OK; `test_ship_call_alone_and_foreground ... ok` listed; the grep for the old name in `tests/` returns nothing.

## Implementation review

- implementation-review: approve-with-changes; 3 findings: plan ticked and result recorded (fixed), ticket wording corrected (fixed); opus. Delta below.

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=c7608e0426f7 -->
