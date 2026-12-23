+++
type = "research"
mode = "afk"
status = "open"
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
