# Full reviews: the sweep keeps a worktree when the board cannot answer

- backend, round 1 (52k, 61 s): approve-with-changes. high: other tests reach the real board (accepted). medium: nudge silent on a broken board (rejected: outside the ticket, leftover); 60 s vs 30 s (accepted); healthy-board run (accepted). low: refresh installed copy, narrow the Goal (accepted).
- backend, round 2 (54k, 28 s): approve-with-changes. Carried: list all three test files in Behaviour; define the "healthy" dry run (board answers under 30 s, one worktree past the gate).
- codex: approve-with-changes. high: valid JSON without `worktrees`, or a non-dict owner, still reads as no claims (accepted). medium: assert UNKNOWN, contents and registration on every cause at both checks, non-zero exit included (carried).
- backend, delta (22k, 19 s): approve-with-changes. Carried: a non-dict row or non-string non-null `path` is a cause, not skipped; malformed shapes also tested through classify.
