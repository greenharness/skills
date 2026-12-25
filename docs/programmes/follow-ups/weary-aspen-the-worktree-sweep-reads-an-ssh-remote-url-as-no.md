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
`ssh://` URL falls into the scp branch and is split at its first colon, so
the host is `ssh` and the forge is `none` (owner and name still come out
right). Measured by loading `parse_remote` and calling it:
`ssh://git@github.com/o/r.git` and `ssh://git@github.com:22/o/r.git` both
give `('none', 'o', 'r')`; `git@github.com:o/r.git` and the `https://` form
give `github`. Nothing is lost, but a greenbelay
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
