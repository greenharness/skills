---
status: active
branch: prog/follow-ups/f431-merge-when-green-no-pr-exit-three
repos: [skills]
ticket: decisions:follow-ups/f431-merge-when-green-no-pr-exit-three
plan-id: p-01MB1Q1HE00RF9XK4T7GDZ1TRW
---
# Tighten merge-when-green's lockfile tests

## Review panel
👉 **Decide:** none — approve if test and CI changes alone close the ticket.
📍 skills · 2 phases · 467 words · next: Phase 1. Panel: backend, lang:python, platform (sonnet-5-6), codex.
**Changed by review:** `PNPM_REQUIRED` got an implementer; bounded extraction; macOS wrapper install.
**Verdicts:** 3 approve-with-changes; 5 carried; words 337 → 467 (×1.39).

## Picture

```
SKILL.md patterns  <-- set equality -->  PATTERNS in the test
SKILL.md wrapper   -->  timeout 600 pnpm  (fake manager only)
ci.yaml            -->  pinned pnpm, PNPM_REQUIRED=1  -->  test runs
```

The test reads both lists from the skill, and CI can no longer skip it.

## Goal
The lockfile tests of `merge-when-green` fail when they should. The pattern
list is checked in both directions, the real pnpm test runs on CI, and the two
low review findings from f317 are closed. The skill's behaviour does not change.

## Non-goals
No change to any `SKILL.md`. The ticket's part 1 (the exit table of
`greengate ship`) is ruled out: `fd877f0` removed the `greengate ship` path and
its exit table from the skill, and `test_no_ship_call` keeps it out.

## Code review
- skills: backend, lang:python, platform

## Behaviour
- A pattern in the skill text and not in `PATTERNS`, or the reverse, fails the
  test. The skill's list is the code spans between "basename of each path
  against" and ". A nested manifest", with parentheticals removed first (they
  name `foo-lock.txt`). A missing anchor fails.
- On CI, pnpm is installed at a pinned version. `PNPM_REQUIRED=1` makes a
  missing pnpm fail instead of skip, and the log shows the stale-lockfile test
  as `ok`.
- The stale-lockfile test asserts a non-zero exit and
  `ERR_PNPM_OUTDATED_LOCKFILE` in stdout plus stderr.
- The fake-manager test runs the install through the wrapper the skill names.
  `timeout 600` and `gtimeout` are read from the "Wrap it in" sentence. With
  neither installed the test fails; it does not skip.
- The fixture sets the git identity through one helper.

## Phases
- [x] Phase 1 — the four test changes:
  `tests/test_merge_when_green_rnd_lockfile.py`
- [ ] Phase 2 (code committed; CI log not yet observed) — the skip condition honours `PNPM_REQUIRED=1`:
  `tests/test_merge_when_green_rnd_lockfile.py`. CI installs the pinned pnpm,
  sets job-level `PNPM_REQUIRED: "1"`, installs coreutils on macOS only when
  neither `timeout` nor `gtimeout` exists, and runs the pnpm test once with
  `-v`: `.github/workflows/ci.yaml`

## Decision log
- 2026-12-29 — Held before the pull request: relais run
  `run-663cb7cd8ee04-9a43` ended `blocked` (`check.sh` passed its 120 s limit on
  the base revision, host load about 50). To resume: implementation review,
  push, pull request, CI log of both runners.
- 2026-12-29 — Part 1 ruled out, because the text it names no longer exists.
- 2026-12-29 — `npm install -g pnpm@10.30.2` rather than a third-party action,
  because the runners already have npm and the pin is by exact version.

## Verification
Observed 2026-12-29, locally: each of the four mutations failed its own test
(skill-only, list-only, `gtimeout 1`, both wrappers renamed, fresh fixture); 15 tests OK unmutated;
with pnpm off `PATH`, `PNPM_REQUIRED=1` errored and unset skipped;
`./scripts/check.sh` exit 0, 344 tests. CI: not observed, no pull request yet.

- Phase 1, each mutation alone and restored afterwards:
  - a pattern added only to the skill's list fails the equality test;
  - a pattern added only to `PATTERNS` fails it too;
  - a stale fixture with no dependency edit fails the stale test;
  - a renamed wrapper in the skill text fails the fake-manager test.
  Then `./scripts/check.sh` exits 0.
- Phase 2, locally: with pnpm off `PATH`, `PNPM_REQUIRED=1` makes the stale
  test fail; unset, it skips.
- Phase 2, CI: both runners print pnpm 10.30.2 and the stale test as `ok`.

## Implementation review
implementation-review: approve-with-changes, both `low` fixed in this plan's text (34k, 26 s).
backend: approve-with-changes; deliberate: exact npm pin, version printed, not asserted (26k).
backend: deliberate: fixture `check=True` kept, an existing line; the exit status still shows (18 s).
lang:python: approve (25k, 12 s). platform: approve (24k, 25 s).

## Outcome

## Full reviews (reference)

Round 1: all three approve-with-changes, every finding applied.
backend (6 findings, 29k, 37 s), lang:python (4, 25k, 33 s), platform (2, 23k,
36 s). Round 2: all approve-with-changes, `low` only, carried: print
`pnpm --version` in CI; the wrapper mutation renames both names.
Codex: approve-with-changes, one `medium`, carried: check both complete wrapper
prefixes (`timeout 600`, `gtimeout 600`) from the skill text.

<!-- panel: repos=skills adds= reviewers=backend,lang:python,platform body-sha=505932759d18 -->
