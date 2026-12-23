+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Find out why the skills worktree sweep --apply did not finish

## Question

Filed by the fold of glib-falcon (skills PR #159), from its leftovers. On
2026-12-23, `python3 ~/.claude/skills/worktree-sweep/sweep.py --repo skills
--apply` did not finish within 10 minutes, and its background run printed
nothing. So it is not known what it removed or kept. Why is it slow?

## Look at

- `sweep.py --repo skills` without `--apply` and timed: which step is slow
  (the board read, the claim check, the git calls, or a worktree removal).
- Its output and the worktree list of `skills` before and after the dry run.

## Answer looks like

- The step that takes the time, with its timing, and the cause.
- Whether `--apply` removed anything, from `git worktree list` in `skills`
  before and after. Do not run `--apply` to find out.
- A fix as its own follow-up ticket if one is needed; this ticket only
  finds the cause.
