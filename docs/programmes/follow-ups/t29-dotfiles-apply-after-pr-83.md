+++
type = "task"
mode = "afk"
status = "open"
blocked_by = ["shiny-eel-decide-how-the-live-dotfiles-checkout-gets-past"]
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

## Resolution

Held, 2026-12-23: the live checkout does not hold PR #83. Nothing was applied,
and the checkout was not changed.

- PR #83 merged as `1457d9629f7cf628b6c1bee9fc7c886fbf7e5f71`.
- The checkout is on `chore/claude-model-sonnet` at `44bda22`, and
  `merge-base --is-ancestor 1457d96 HEAD` exits 1.
- The installed `~/.claude/skills/forgejo-recipes/SKILL.md` (modified
  2026-12-22 22:21 +0100) already reads every page of `/status`. It did not
  come from this checkout's `HEAD`.
- `chezmoi status` shows that file as ` M`: an apply from the live checkout
  now would replace it with the old `/statuses` recipe. Do not run one before
  the ancestry check passes.

## Handoff

held: the live dotfiles checkout is on `chore/claude-model-sonnet`, which does not contain PR #83, and the session that owned it is gone, so waiting does not move it. [shiny-eel](shiny-eel-decide-how-the-live-dotfiles-checkout-gets-past.md) decides how it moves. Relaunch once `git -C ~/.local/share/chezmoi merge-base --is-ancestor 1457d96 HEAD` exits 0. The installed recipe is already the right one: until then, no apply of `forgejo-recipes` from that checkout.
