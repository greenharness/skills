+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# The Forgejo status recipe can read a finished check as pending

## Question

Filed 2026-12-22 from the merge of homelab PR #2426. The person's local
`forgejo-recipes` skill polls `/commits/<sha>/statuses` and dedupes by
context. Read page by page, that list returned 174 rows with 173 distinct
ids: one row came twice and another was missing. The missing row was
`kube-linter`'s final `success`, so the check read `pending` for good, while
the database held `success` for all 46 contexts.

The combined endpoint `/commits/<sha>/status?limit=50&page=N`, read to its
last page, returned all 46 contexts as `success`. Should the recipe use it?

The change itself goes to fredericrous/dotfiles (checkout
`~/.local/share/chezmoi`, not the `chezmoi` checkout of the upstream tool).
It has no follow-ups map, so the ticket is filed here.

## Look at

- dotfiles `dot_claude/skills/forgejo-recipes/SKILL.md.tmpl`, "Poll the
  checks" and the line that prefers the per-context list.
- greengate follow-ups f85: `ship` already reads `/status` page by page.
- Likely cause, not proven: the list is sorted by a timestamp in seconds, so
  rows that tie can move between pages.

## Answer looks like

A merged dotfiles change: the recipe reads every page of `/status`, one row
per context, and says that without `page` it returns only the first 30.
