---
status: done
branch: prog/follow-ups/t25-release-merge-when-green-clean-rounds
repos: [skills, grh]
adrs: []
ticket: skills:follow-ups/t25-release-merge-when-green-clean-rounds
plan-id: p-01MAG2M7TR1KBGYXK9JPY6EBMT
---
# Release the clean round rule

## Review panel

👉 **Decide:** none — approve if the installed `merge-when-green` should follow the rule already on `main`.
📍 skills, grh · 3 phases · 2 PRs · 2 releases · next: Phase 1. Panel: backend, lang:rust, tui, unix (sonnet), codex.
**Changed by review:** `grh --version` gate before the install; all three skills compared; a skipped file stops the phase.
**Verdicts:** 4 approve, 1 approve-with-changes (codex); 1 carried; words 627 → 703 (×1.12); remove 0, merge 0.
📄 Full reviews: [reviews](2026-12-23-release-clean-round-rule.reviews.md)

## Picture

```
today
  skills main (new 1d) --X no tag        installed skill (old 1d)
                                            ^
                          grh 0.16.17 ------+  pins 0.38.3

after this plan
  skills main (new 1d) --tag v0.38.4--> tarball
                                          |
  grh catalog pins it <-------------------+
        |
        +--v0.16.19--> Homebrew --grh install--> installed skill (new 1d)
```

The new step 1d used to stop at `main`; after this plan it reaches the
installed skill through a skills tag, a grh pin and `grh install`.

## Goal

`merge-when-green` on skills `main` no longer counts a rebase round where only
the base moved (PR #136), but sessions read the installed copy, which is still
v0.38.3 with "At most 3 rounds" and the hand-written poll loop. This plan
releases the skills, moves grh's pin to that release, and refreshes the
installed copy, so sessions follow the new rule.

## Non-goals

- No change to any skill's text: the release carries what `main` holds.
- No hand copy of skill files into `~/.claude/skills`: grh's receipt would
  no longer match what is on disk.
- No upgrade of other parts (greengate, greenbelay, relais): grh adopts the
  binaries already on PATH.
- No refresh of the `workflow` part. Its installed copies are at v0.38.2 and
  two were edited by hand (`worktree-task`, and `browser-check` with a local
  `mcpServers` block), so it needs its own merge; it goes in the leftovers.
- No fix for the macOS CI job that GitHub cancels unstarted.

## Code review

- skills: none — markdown only
- grh: none — a version and checksum pin, no code

## Behaviour

- skills `v0.38.4` exists on GitHub with its tarballs and `SHA256SUMS`. It is
  a patch: every change since v0.38.3 is a fix or a wording change.
- grh `v0.16.19` pins `skills_version = "0.38.4"` with the sha256 read from
  that release's `SHA256SUMS`, and Homebrew serves it.
- `~/.claude/skills/merge-when-green/SKILL.md` is byte-identical to the file
  at `v0.38.4`; so are `tag-release` and `relais-verified-push`, the other two
  skills of the `greengate` part.
- No file outside those three skills changes, and `--replace` is never used.

## Phases

- [x] Phase 1 — tag skills `v0.38.4` on `origin/main` (3e14a20, contains
  2a684b9) with `amont land --tag`, once its Ubuntu check is green; read back
  the release assets. No file changes; the tag carries
  `parts/gate/skills/merge-when-green/SKILL.md`.
- [x] Phase 2 — in grh, one PR: `catalog.toml` (version and sha256),
  `Cargo.toml`, `Cargo.lock`, `CHANGELOG.md` (`## v0.16.19`: the pin moves from v0.38.3
  to v0.38.4, what changed in `merge-when-green` and the other skills, and the
  `grh install` command that places it), and the pointer
  `docs/plans/2026-12-23-release-clean-round-rule.md`. `make check` and
  `make pins-check` pass; merge on green, tag `v0.16.19`, wait for the
  release and the Homebrew formula.
- [x] Phase 3 — `brew update`, `brew upgrade fredericrous/tap/grh`, check
  that `grh --version` prints 0.16.19 (stop if not), then
  `grh install greengate --yes`. A skipped file stops the phase and is
  reported; the `--replace` command grh suggests is not run. Compare the installed files with the tag; close `docs/programmes/follow-ups/t25-release-merge-when-green-clean-rounds.md`
  with its Resolution, in the skills PR.

## Decision log

- 2026-12-23 — v0.38.4, not v0.39.0, because the commits since v0.38.3 are
  fixes and wording.
- 2026-12-23 — the pin goes through a grh release, because grh compiles the
  catalog into its binary: no installed grh can place v0.38.4 without one.
- 2026-12-23 — only the `greengate` part is installed, because it holds
  `merge-when-green`, its installed files equal v0.38.3 (compared byte for
  byte), and the `workflow` part holds hand edits.
- 2026-12-23 — grh skipped `tag-release/SKILL.md`, so Phase 3 stopped there
  without `--replace`: another session had edited that installed file at 02:32
  (skills PR #143, open). It keeps that edit and lacks v0.38.4's
  `greengate ci wait` step until #143 is released and installed. The
  `merge-when-green` file, which the ticket is about, was placed.
- 2026-12-23 — the grh tag was landed from a checkout of the merge commit: the
  first try was refused, because the audit gate reads the checkout's lockfile.

## Verification

- Phase 1: `gh release view v0.38.4` → the skills tarball, four retro
  tarballs and `SHA256SUMS` → all six present; release run 51202946153 green;
  the tarball's `merge-when-green` equals the tagged file.
- Phase 2: `make pins-check` in grh → the v0.38.4 tarball matches the pin and
  the catalog's lists → exit 0; `make check` → exit 0, 236 tests; grh PR #98
  merged as 17fa1e4, tag `v0.16.19` on it; release run 51220958186 → success on
  attempt 5 (GitHub had cancelled the x86 macOS job unstarted four times), its
  Homebrew tap job → success, not skipped.
- Phase 3: `grh --version` before the install → 0.16.19; the install output →
  one skipped file, `tag-release` (see the Decision log); `grep -c "At most 3
  rounds"` on the installed skill → 0; `cmp` with `v0.38.4` → identical for
  `merge-when-green` and `relais-verified-push`, different for `tag-release`;
  step 2 names `greengate ci wait` and holds no poll loop; hashes of all 435
  installed skill and agent files before and after → only
  `merge-when-green/SKILL.md` changed; `git status` in the skills checkout →
  clean.

## Implementation review

- grh, round 1 (opus, 37k, 41 s): approve-with-changes; fixed: the changelog
  says `greengate ci wait` needs greengate 6.22.0.
- grh, delta (opus, 21k, 18 s): approve.
- skills, round 1 (opus, 29k, 34 s): approve-with-changes; Behaviour still
  promises `tag-release` identical, deliberate: the approved text stays, the
  Decision log holds the deviation.

## Outcome

skills v0.38.4 and grh v0.16.19 are released, and sessions now read the new
step 1d. Not refreshed: the installed `tag-release`, and the `workflow` part,
which holds hand edits. What surprised: grh still pins greengate 4.11.0, which
has no `ci wait`, so a machine set up by grh alone gets skills that call a
missing command.

<!-- panel: repos=skills,grh reviewers=backend,lang:rust,tui,unix,codex body-sha=f88dbd3317cc -->
