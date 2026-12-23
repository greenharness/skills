# Reviews: Release the clean round rule

## Full reviews (reference)

Round 1, all `approve-with-changes`, every finding accepted:

- backend (58k, 114 s): 1 [medium] no `grh --version` gate between the
  upgrade and the install; 2 [medium] only one of three skills compared.
- lang:rust (36k, 45 s): 1 [low] the grh changelog entry's content unstated.
  Also asked that the Homebrew tap job be read as success, not skipped.
- tui (20k, 27 s): 1 [medium] a skipped file prints a `--replace` hint the
  plan forbids; 2 [medium] changelog content; 3 [low] `brew update` first.
- unix (25k, 28 s): 1 [medium] `grh install` exits 0 with a skipped file;
  2 [medium] `brew upgrade` can exit 0 without upgrading.

Round 2, delta: backend, lang:rust, tui, unix all `approve`, every round-1
finding resolved, no new one (12k to 15k, 6 to 8 s each).

Codex, `approve-with-changes`: 1 [medium] the "no file outside those three
skills changes" line should be read as skills and agents only, and checked by
an inventory of all of them before and after, with grh's receipt entries
`done`. Carried into implementation: Phase 3 takes that inventory.
