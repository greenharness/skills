+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
+++
# Apply dotfiles once the live checkout holds PR #83

## Question

Filed 2026-12-22 from t24's leftovers (skills PR #137). The first dotfiles
apply from the live checkout (`~/.local/share/chezmoi`) must wait until that
checkout contains the merge commit of dotfiles PR #83, or the apply puts the
old `forgejo-recipes` recipe back. The checkout is on `chore/claude-model-sonnet`
with someone's work, so do not switch its branch, stash it or reset it.

Once `git -C ~/.local/share/chezmoi merge-base --is-ancestor <PR #83 merge
commit> HEAD` succeeds, run `chezmoi apply` for the `forgejo-recipes` skill
and check that `~/.claude/skills/forgejo-recipes/SKILL.md` reads every page of
`/status`. If the checkout does not yet contain PR #83, report `HELD wait: live
checkout is on <branch>, PR #83 not in HEAD`.

## Look at

- `gh pr view 83 --repo fredericrous/dotfiles --json mergeCommit` for the
  merge commit.
- `dot_claude/skills/forgejo-recipes/SKILL.md.tmpl` in the dotfiles checkout.

## Answer looks like

The ancestry check passing, the `chezmoi apply` output, and the installed
recipe's text containing the `/status` paging. Recorded in the Resolution with
the commit used. If the checkout never reaches PR #83 in a session, the
Resolution says so and holds.
