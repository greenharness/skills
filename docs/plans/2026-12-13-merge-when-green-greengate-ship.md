---
status: done
branch: prog/follow-ups/t06-merge-when-green-points-at-greengate-ship
repos: [skills]
adrs: []
ticket: skills:follow-ups/t06-merge-when-green-points-at-greengate-ship
plan-id: p-01M9QYAXS27YAXY9ZV7EQEKSZW
---
# merge-when-green calls greengate ship

## Review panel

👉 **Decide:** none — approve if one `greengate ship` call with an exit table beats the hand-written poll.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet).
**Changed by review:** exit 11 capped at 3 reruns; exit 2 checks greengate's version; exit 0 reads `live:`; thresholds point at the greengate plan.
**Verdicts:** 2 approve-with-changes (round 2); 6 carried into implementation; words 377 → 580 (×1.54); remove 0, merge 0.

📄 Full reviews: [merge-when-green-greengate-ship.reviews.md](2026-12-13-merge-when-green-greengate-ship.reviews.md)

## Picture

```
merge-when-green
  GitHub, maintenance, CI  -> greengate ship <n> -> exit table
  Forgejo / rnd / docs-only / exit 1 -> manual path
```

The picture shows which PRs take the one-call path and which keep the manual steps.

## Goal

`merge-when-green` hands its poll, merge and live-checkout steps to one call, `greengate ship <pr>`, for GitHub PRs in maintenance mode, and says what to do on each exit code. Agents stop hand-polling `gh pr checks` and hand-merging.

## Non-goals

- Forgejo stays on the curl recipe until `greengate.ship.forgejo-merge` has had one real merge.
- The R&D branch, the docs-only exemption (1b), the plan check (2b), PR text and the handoff stay in prose.
- No change to greengate.

## Code review

- skills: none — no profile proposed: the change is one skill text and a text-pinning test, with no executable or schema change

## Behaviour

- Step 2 (maintenance, GitHub, a repository with CI): `greengate ship <n>`, alone in its command, timeout set above `--wait` (default 3600 s; the Bash tool caps at 600 s, so use `run_in_background` or `--wait 540` and repeat on exit 11).
- Exit table in the skill: 0 merged, read `live:` (if the checkout did not fast-forward, run the manual fast-forward), then go to the handoff; 10 red, read the failing job, fix under worktree-task F2 budget, never merge by hand; 11 pending, blocked or unreadable, run `ship` again at most 3 times, then read the PR with `gh pr view`, report why, and never merge by hand; 12 not mergeable, read `why:` (conflict: worktree-task F1; head moved: ship again; foreign merge: report); 13 outcome unknown, read the PR with `gh pr view` before anything else, never run `ship` blindly twice; 1 environment, report `why:`, check with `gh pr view` that the PR is not already merged, and fall back to the manual steps; 2 usage (run `greengate ship --help`: a missing subcommand means greengate is too old, so use the manual path and report it; otherwise fix the arguments); 130 and 143 interrupted, nothing merged.
- Manual steps (poll, read, merge, fast-forward) stay, headed "Manual path", for Forgejo, `rnd`, the docs-only exemption and exit 1.
- Measurement: the 14-day clock starts at the merge of this PR, recorded in the ticket Resolution, which holds the thresholds of the greengate ship plan's Measurement section (polls fall under 30%, exit 13 over 2%, exit 11 over 10%, any merge on an unjudged sha: roll the skill text back).

## Phases

- [x] Phase 1 — write the test first and show it failing against the current SKILL.md, then edit the skill: `parts/gate/skills/merge-when-green/SKILL.md`, `tests/test_merge_when_green_ship.py`

## Verification

- `python3 -m unittest tests/test_merge_when_green_ship.py` passes. It pins skill text only, not greengate behaviour: `greengate ship <n>` alone in its command, a row per exit code (0, 1, 2, 10-13, 130, 143) carrying its action (0 the handoff, 10 and 11 "never merge by hand", 13 `gh pr view`), Forgejo, `rnd` and docs-only staying on the manual path, and the `--auto` ban sentence.
- The skill's exit table equals the Exit codes table in `/Users/fredericrous/Developer/Perso/greengate/docs/ship.md`; compared by eye, nine codes in eight rows, meanings match (observed 2026-12-13, greengate 6.17.0).
- Test run: 8 of 9 tests fail on origin/main's SKILL.md (3 failures, 5 errors; `test_manual_steps_kept` passes there by design, as a guard that the manual steps stay) and all 9 pass on the edited one; `scripts/check.sh` passes (231 tests).

## Decision log

- 2026-12-13: `greengate.ship.forgejo-merge` has not had a real merge on this machine, so Forgejo stays manual (the ticket's own answer shape).

## Implementation review

- implementation-review round 1: approve-with-changes; 1 blocking and 3 low fixed (test count wording, nine codes, exit 11/13 clauses, foreground wording).
- Delta: approve-with-changes; all four resolved; one low kept as `deliberate: test_alone_and_foreground keeps its name`, since a rename changes the reviewed tree.

<!-- panel: repos=skills adds= reviewers=backend,lang:python body-sha=6efc6857c878 -->
