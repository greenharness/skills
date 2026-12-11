---
status: active
branch: prog/follow-ups/f217-worktree-sweep-skips-live-ticket-claim
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f217-worktree-sweep-skips-live-ticket-claim
plan-id: p-01M9K9WBQZQ6EHXJHHGPC341H6
---
# The worktree sweep keeps a worktree whose ticket claim is live

## Review panel

👉 **Decide:** none — approve if a live claim is the only new reason the sweep keeps a worktree.
📍 skills · 1 PR · next: the gate in `sweep.py`. Panel: backend (sonnet), two rounds.
**Changed by review:** uncached re-check in `remove()`; visible "claim check unavailable"; real-worktree check; files named.
**Verdicts:** 1 approve-with-changes (twice); 4 accepted, 2 rejected; 2 carried (re-check fail-open, race test; both done); words 259 → 378 (×1.46, all fixes).

## Goal

`worktree-sweep` HOLDs a worktree whose branch belongs to a ticket with a live
relais work claim, with the claim as the reason. Today a ticket between two
PRs reads as clean, pushed, merged and released, and is removed under the
session that is about to reuse it (host-slot-admission t42, 2026-12-11).

## Non-goals

- Reading relais's claim log directly: its liveness rule is relais's.
- Removing a worktree whose claim is stale or dead; that stays as today.

## Code review

- skills: lang:python (one new gate in sweep.py plus a test)

## Behaviour

- In `parts/workflow/skills/worktree-sweep/sweep.py`, `local_gates` gains a gate after the live-session check: the sweep asks
  `greenbelay board --repo <name> --json` once per repo (cached on the repo)
  and matches each worktree by real path. An `owner` with `state == "live"`
  gives HOLD `ticket claim live: <name> / <session>`. Any other state, no owner,
  or no board (greenbelay missing, non-zero, bad JSON) leaves the verdict to the
  later gates: absence of claim data never blocks and never sweeps by itself. Each `board` call has a 30 s timeout (measured: a call takes about 5 s). When the board is unreadable the sweep prints one `claim check unavailable: <cause>` line per repo, so a skipped gate is visible.
- The board is the one reader of relais claims and their liveness, so the sweep
  follows what `greenbelay board` prints as `owner:`.
- `remove()` re-checks the claim right before removal, as it does for sessions. It calls `greenbelay board` afresh and bypasses the per-repo cache, because the race is between classify and remove. A live owner aborts the removal with HOLD.
- `SKILL.md` names the gate.

## Verification

- A new `tests/test_sweep_live_claim.py`: live owner → HOLD with the claim in
  the reason; stale owner, no owner and board failure → not held by this gate.
- Manual end-to-end: with a live claim on a real worktree whose branch is merged and released, run the sweep. Expected: HOLD `ticket claim live: <name> / <session>`. Then release the claim and rerun. Expected: the worktree is classified as before.
- Unplugged board (greenbelay off PATH): the sweep prints `claim check unavailable` and the verdict is unchanged.
- The repo's test run (`scripts/check.sh`).

<!-- panel: repos=skills -->
