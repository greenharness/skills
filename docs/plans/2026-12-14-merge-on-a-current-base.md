---
status: active
branch: prog/follow-ups/f95-merge-on-a-current-base
repos: [skills]
ticket: decisions:follow-ups/f95-merge-on-a-current-base
plan-id: p-01M9S3FSNZTABC8ZYEB8C26WTB
---
# merge-when-green merges only a head that contains its base

## Review panel

👉 **Decide:** none — approve if a git-ancestry pre-merge step in the skill is enough, with server protection filed for later.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet). codex: not installed.
**Changed by review:** three-way rc (128 stops); 3-round rebase cap; ship-path window named; temp-repo test runs the extracted command.
**Verdicts:** approve-with-changes, approve after round 2; 2 carried; words 478 → 635 (×1.33, high findings); remove 0, merge 0.

## Picture

```
1 identify > 1a mode > 1b docs-only > 1c path
                                       |
     NEW 1d  fetch; is-ancestor origin/<base> <head>
        rc 0 --> One call (ship) | Manual 2..6 | R&D
        rc 1 --> rebase in the worktree, amont land, new checks,
                 back to step 1 (at most 3 rounds, then the person)
        other rc or fetch failure --> stop, never merge
                                       |
  Manual step 3 / R&D "Merge": read 1d again
  as its own step, right before the merge
```

The picture shows the one new gate every path passes, and the second read the
manual and R&D paths make right before they merge.

## Goal

A green PR whose head was built on an older main can be merged today:
merge-when-green never asks whether the head contains the base's tip, and
`greengate ship` treats any merge state but `DIRTY` or `UNKNOWN` as mergeable.
The forge's field cannot answer it either: measured on 2026-12-14, a PR whose
head was behind main (`merge-base --is-ancestor origin/main <head>` exit 1) read
`mergeStateStatus: CLEAN` on a repository with no branch protection, and
Forgejo has no such field. So the check is git's, and the same on every forge:
a new step 1d takes `<base>` and `<head-sha>` from `gh pr view --json baseRefName,headRefOid`, fetches the base, then reads `git merge-base --is-ancestor origin/<base> <head-sha>`: rc 0 current, rc 1 rebase, any other rc (128: missing ref) stop and report, never merge. Behind: rebase in the worktree, push again through `amont land`, wait
for the new head's checks, re-check the review on the new head, start again
(at most 3 rounds, then hand it to the person); never `gh pr update-branch` (a merge
commit no local gate saw). The manual path's step 3 and the R&D merge bullet
read 1d again just before their merge. On the ship path 1d runs immediately
before `greengate ship` and is a pre-check only: ship polls and merges by
itself, so a base that moves during its poll is not caught (the skill says so).

## Stock option

GitHub's own answer is branch protection with strict required status checks
(`required_status_checks.strict`). Not taken here: decisions is private on a
free plan (protection 403s), Forgejo needs its own setting, the contexts list
differs per project mode (an `rnd` repository posts only
`greensummit/push-gate`), and whether admins are bound is the person's call.
The skill step covers every repository at once; the server settings are filed
as a follow-up for the person.

## Non-goals

- No change to `greengate ship` (another repository): a sibling merge during
  ship's own poll is a window this step does not close; filed as a follow-up
  for ship to refuse a behind head itself.
- No change to step 2's zero-check `mergeStateStatus` paragraph (f264's).
- No lockfile check on the merge result (f317's).
- No server branch protection or ruleset.

## Code review

- skills: backend, lang:python

## Phases

- [x] Phase 1 — add step 1d to `parts/gate/skills/merge-when-green/SKILL.md`, the 1d re-read in step 3 and in the R&D `Merge` bullet, and `tests/test_merge_when_green_base_current.py` pinning them, including a temp-repo test that runs the 1d command extracted from SKILL.md and asserts rc 0, 1 and 128

## Verification

1. Input: `python3 -m unittest -v tests.test_merge_when_green_base_current tests.test_merge_when_green_ship`. Expected: all pass, the existing ship tests unchanged. The new tests assert that SKILL.md holds the 1d command, the rc 1 rebase branch, the `gh pr update-branch` ban, the stop on any other rc, the 3-round cap, and the 1d mentions in step 3 and the R&D bullet.
2. Input: `scripts/check.sh`. Expected: exit 0 (no machine-specific content).
3. Input: 1d's command on a real PR deliberately opened behind main (the ticket's decisions PR, branched from `origin/main~1`). Expected: `base-current rc=1`; after a rebase onto `origin/main` and a land, `base-current rc=0`.

## Results

1. unittest: 12 tests OK (new file plus ship tests), including fetch-failed.
2. scripts/check.sh: exit 0, 256 tests.
3. Not run on a PR opened behind main; the command was run on a head one commit behind origin/main in the temp-repo test (rc=1, rc=0, rc=128, fetch-failed). Real-PR run is a follow-up.

## Full reviews (reference)

- backend (sonnet), round 1 approve-with-changes, 18k, 24 s: ship path pre-check only (high, accepted); other rc stops (accepted); 3-round cap (accepted); F1 label (accepted); verification assertions (accepted); code-review omissions (rejected: none left out). Round 2 approve-with-changes, 23k, 10 s: the snippet prints `base-current rc=$?` and the test asserts it (low, carried into implementation).
- lang:python (sonnet), round 1 approve-with-changes, 17k, 16 s: base/head from `gh pr view`, three-way rc (high, accepted); temp-repo test of the extracted command (high, accepted); 1c slice widening, duplicate cap, step naming (rejected). Round 2 approve, 19k, 5 s: fetch must update `refs/remotes/origin/<base>` (low, carried); pin the review re-check wording (note, carried).

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=1ccc6f2569b5 -->
