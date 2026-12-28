+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# merge_turn.py pushes refs/merge-turn/<base> through the repository

## Question

merge_turn.py pushes refs/merge-turn/<base> through the repository pre-push hooks. On homelab 2026-12-28 13:05, leave for #2646 was refused by pre-push-pull-rebase because the branch had new remote commits; the hook also pulled them into the worktree, and the turn stayed held with 7 PRs waiting until a second leave. A push of only refs/merge-turn/* should not depend on the state of the checked-out branch.

Filed from the inbox line of 2026-12-28 by session 57210620.
