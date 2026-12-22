+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["homelab"]
+++
# Check the Forgejo poll recipe against a real homelab PR

## Question

Filed 2026-12-22 from t24's leftovers (skills PR #137, dotfiles PR #83). The
`forgejo-recipes` poll reads every page of the combined `/status` endpoint and
was tested only against a throwaway Forgejo 15.0.11. The real forge's client
certificate expired on 2026-12-22 at 16:22 GMT, so it has not run there. Once
homelab t182 renews the certificate, run the installed poll recipe unchanged
against a real homelab PR and compare its count of contexts with that PR's
checks. Does it print one verdict per check, with no row lost or doubled?

If the certificate is still expired when this runs, do not renew it: report
`HELD wait: certificate expired, homelab t182 not done`.

## Look at

- The installed recipe `~/.claude/skills/forgejo-recipes/SKILL.md`, and its
  source `dot_claude/skills/forgejo-recipes/SKILL.md.tmpl` in the dotfiles
  checkout (`~/.local/share/chezmoi`).
- A recent homelab PR with checks, for example homelab PR #2426.

## Answer looks like

The poll's printed verdict and its context count for one real homelab PR,
set beside that PR's check list from the forge, with both counts equal and
the verdict matching the checks' states. Recorded in the Resolution with the
command output, the PR number and the date.
