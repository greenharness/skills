---
status: active
plan-id: p-01M8JJ3SK8BVSVP4FY24VHXQVQ
branch: prog/follow-ups/f138-merge-when-green-merge-state
repos: [skills]
adrs: []
---
# merge-when-green reads mergeStateStatus when a PR shows no checks

## Review panel

👉 **Decide:** none — approve if a one-paragraph skill text change is enough, with no hook or script.
📍 skills · 2 phases · 1 PR · next: Phase 1. Panel: backend (opus).
**Changed by review:** names DIRTY/CONFLICTING and the UNKNOWN re-read; names the `no checks reported` exit 1; Phases name their files.
**Verdicts:** round 1 approve-with-changes; round 2 approve; 1 low carried into implementation (Verification row should also name the UNKNOWN re-read and the no-checks cue); words 298 → 336 (x1.13).
Carried into implementation: DRAFT and BEHIND zero-check cases are not named (author's call, not an edit).

## Context

f138 (decisions, follow-ups map). On 2026-11-28 greengate#539 conflicted after a
sibling merged. GitHub ran no workflow, the PR showed zero checks, and the
merge-when-green poll read that as a stuck runner. `mergeStateStatus: DIRTY`
named the cause.

## Change

One paragraph in `parts/gate/skills/merge-when-green/SKILL.md`, step 2 (poll
checks), before step 2b: when `gh pr checks` lists zero checks, read
`gh pr view --json mergeStateStatus,mergeable` before waiting. `DIRTY` means
no workflow ran: name the conflict and resolve it in the worktree (F1).
`DIRTY` or `mergeable: CONFLICTING` is the conflict signal; `UNKNOWN` is GitHub still computing, so read again after about 10 s. Only `CLEAN`, `BLOCKED` or `UNSTABLE` with still no checks is left to the runner. The zero-checks case shows as `no checks reported` with exit 1.

## Non-goals

- No change to the poll loop, the deadline, or the merge step.
- No script or hook; the skill is text only.
- No pin elsewhere: grep of the fleet found no test or relais rule pinning
  this skill's text.

## Code review
- skills: none — markdown only (the one changed file is a SKILL.md)

## Phases

1. [x] Add the paragraph to `parts/gate/skills/merge-when-green/SKILL.md`; `scripts/check.sh` exits 0.
2. [ ] Land, merge on green, install the skills part (`grh install gate`) so `~/.claude/skills/merge-when-green/SKILL.md` carries it.

## Verification

| Check | Input | Expected | Actual |
| --- | --- | --- | --- |
| Repo check | `sh scripts/check.sh` in the worktree | exit 0 | exit 0 (25 checks passed, pre-commit) |
| Text reads in context | Read step 2 of the edited SKILL.md | new paragraph sits in step 2, before 2b, names `DIRTY` and `mergeable` | paragraph at SKILL.md:54, before 2b at :56 |
| Installed copy | `grep -c mergeStateStatus ~/.claude/skills/merge-when-green/SKILL.md` after install | at least 1 | pending (Phase 2, after install) |

## Implementation review

- implementation-review (opus, round 1): approve-with-changes (about 27k tokens, 19 s).
- Fixed: Phase 1 ticked; Verification gained an Actual column with observed results.
- Deliberate: Verification row 2 expected cell keeps its original wording; the carried low finding stands.
- Deliberate: DRAFT/BEHIND zero-check states left to the author (carried into implementation).

## Decision log

- 2026-11-29: no ADR; no `.adr.yaml` in this repo, so no decided code rules apply.
- 2026-11-29: a skill-trigger/eval test does not exist for this repo; the
  check script and the install grep are the verification.
<!-- panel: repos=skills reviewers=backend body-sha=b3fdf85adf14 -->
