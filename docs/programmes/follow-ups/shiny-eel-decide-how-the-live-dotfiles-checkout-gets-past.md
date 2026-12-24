+++
type = "grilling"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Decide how the live dotfiles checkout gets past chore/claude-model-sonnet

## Question

[t29](t29-dotfiles-apply-after-pr-83.md) can run only when the live dotfiles
checkout (`~/.local/share/chezmoi`) contains dotfiles PR #83 (`1457d96`), and
t29 may not switch, stash or reset that checkout. Nothing is moving it. How
does it get there without losing the commit it holds?

Read on 2026-12-24:

- The checkout is on `chore/claude-model-sonnet`, tree clean, one commit
  ahead of its local `main`: `44bda22` (2026-12-16), which sets
  `"model": "sonnet"` and `"promptCacheTtl": "1h"` in
  `dot_claude/settings.json.tmpl`.
- That commit is only on this host: no branch of that name on origin, no pull
  request. `origin/main` and the installed `~/.claude/settings.json` both say
  `"model": "opus"`.
- `greenbelay board` names session `a02b1617` as the checkout's owner, claimed
  7 days ago, gone.
- `git merge-tree` of the commit with `origin/main` (`faafadc`) is clean.
- The branch tracks the local `main` (`branch.<name>.remote` is `.`), so a bare
  `git fetch` there does not read origin: name `origin`.

Options:

- (a) Recommended: keep the commit by pushing the branch to origin, then put
  the checkout on `main` and fast-forward it. The model choice stays
  unapplied, as it is today, and can still be landed from the branch.
- (b) Land the commit through a dotfiles pull request, then fast-forward. The
  next apply changes the default model of every session.
- (c) Merge `origin/main` into the branch in place. It unblocks t29, and the
  checkout stays off `main`, so the next dotfiles change meets the same wait.

## Look at

- `git -C ~/.local/share/chezmoi show 44bda22` and `status -sb`, read again
  first: the state above may have moved.
- `chezmoi status`: other files differ too, so t29 applies the
  `forgejo-recipes` skill only.

## Answer looks like

The option taken and why, and the checkout's `HEAD` containing `1457d96` with
`44bda22` still reachable from a branch on origin or from `main`. The
fold then removes the `held:` line from t29's Handoff, which otherwise keeps
t29 out of the frontier after this ticket closes.
