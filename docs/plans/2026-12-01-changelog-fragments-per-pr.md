---
canonical: amont:docs/plans/2026-12-01-changelog-fragments-per-pr.md
canonical-plan-id: p-01M8S8X0R7RFTTB371WNBKXHQS
ticket: relais:drive-only/t18-changelog-fragments
phases: [2]
status: active
branch: prog/drive-only/t18-changelog-fragments
---
Part of [Changelog fragments per PR](https://github.com/greenharness/greengate/blob/main/docs/plans/2026-12-01-changelog-fragments-per-pr.md).
This repository carries Phase 2: `tag-release` runs `amont changelog collect <version>` before the release commit, and worktree-task F1/F8 and the plan template name the fragment.

## Code review
- skills: none — markdown skill text only

## Decision log
- 2026-12-02 — minimum amont is 6.3.1, not 6.3.0: v6.3.0 was tagged but never published (its release guard refused over `greenharness.toml`). `tag-release` also gained a paragraph listing the version files the guard compares (`Cargo.toml`, `greenharness.toml`, a `## v<version>` heading), added after that failure.
- 2026-12-02 — the Phase 2 dry run (a `tag-release` run in a temp repo with one fragment) was not run: the installed amont lacks `changelog` until 6.3.1 is installed. The verb itself is covered by amont's 14 integration tests. Phase 2 stays `active` until the first real `collect` release.
