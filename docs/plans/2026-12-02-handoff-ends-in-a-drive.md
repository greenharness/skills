---
status: done
plan-id: p-01M8V94MQHMWD2FTQWTZBTM810
branch: prog/drive-only/t09-worktree-task-handoff-drive
repos: [skills]
adrs: []
ticket: relais:drive-only/t09-worktree-task-handoff-drive
---
# Handoff ends in a drive

## Review panel

👉 **Decide:** none — approve if the drive line and the size-boundary resume line are the only resume lines left in the skills.
📍 skills · 2 phases · next: Phase 1. Panel: backend (sonnet), two rounds.
**Changed by review:** the role line (driver or ticket session); the verification greps; the code-review reason.
**Verdicts:** 1 approve-with-changes, 1 approve; 3 accepted, 1 rejected; words 402 → 485 (×1.21).

## Goal

In a programme, the Handoff no longer names one ticket. A ticket session
started by a driver reports to it (`DONE <PR>` or `HELD <reason>`) and ends
with no clear line. A driver ends with the drive line
``safe to /clear; next: `resume <repo> <slug> drive: <ids>` ``, where the ids
come from `relais programme next`. The size boundary keeps its own one-ticket
resume line, because that session continues its own ticket. The same rule
in `merge-when-green` step 7 and in `tag-release` is rewritten the same way.

## Non-goals

- The programme skill and the driver loop (relais, t06 and t07, already merged).
- Whether a driver clears with sessions running, and whether its clear writes
  a Handoff PR (t11).
- Removing `relais programme next --claim` from relais (t14).
- A CHANGELOG entry or fragment: this repository keeps neither, so the release
  note is the PR description.

## Code review

- skills: none — the change is instruction text in three SKILL.md files with no code path; `tests/*.py` and `scripts/check.sh` run in Phase 2

## Behaviour

- `worktree-task` Handoff, Steps step 4, the programme bullet: no
  `relais programme next --claim`. A programme ticket session that is not
  the driver ends its answer with its report and no clear line. A driver
  runs `relais programme next --from <repo>:<programme>`, reads the tab and the
  ids after it, and ends with the drive line. Exit 22 keeps the `parked:` line
  (`safe to /clear; parked: …`), with `ready elsewhere:` named above it. Any
  other exit: relais's stderr line, no clear line.
- Handoff's size boundary, step 6, in a programme: unchanged resume line
  naming the ticket; the instruction "run no `relais programme next --claim`"
  becomes "run no `relais programme next`".
- `merge-when-green` step 7 and `tag-release` (the same paragraph): the
  programme bullet points to `worktree-task` Handoff. The one-ticket
  `next --claim` command and its exit-1 lock-busy branch go; the exit-22
  parked line stays.
- `worktree-task` Land the plan step 5: a ticket session a driver started skips the claim; the driver claimed the ticket under that session's id.
- The role comes from how the session started: a session started by a driver is a ticket session and reports only; a session the person started in the programme is the driver. The skill text states this before the bullet.
- The programme bullets in `merge-when-green` and `tag-release` repeat the rule of `worktree-task` Handoff step 4, cross-referenced by name, so each copy reads alone.
- No file in the skills repo names `--claim` as a live step afterwards.

## Phases

- [x] Phase 1 — rewrite the programme bullets: `parts/workflow/skills/worktree-task/SKILL.md`, `parts/gate/skills/merge-when-green/SKILL.md`, `parts/gate/skills/tag-release/SKILL.md`; one commit
- [x] Phase 2 — verify: `scripts/check.sh` exits 0; `grep -rn -e '--claim' parts/` prints no live step (before: merge-when-green:106, tag-release:144, worktree-task:830 and :896); `grep -rn 'next:' parts/` shows the drive line and the size-boundary resume line only; record both outputs in the Decision log: `parts/workflow/skills/worktree-task/SKILL.md`

## Implementation review

- opus round 1 (tree fddb05c1): approve-with-changes; 3 fixed (order, cross-reference, log).
- opus delta (tree 3aa27d2d): approve-with-changes; 1 fixed (verb).
- opus delta (tree e0ea5029): approve-with-changes; 2 fixed (Behaviour bullet, condition up front).
- opus delta (tree f99843b6): approve; no new findings. Tokens about 22k + 19k + 21k + 17k.

## Decision log
- 2026-12-02 — tag-release carries the same one-ticket paragraph as merge-when-green; it is rewritten in the same commit, because the Answer says the skills carry no one-ticket rule. It was not named in the ticket's Look at.
- 2026-12-02 — At the driver's request, Land the plan step 5 in `worktree-task` now says a driver-started ticket session skips the claim, because the driver already claimed the ticket under that session's id. It is the same handoff concern.
- 2026-12-02 — Phase 2 observed: `scripts/check.sh` exit 0; `greengate slot run -- python3 -m unittest discover -s tests` 167 tests OK; `grep -rn -e '--claim' parts/` no match (exit 1); `next:` matches are the drive line in worktree-task, merge-when-green and tag-release, and the size-boundary and parked lines only. Driver and ticket-session behaviour is not run against a live relais: the skills change is text the driver reads, verified by reading.

## Full reviews (reference)

- backend (sonnet): round 1 approve-with-changes (4 findings: 3 accepted, 1 rejected by the author); round 2 approve, no new blocker.

<!-- panel: repos=skills adds= reviewers=backend body-sha=07aa0df475f5 -->
