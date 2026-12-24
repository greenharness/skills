+++
type = "task"
mode = "afk"
status = "closed"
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

gist: greengate PR #842 is released since v6.25.0, and the installed greengate 6.25.1 contains it.

Checked on 2026-12-24:

- PR #842 merged as `c7463994db1169cf693de95b2b7ebc23d628879e`.
  `git tag --contains` on it lists v6.25.0, v6.25.1 and v6.25.2.
- v6.25.0 is a tag with no GitHub release; v6.25.1 is the first published
  release that carries the change, v6.25.2 the latest.
- `greengate --version` on this host prints `greengate 6.25.1`
  (`/usr/local/Cellar/greengate/6.25.1`).
- The hold of 2026-12-23 waited for greengate's `sage-coyote`, which kept the
  release back until t35 closed. The release went out first (greengate #864),
  with f98 in it and t35 still open, so that wait no longer applies here.
