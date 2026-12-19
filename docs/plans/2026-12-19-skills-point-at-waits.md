---
status: active
branch: prog/bounded-waits/t08-skills-point-at-waits
repos: [skills]
ticket: decisions:bounded-waits/t08-skills-point-at-waits
---
# Skills stop teaching poll loops

## Goal

G4 of the bounded-waits programme: a skill that teaches a poll loop, `sleep`
wait or `gh run watch` names the wait verb for its target instead, and the
prose the verb makes unnecessary is deleted.

## Steps

1. `merge-when-green` Manual path step 2: replace the `gh pr checks` /
   `until … sleep 45` loop and its deadline prose with
   `greengate ci wait --pr <n> --wait 540` (exits 0, 10, 11, 75, 3), GitHub and
   Forgejo; keep the no-checks `mergeStateStatus` advice, drop its `until` wording.
   The "Another forge" paragraph points at the same verb.
2. `tag-release` step 4: replace the `gh run list`/`gh run view` hand watch with
   `greengate ci wait --sha <tag sha>` / `--run <id>`.
3. Pin both in tests; no relais plugin skill or `~/.claude/CLAUDE.md` line
   teaches a loop (checked), so they stay as they are.

## Verification

`python3 -m unittest tests.test_merge_when_green_ship` (OK): the `ci wait --pr … --wait 540` line is present, step 2 has no `sleep`, tag-release waits on `--run <run-id>` and has no `gh run view`; the commit gate (26 checks) passes.
