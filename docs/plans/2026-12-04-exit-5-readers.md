---
canonical: decisions:docs/plans/2026-12-04-exit-5-readers.md
phases: [1]
status: done
ticket: decisions:project-modes/t24-exit-5-readers
canonical-plan-id: p-01M8ZHD7M6M9CJJV82P9SAM7B8
---
# Land's readers know exit 5 (pointer)

Part of [Land's readers know exit 5](https://github.com/fredericrous/decisions/blob/main/docs/plans/2026-12-04-exit-5-readers.md).
This repository carries Phase 1: the worktree-task and relais-verified-push skills say what `greengate land` exit 5 (`answer-needed`) means and what to do next.

## Code review

- skills: none — two sentences of skill prose, checked by reading.

## Implementation review

- implementation-review (opus): approve-with-changes, then approve on the Delta; fixed: the retry now names `amont land`, not the stderr line's `greengate land`; deliberate: the long lines stay unwrapped (rewrapping would reopen the review). 25k + 19k tokens, 59 s + 18 s.
