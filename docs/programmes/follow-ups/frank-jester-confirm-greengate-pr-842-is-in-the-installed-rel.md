+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["greengate"]
+++
# Confirm greengate PR 842 is in the installed release

## Question

greengate PR #842 (the Forgejo merge's 300 s limit, t27) is merged but not in
any release newer than v6.24.0. Until a release containing it is out and
installed, `greengate ship` on Forgejo still hangs up a merge at about 25 s.
The `chore/release-6.25.0` branch already contains the change. Confirm that a
tag newer than v6.24.0 contains PR #842's merge commit and that the installed
greengate reports it. If no such tag exists yet, cut it through `tag-release`
on that branch, then confirm.

## Look at

- greengate: the `chore/release-6.25.0` branch, `git tag --contains <PR #842 merge sha>`.
- The installed greengate's version output on this host.

## Answer looks like

A tag newer than v6.24.0 that contains PR #842's merge commit, and the
installed greengate reporting that version. The Resolution names the tag, the
commit and the version output.

## Resolution

