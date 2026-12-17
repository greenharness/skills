---
status: in-progress
branch: prog/bounded-waits/t10-ship-wait-meets-contract
repos: [skills]
ticket: decisions:bounded-waits/t10-ship-wait-meets-contract
---
# merge-when-green reruns `greengate ship` on 75, not 11

## Goal

Programme goal G3 (one wait contract, ADR-0114). `greengate ship` moves
"still pending at the cap" from exit 11 to 75, narrows 11 to blocked or
unreadable, and defaults `--wait` to 540 s (greengate ADR-0026). The caller
changes in the same release or it reruns on a conflict forever.

## Change

`parts/gate/skills/merge-when-green/SKILL.md`: the `--wait` sentence (default
540, foreground call with a 600000 ms timeout, run again on 75 as the
`rerun:` line says), a new exit-75 row, the 11 row narrowed to blocked or
unreadable (read, do not rerun blindly), 130 and 143 rerun line.
`tests/test_merge_when_green_ship.py`: a 75 row, `--wait 540` and `600000`.
