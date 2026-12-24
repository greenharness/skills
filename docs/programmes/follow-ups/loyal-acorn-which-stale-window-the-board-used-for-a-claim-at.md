+++
type = "research"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Which stale window the board used for a claim at removal

## Question

From t32 (closed, PR #149). Its Resolution found two removals after a board timeout (`decisions-wt-f359`, `relais-wt-t62`) whose claimer refreshed the claim after the removal and released it later. It could not say whether the claim was "live" by the board's clock, because `~/.local/state/relais/claims/log.jsonl` does not record the stale window the board applies. What window does greenbelay's board use to call a claim live, and does the claim log let a later reader apply it to each removal?

## Look at

- greenbelay's claim-liveness rule (the board's stale threshold and its refresh cadence), and the claim-refresh code that writes the log.
- `~/.local/state/relais/claims/log.jsonl` around the two removals (18:56:56 and 23:56:12 on 2026-12-22) and whether each record carries a refresh timestamp or only grant and release.

## Answer looks like

The stale window in minutes, with the source it is read from, and for each of the two removals whether its claim was live at the removal instant. If the log cannot settle it, the missing field and the change that would record it, as a follow-up ticket.

## Resolution

The ticket session's inspect run (`run-6634a38e24eeb-3f9d`) ended
`interrupted` (worker over its 1203 s attempt limit, no report) and was
abandoned. The tick run that closed this ticket checked the window constants,
the board's worktree-only read, the log timings and the owner records against
their sources. `decided-by: agent (ADR-0080)`.

gist: the board's window is 8 h; neither removed worktree had the record the board reads, though both ticket claims were live.

Window: 8 h (480 min). greenbelay `STALE_AFTER_SECONDS`
(`crates/greenbelay-guard/src/owner.rs:19`, unchanged since fffa5083,
2026-11-25), applied by `state_of` to the record's `refreshed_at`; a record
whose process is gone is `gone` whatever its age. The owner's own writes
refresh it, at most once per 60 s. relais holds a `work` claim the same 8 h
(`WORK_HOLD_SECS`,
`crates/greenlift-programme/src/programme/claim/rules.rs`, since e69b5105f).

The board's `owner` comes from the worktree record only (`seen_owner` in
`crates/greenbelay-process/src/board.rs` calls `owner::read_worktree`).

| Removal (2026-12-22) | relais claim, from `claims/log.jsonl` | greenbelay ticket record | Board `owner` (worktree record) |
|---|---|---|---|
| `decisions-wt-f359`, 18:56:56 | held: refreshed 16 min before, released 20:53 | live by the 8 h rule: claimed 15:56:41, so at most 3 h old | none: first journalled claim of that worktree is 20:49:30 |
| `relais-wt-t62`, 23:56:12 | held: refreshed 37 min before, released 02:24 | live by the 8 h rule: claimed 23:18:57, so at most 37 min old | none: no claim of that worktree journalled |

So the board would not have shown either as claimed, even without its timeout.
That matches t33, whose fix asks `relais programme holders` as well.

How the ticket-record column is derived: the record keeps only its latest
`refreshed_at`, so `claimed_at` bounds the age. Process liveness at the instant
is inferred: each record names the same pid and start time before and after
the removal (greenbelay records under `~/.claude/greenbelay/owners/`).

The relais log records every refresh and release, so it settles relais's rule.
It does not record the window, which is a constant in the code. No follow-up
ticket is needed.
