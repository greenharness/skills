---
status: done
branch: prog/follow-ups/t30-worktree-sweep-unreadable-board-keeps
repos: [skills]
adrs: []
ticket: skills:follow-ups/t30-worktree-sweep-unreadable-board-keeps
plan-id: p-01MAGJVCK3VQ1X4RVQMQPKWSB4
---
# The sweep keeps a worktree when the board cannot answer

## Review panel

👉 **Decide:** none — approve if an unanswered board may hold every worktree until t31.
📍 skills · 1 PR · next: tests first. Panel: backend (sonnet-5-5), codex.
**Changed by review:** other sweep tests stub the board; malformed board shapes count as unavailable; healthy-board dry run.
**Verdicts:** 4 approve-with-changes; 4 low carried; words 457 → 627 (×1.37, all fixes); remove 0, merge 0.
📄 Full reviews: [reviews](2026-12-23-sweep-keeps-on-unreadable-board.reviews.md)

## Picture

```
 today
 remove? --> board --no answer--> "no claims" --> other gates --> REMOVED

 after this plan
 remove? --> board --no answer--> UNKNOWN (claim check unavailable) --> KEPT
```

The sweep used to read a silent board as "nobody holds it"; it now keeps the worktree.

## Goal

`worktree-sweep` never deletes a worktree directory without its ticket claim check
(pruning the registration of a vanished path is unchanged). When
`greenbelay board` gives no answer, the verdict is UNKNOWN
(`claim check unavailable: <repo>: <cause>`) and the worktree stays, both at
classify and right before the removal. On 2026-12-22 the 30 s timeout hit many
repositories and the sweep went on without the check (greengate f93). This
reverses "absence of claim data never blocks" of
`2026-12-11-sweep-keeps-live-ticket-claim.md`, following greengate f62: a probe
that cannot answer keeps the worktree.

## Non-goals

- Making the board faster, or passing a flag that skips its sibling scan (t31).
- Changing the 30 s limit. A board call measured 60 s on this host on
  2026-12-23, so under that load the sweep removes nothing until t31.
- Changing what a stale claim or a worktree with no owner gets: unchanged.

## Code review

- skills: lang:python (one gate in sweep.py changes what it does on failure, plus tests)

## Behaviour

All in `parts/workflow/skills/worktree-sweep/sweep.py`, its `SKILL.md` and
`tests/test_sweep_live_claim.py`.
`tests/test_sweep_interrupted_remove.py` and `tests/test_sweep_procs.py` stub
the board, so no test depends on an installed greenbelay. In
`test_sweep_live_claim.py`, the other-repo-path, unreadable-gate and
reported-once tests change to the new returns.

- `read_board()` returns a cause, not an empty map, for every way of not
  answering: greenbelay not on PATH; the command failing or timing out;
  unparsable output; and output with no row for this primary. The last one is
  new: the board exits 0 and prints `[]` for a repository it cannot resolve or
  read, which today reads as "no claims". All 19 repositories with worktrees on
  this host are under the plan root, so none of them is held by it today.
- A successful JSON parse is insufficient: require a top-level list and an
  explicit list-valued `worktrees` field on the matching repository row.
  Non-null owners must be dictionaries before they leave `read_board`.
  Missing or malformed structures return `(None, cause)`, yielding UNKNOWN.
  Add regressions for a matching row missing `worktrees`, a non-list
  `worktrees` value, and a non-null non-dictionary owner. Preserve valid empty
  worktree lists, null owners, stale claims, and legitimate pathless branch rows.
- `live_claim()` returns the gate's `(verdict, reason)`, or `None` when the
  board answered and no claim is live: `(HOLD, "ticket claim live: …")` or
  `(UNKNOWN, "claim check unavailable: <repo>: <cause>")`. `local_gates` and
  `remove` set that verdict.
- The classify cache keeps the failure as well as the owners: one board call and
  one log line per repo per pass, as today. The re-check before removal stays
  uncached and logs its own failure.
- `SKILL.md` states that an unavailable check keeps the worktree, and that a
  repository the board cannot resolve by name is held.

## Verification

- Tests first, seen failing on the unchanged code: one per cause (timeout,
  missing binary, unparsable output, no row for the repo) through the real
  `read_board`, each expecting UNKNOWN from classify; one where classify reads
  the board and the re-check before removal cannot, expecting the worktree kept.
- `scripts/check.sh`, also run with greenbelay off PATH: passes.
- A dry run of the changed `sweep.py --repo skills` with a healthy board: no
  worktree reads `claim check unavailable`.
- A piloted dry run of the changed `sweep.py --repo skills` with greenbelay off
  PATH: every worktree that reaches the claim gate reads UNKNOWN with the cause.

- After merge, refresh `~/.claude/skills/worktree-sweep`; its `sweep.py` matches
  the merged one (`diff` is empty).

## Implementation review

- implementation-review (opus): approve-with-changes. high: an owner the board
  reports as `unknown` (an unreadable owner record) still passed the gate;
  fixed: `unknown`, missing or unrecognised owner states are UNKNOWN at both
  checks, with tests that failed first. low: multi-line stderr; fixed.
- Delta: implementation-review approve-with-changes, both lang:python and it
  found a list or dict `state` raising TypeError; fixed with an `isinstance`
  guard and two `UNTOLD` rows. The Outcome no longer records the refresh as done.
- lang:python (sonnet): approve-with-changes. low: flatten stderr, keep the
  OSError message, annotate `parse_board`'s input; all fixed.
- Healthy-board dry run: the live board took 46 s against the 30 s limit on
  2026-12-23, so it was run on the board's real JSON replayed through a stub:
  no `claim check unavailable`.

## Outcome

Shipped as planned, plus the owner-state case the review found. After the merge,
the ticket session copies the merged `sweep.py` and `SKILL.md` into
`~/.claude/skills/worktree-sweep` (it held v0.38.4's, no hand edits) and checks
that `diff` is empty.

<!-- panel: repos=skills reviewers=backend,codex body-sha=68c5abe56145 -->
