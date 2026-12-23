+++
type = "task"
mode = "afk"
status = "open"
blocked_by = ["t35-merge-when-green-accepts-behind-base-without-overlap"]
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

Held 2026-12-23, not resolved.

- greengate PR #842 merged as `c7463994db1169cf693de95b2b7ebc23d628879e`.
  `git tag --contains` on it prints nothing; the newest tag is v6.24.0.
- The installed version is `greengate 6.24.0` (`greengate --version`).
- The release PR, greengate #852 (v6.25.0), was closed unmerged and
  `chore/release-6.25.0` is gone from origin. greengate's `sage-coyote` ticket
  holds any release carrying f98 until t35 of this map closes; t35 is open.
- Once t35 closes, `sage-coyote` cuts the release. This ticket then only
  checks that the tag contains `c7463994d`, installs it if the host still
  reports 6.24.0, and records the version output.
