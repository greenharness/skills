+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Sync installed browser-check to v0.41.0

## Question

Filed 2027-01-01 from the leftovers of decisions follow-ups f512 (decisions
PR #1321). f512 ran `browser-check` on a login-gated page. The installed
`~/.claude/agents/browser-check.md` (dated 2026-12-19) is older than skills
PR #132, so the run never exercised #132's login hand-off text. Release
v0.41.0 already contains #132. Does the installed agent match that release
once it is refreshed?

## Look at

- `parts/workflow/agents/browser-check.md` at v0.41.0 (or at a later
  release), compared with `~/.claude/agents/browser-check.md`.
- `grh install` for the `workflow` part.

## Answer looks like

- The installed `browser-check.md` matches the release byte for byte and
  carries #132's `hand-off: chrome-pilot with this brief (login required)`
  text.
- The `skills` checkout is clean after the refresh.
