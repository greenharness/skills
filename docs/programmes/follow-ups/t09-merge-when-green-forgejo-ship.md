+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Should merge-when-green send Forgejo PRs through greengate ship

## Question

Filed from t06's Resolution. `merge-when-green` keeps Forgejo PRs on the curl
recipe until `greengate.ship.forgejo-merge` has had one real merge. Once it
has, should the skill's step 1c send Forgejo PRs to `greengate ship <n>` too,
with the same exit-code table as GitHub PRs?

## Look at

- `parts/gate/skills/merge-when-green/SKILL.md`: step 1c and the "stays
  manual" list.
- greengate `docs/ship.md`: whether `greengate.ship.forgejo-merge` is on and
  whether it has merged a Forgejo PR for real.

## Answer looks like

Either the skill sends Forgejo maintenance PRs to `greengate ship`, with a
test pinning the text, or the reason Forgejo stays on the curl recipe. Holds
until the flag has merged once: do not pick this up before then.

## Handoff

held: `greengate.ship.forgejo-merge` is unset and no real Forgejo merge through `greengate ship` is on record (greengate plan 2026-12-12 still lists it under "Still to observe"). Relaunch once one has merged with the flag on.

## Resolution

gist: no; `merge-when-green` no longer calls `greengate ship` for any PR, so Forgejo stays on the curl recipe.

decided-by: agent (ADR-0080); reopen: set status = "open" here if the skill goes back to `greengate ship`.

2026-12-27: closed as moot. t08 (skills PR #183) rolled `merge-when-green` back off `greengate ship` after the 14-day measure crossed two thresholds; step 1c, which this ticket asked about, is gone. Forgejo PRs keep the curl recipe with every other PR.
