+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# The worktree sweep reads an ssh remote URL as no forge

## Question

On 2026-12-25 a sweep of all repositories reported both PR-gated greenbelay
worktrees as UNKNOWN, `none unreachable -- refusing to guess`, while GitHub
answered normally: PR 618 was closed and PR 640 open. The greenbelay origin is
`ssh://git@github.com/greenharness/greenbelay.git`. `parse_remote` in
`sweep.py` handles `http(s)://` and the scp form `git@host:owner/repo`; an
`ssh://` URL falls into the scp branch, is split at its first colon, and gives
an empty host, so the forge is `none`. Nothing is lost, but a greenbelay
worktree whose PR is merged and that fails the content gate is never swept.

## Look at

- `parse_remote` in `parts/workflow/skills/worktree-sweep/sweep.py`, and the
  `{repo.forge} unreachable` reason in `classify`.

## Answer looks like

- `ssh://git@github.com/owner/repo.git`, with or without a port, parses as
  `github`, owner, repo; the same form on the Forgejo host as `forgejo`; a
  test covers both and the two existing forms.
- A remote with no recognised forge says so in its reason, instead of
  `none unreachable`. It stays UNKNOWN.
