+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Refresh the installed `workflow` part and carry over its two hand edits

## Question

The installed `workflow` part is not refreshed: its copies are at v0.38.2 and
carry two hand edits that a refresh would overwrite:

- the "Message the owner the board names" paragraph in `worktree-task`;
- the local `mcpServers` block in `browser-check.md`.

Carry both edits over into the `workflow` part in the repository, so that a
refresh keeps them, then refresh the installed copy from the release.

Decision taken by the agent (ADR-0080): upstream both edits. The paragraph is
general workflow guidance. The `mcpServers` block is kept in the part so that a
refresh does not lose it; a person-specific value that must stay local is
split out of the block, not left out of the part.
decided-by: agent (ADR-0080)

## Look at

- `parts/workflow/skills/worktree-task/SKILL.md`: the paragraph "Message the
  owner the board names", against the installed copy.
- `browser-check.md` in the workflow part, against the installed copy and its
  `mcpServers` block.
- `grh install` for the refresh of the `workflow` part.

## Answer looks like

- Both edits are in the repository's `workflow` part on origin/main, in a
  merged PR.
- The installed `workflow` files are refreshed from the release that holds
  them and match it byte for byte.
- The `skills` checkout is clean after the refresh.
