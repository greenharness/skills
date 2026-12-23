+++
type = "task"
mode = "afk"
status = "open"
blocked_by = ["t30-worktree-sweep-unreadable-board-keeps"]
repos = ["skills"]
+++
# The sweep's nudge reports worktrees held because the board did not answer

## Question

From t30. Once the sweep keeps a worktree when `greenbelay board` cannot
answer, `--nudge` says nothing about a board that stays broken, so worktrees
pile up unreported. Make the nudge report how many worktrees are held as
`claim check unavailable`.

## Look at

- `save_state()` and `nudge()` in `parts/workflow/skills/worktree-sweep/sweep.py`.

## Answer looks like

A merged PR in which the nudge reports that count, with a test that failed
first, and the installed copy refreshed.
