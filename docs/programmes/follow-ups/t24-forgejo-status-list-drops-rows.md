+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: the `forgejo-recipes` recipe reads every page of `/status`, one row per context, and prints one verdict (dotfiles PR #83).

Yes, use the combined endpoint, read whole. decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/t24-forgejo-status-list-drops-rows.md.

- Cause, from the Forgejo 15.0.11 source: `/statuses` sorts by `created_unix DESC` with no tie breaker, so rows of the same second can move between pages. `/status` groups by context and orders by the highest `index`, which is unique. The loss itself did not reproduce on a SQLite forge (138 tied rows came back distinct).
- The recipe prints `GREEN`, `PENDING`, `RED` or `UNREADABLE`. A context seen twice reads `PENDING`, since a check that reports between two page reads can hide another one.
- The text says that without `page` and `limit` only 30 contexts come back, that a page holds at most 50, and that the roll-up `state` and `total_count` cover one page only: on a commit whose page 3 held a failure, the first page's roll-up read `success`.
- Also fixed there: `$CURL` was a string that zsh does not split, so it is now a function; the merge call has its own 300 s limit, because a client that hangs up aborts the merge.
- Verified against a throwaway Forgejo 15.0.11 with the published blocks. Not run against the real forge: its client certificate expired on 2026-12-22 (homelab t182).
- Plan and reviews: dotfiles `docs/plans/2026-12-22-forgejo-checks-read-every-page.md`.
