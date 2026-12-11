---
status: active
branch: prog/follow-ups/f217-worktree-sweep-skips-live-ticket-claim
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f217-worktree-sweep-skips-live-ticket-claim
---
# The worktree sweep keeps a worktree whose ticket claim is live

## Goal

`worktree-sweep` HOLDs a worktree whose branch belongs to a ticket with a live
relais work claim, with the claim as the reason. Today a ticket between two
PRs reads as clean, pushed, merged and released, and is removed under the
session that is about to reuse it (host-slot-admission t42, 2026-12-11).

## Non-goals

- Reading relais's claim log directly: its liveness rule is relais's.
- Removing a worktree whose claim is stale or dead; that stays as today.

## Code review

- skills: lang:python — one new gate in `sweep.py` plus a test

## Behaviour

- `local_gates` gains a gate after the live-session check: the sweep asks
  `greenbelay board --repo <name> --json` once per repo (cached on the repo)
  and matches each worktree by real path. An `owner` with `state == "live"`
  gives HOLD `ticket claim live: <name> / <session>`. Any other state, no owner,
  or no board (greenbelay missing, non-zero, bad JSON) leaves the verdict to the
  later gates: absence of claim data never blocks and never sweeps by itself.
- The board is the one reader of relais claims and their liveness, so the sweep
  follows what `greenbelay board` prints as `owner:`.
- `remove()` re-checks the claim right before removal, as it does for sessions.
- `SKILL.md` names the gate.

## Verification

- A new `tests/test_sweep_live_claim.py`: live owner → HOLD with the claim in
  the reason; stale owner, no owner and board failure → not held by this gate.
- The repo's test run (`scripts/check.sh`).
