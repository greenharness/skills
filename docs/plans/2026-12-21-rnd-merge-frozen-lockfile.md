---
status: done
branch: prog/follow-ups/f317-skills-merge-when-green-rnd-base-race
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f317-skills-merge-when-green-rnd-base-race
plan-id: p-01MABJP32QSFRYE75WM7VCDYEX
---
# R&D merge checks the lockfile on the merge result

## Review panel
👉 **Decide:** none — approve if the R&D merge should refuse a lockfile that a frozen install rejects, on the recorded head.
📍 skills · 1 phase · 1 PR · next: Phase 1 · Panel: backend (sonnet), lang:python (sonnet), codex (gpt-6-astra).
**Changed by review:** head-SHA binding with `--match-head-commit`; workspace-root markers; install before the 1d reread, not after.
**Verdicts:** 2 approve-with-changes, 1 approve; 9 carried; words 531 → 1006 (×1.90); remove 0, merge 0.
**Carried into implementation:** the clean-tree check reads only tracked changes; the verification names the stale-SKILL.md input; the test pins the `install not verified` wording; the fake-gh test asserts argv; each workspace marker gets its own fixture; `*-lock.*` also matches `foo-lock.txt` (harmless).

## Goal

An `rnd` PR merged by merge-when-green must not put a lockfile on main that
a frozen install refuses. f206's sequence (two green PRs that each touch
`package.json`) merged cleanly with git and broke main's install. Step 1d
already refuses a head that is behind its base, so the second PR is
rebased and checked again. What is missing is the check on the merge result
itself: the R&D branch merges on the push-gate status alone, and `rnd` CI
runs no install, so nothing reads the lockfile of the tree that lands.

## Non-goals

- Changing step 1d, the One call, the Manual path or the maintenance path.
- Running a build or test in CI for `rnd` PRs: that is the R&D design.
- Choosing a package manager for any repository: the check runs the one
  the lockfile at the root names, from the table in the step itself.

## Code review

The skills repository has no review profile that fits markdown skill text.
- skills: lang:python (unix, tui left out: no command line; the skill text is reviewed by implementation-review)

## Behaviour

On the R&D branch, record the head SHA whose push-gate status reads `success`.
Run the install step below on that SHA as its own step, then read step 1d
again as its own step (`rc=0`). The PR's head (`headRefOid`) must still equal
the recorded SHA; otherwise restart at step 1 and repeat the checks and the
install. Merge with the forge's expected-head condition, in one command: on
GitHub, the merge's head-commit match (`--match-head-commit`, confirmed
against `gh` in the implementation), or the other forge's atomic equivalent.
If that condition is unavailable or rejected, do not merge. Tests pin the SHA
comparison and extract the merge command, run against a fake forge that
accepts an unchanged head and rejects one moved after the final reread. The install step runs only when the PR's diff against its base
touches a manifest or lockfile. The worktree must be at `<head-sha>`; the
install runs at the root only. It is chosen by the lockfile at the root, run
bare with lifecycle scripts off: `pnpm install --frozen-lockfile --ignore-scripts`,
`npm ci --ignore-scripts`, `yarn install --immutable --mode=skip-build`,
`uv sync --locked`, `go mod verify` then `go list -mod=readonly ./...`,
`cargo fetch --locked`. Each fails when the lockfile disagrees with the
manifest. Afterwards `git status --short` must be empty. Exit 0 and a clean
tree: go on to step 1d. Any other exit: do not merge; report the install's
last error line and hand the PR back to the person. A 10-minute timeout, or a
registry or network error, reads `install not verified`, also does not merge,
and is not reported as a lockfile fault: only a lockfile-mismatch message is one.
A repository with no lockfile at the root skips the install. The step always
prints one line, `lockfile check: <manager> rc=<n>` or `skipped: <reason>`.

The diff test is `git -C <worktree> diff --name-only origin/<base>...<head-sha>`,
matched on the basename of each path against `package.json`, `*.lock`,
`*-lock.*`, `go.mod`, `go.sum`, `Cargo.toml`, `pyproject.toml`. A nested
manifest belonging to the root workspace triggers the root install even
when the root manifest and lockfile are unchanged. Membership is read from the
root: `workspaces` in `package.json`, `pnpm-workspace.yaml`, `[tool.uv.workspace]`,
`go.work`, or `[workspace]` in `Cargo.toml`; `pnpm-workspace.yaml`, `go.work` and
`bun.lockb` also count as manifests in the diff test. Independent nested
projects are reported on that line as outside this root-only check; the step
does not install inside them. The test adds a workspace fixture changing only
`packages/app/package.json` with an unchanged root lockfile: the root install
must run and reject the stale lockfile. Residual
race, as step 1d already states: a base that moves after 1d is read is not
caught here.

## Phases

- [x] Phase 1 — the R&D merge step runs the frozen install on the head (checked
  against its base by step 1d) when the diff touches a manifest or lockfile. A
  unit test pins the wording, extracts the diff command and runs it on fixtures
  (a manifest, a lockfile, docs only, a nested manifest), and
  runs the extracted install against a fake manager on PATH that exits 1 to pin
  that the command propagates the exit status, asserts the text says "do not merge" for every non-zero case, and pins the extracted merge command (one command, `--match-head-commit <recorded-sha>`) by running it against a fake `gh` on PATH that exits non-zero when the head differs from the recorded SHA (the merge decision itself is prose; this tests only the command): `parts/gate/skills/merge-when-green/SKILL.md`,
  `tests/test_merge_when_green_rnd_lockfile.py`

## Verification

- Phase 1: `python3 -m unittest discover -s tests -v` → exits 0, all tests pass; the new file runs 15 tests (Ran 15, OK; the pnpm test is skipped on a machine without pnpm) and the existing merge-when-green tests pass → exit 0
- Phase 1: `./scripts/check.sh` → exits 0 → exit 0 (py_compile, sh -n, unittest tests/)
- Phase 1: the diff command on a fixture where only `package.json` changed prints `package.json`; on a docs-only fixture it prints `docs/a.md`, which the matcher rejects; on a nested `packages/app/package.json` it prints that path → observed as stated (test_merge_when_green_rnd_lockfile.py, DiffFixtures; a lockfile change prints `pnpm-lock.yaml`, which triggers)
- Phase 1: a fixture that adds a dependency to a nested workspace member, `packages/app/package.json`, with an unchanged root `pnpm-lock.yaml` → `pnpm install --frozen-lockfile --ignore-scripts` run at the root exits non-zero (test_pnpm_frozen_install_rejects_a_stale_root_lockfile_after_a_nested_change; a plain-project fixture run by hand exited 1 with `ERR_PNPM_OUTDATED_LOCKFILE`) → non-zero
- Phase 1: `gh help pr merge` lists `--match-head-commit SHA` → listed
- Phase 1: the new test fails on the pre-change SKILL.md text (the install-check anchor is missing, the import raises) → exit 1 against the base text
- "Tests pass" is not a check on its own: the test fails on the pre-change text, as above.

## Decision log
- 2026-12-21 — the base re-read is not repeated as new work: step 1d already
  does it (`7a8107d`, Dec 14, after f206's Dec 13 merge), so this plan adds only
  the frozen install on the merge result, because `rnd` CI runs no install and
  1d proves containment, not that the lockfile installs.
- 2026-12-21 — round 1 edits grew the body past ×1.25, because the reviewers
  found wrong statements: `worktree-task` has no bootstrap table, the install
  ran after 1d instead of before the merge, and `uv sync --frozen` and
  `cargo fetch` accept a stale lockfile. Those are corrections, exempt from the
  growth rule; the lockfile commands and the failure-case test are what the
  plan is for.

## Implementation review
- Round 1 (F4b, `implementation-review` opus): rework (blocking: single-letter names; missing fake-manager and lockfile tests; hand-built diff command; skill text gap on `go mod verify` and the catch-all non-zero arm). `code-review-language` sonnet: approve-with-changes. All fixed in `09c2a6e`.
- Delta (interdiff from `b2ec39b`): both approve-with-changes, fixed in `09c2a6e`; confirming delta: both approve, every finding resolved.
- CI (PR #130, `check (ubuntu-24.04)` red): the test clones had no git identity on the Linux runner, so the fixture commit exited 128. Fixed in `694a36a` (identity set on the clone); its Delta approved, the cause resolved, all candidates fine.
- Correct-tree review (tree `08fbf0952afc`, opus): approve-with-changes, both low. Deliberate: the install check's `timeout 600` wrapper is not run by the fake-manager test, and the stale-lockfile test asserts a non-zero exit but not the `ERR_PNPM_OUTDATED_LOCKFILE` message; both are test-strength notes, recorded here rather than another round.
- Carried, not fixed: the one-way pattern check (a pattern added to the text but not to `PATTERNS` goes untested); the pnpm test runs only where pnpm is installed (it skips otherwise); `*-lock.*` also matches `foo-lock.txt`.
- Tokens and wall time: not recorded in the plan; the review ledger holds them (`greenbelay plan-review stats`).

## Outcome

## Full reviews (reference)

- **Backend** (sonnet): round 1 approve-with-changes (5 findings, 4 applied); round 2 approve-with-changes (3 findings: 1 applied, 1 carried, 1 carried); final delta approve-with-changes (0 applied; 1 medium carried: Phase 1 says "checked against its base by step 1d" while Behaviour orders install, 1d, headRefOid compare, merge; 2 low carried).
- **lang:python** (sonnet): round 1 approve-with-changes (6 findings, 4 applied); round 2 approve-with-changes (6 findings, 1 high applied, 5 carried); final delta approve (1 carried).
- **codex** (gpt-6-astra): approve-with-changes (2 high applied, 1 medium carried).
- Verdicts and tokens are in the review ledger (`greenbelay plan-review stats`).

<!-- panel: repos=skills reviewers=plan-review-backend,plan-review-language,codex body-sha=0fc7de455703 -->

What shipped: merge-when-green's R&D branch runs a frozen install on the recorded head when a PR touches a manifest or lockfile (`Install check`), then rereads step 1d, then merges with `--match-head-commit` pinned to that head. The test file runs 15 tests (13 at the first run, 2 added by the Delta). `./scripts/check.sh` exits 0; the full suite passes 293 tests.

Not observed: a real `rnd` PR merged under the new step; a pnpm run on a CI runner (the pnpm tests skip where pnpm is absent). The next `rnd` PR that touches `package.json` is the first real check: its `lockfile check:` line will show whether the install ran.
