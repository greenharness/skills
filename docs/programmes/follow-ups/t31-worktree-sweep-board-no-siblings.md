+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Pass the board's no-siblings flag in the sweep's claim check

## Question

From greengate f93 (greengate#834). `read_board()` in `parts/workflow/skills/worktree-sweep/sweep.py` runs `greenbelay board --repo <name> --json`, whose sibling plan scan takes most of its 50 to 64 s on a loaded host; the sweep never reads those rows. greenbelay t104 adds a flag that skips the scan (proposed `--no-siblings`). Once a greenbelay release carrying it is installed, pass the flag in `read_board()`.

Waits on greenbelay t104 (another repository, so not in `blocked_by`): until a release with the flag is installed, report `HELD wait: greenbelay t104 not released`.

## Look at

- `read_board()` in `parts/workflow/skills/worktree-sweep/sweep.py`.
- greenbelay `docs/programmes/follow-ups/t104-board-no-siblings-flag.md`, for the flag's final name and release.

## Answer looks like

A merged PR passing the flag, with a test asserting the argv, the installed copy refreshed, and a timed `greenbelay board --repo greengate --json` run with the flag recorded in the Resolution.
