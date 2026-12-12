---
status: done
branch: prog/scheduled-retro/t04-move-the-retro
repos: [skills]
adrs: [ADR-0107]
ticket: decisions:scheduled-retro/t04-move-the-retro
plan-id: p-01M9KYRWCV8W95XGFNQ81W0883
---
# Weekly retro as the workflow part's tool

## Review panel

👉 **Decide:** none — approve if a portable sh script with stubbed-PATH tests is the right home for the retro.
📍 skills · 2 phases · 1 PR · 1 release · next: Phase 1. Panel: backend, lang:python, platform, tui, unix (sonnet); codex: skipped in a programme run.
**Changed by review:** release check step no longer breaks on extra tarballs; `status` partial when the program is gone; report written atomically.
**Verdicts:** 4 approve-with-changes, 1 approve (round 2); 9 carried into implementation; words 343 → 476 (×1.39); remove 0, merge 0.

📄 Full reviews: [weekly-retro-tool.reviews.md](2026-12-12-weekly-retro-tool.reviews.md)

## Picture

```
skills release v*
  -> retro-weekly-<ver>-<target>.tar.gz x4 + SHA256SUMS
       (grh pins them in the next PR)
retro-weekly install
  -> ~/Library/LaunchAgents/<label>.plist
launchd, Mondays 08:57
  -> retro-weekly run -> ~/.claude/retro/<date>.md
run reads only published queries:
  greenbelay, relais, greenspotter
```

The picture shows the release, the install and the Monday run.

## Goal

The weekly retro (today a script and a launchd job in the person's dotfiles)
ships from this repository as the workflow part's tool. A release carries it
as one tarball per target, and its own `install` writes the Monday job. It
reads every harness tool only through that tool's published query.

## Non-goals

- grh's catalog pin and the dotfiles removal: separate PRs of the same
  programme ticket (decisions `scheduled-retro/t04-move-the-retro`).
- A Linux schedule: `install` exits 1 on Linux and writes nothing.
- Changing what the retro skill judges, or the Time to done join.

## Code review

- skills: backend, lang:python, platform, unix (tui left out: no screen)

## Behaviour

- `retro-weekly run` writes `~/.claude/retro/<date>.md`: `candidates: N`, the
  harness lines, `## Time to done`, `## Candidate rulings`, then the flagged
  sessions. Each section has content or a one-line gap.
- Flagged sessions come from `greenbelay flagged-sessions --days 7 --json`
  (schema 1), the reviewed models from `greenbelay harness-review --reviewed
  --json`; neither reads greenbelay's store. A partial window prints a line.
- A transcript is read only when one of its first records carries a dotted
  `version`; otherwise the session yields no fact and `claude` is not run.
- The report is written to a temp file and renamed; a failed write exits 1;
  INT/TERM clean up. `run` prints the report path; `--help` exits 0.
- The reads the script still makes outside a published query are named:
  `greenbelay/rulings/*.jsonl` (versioned `greenspotter.ruling/1`, allowed by
  ADR-0088; its directory wants a greenbelay contract, a follow-up), and the
  retro skill's own `greenbelay mine` and transcript reads in `claude -p`.
- `install`/`uninstall`/`status` manage `com.greenharness.retro-weekly`
  (Mondays 08:57); `status` prints `{"state":"present|absent|partial"}`;
  `partial` is a plist not loaded, or whose program path is gone.

## Phases

- [x] Phase 1 — the script and its tests: `tools/retro-weekly/retro-weekly`, `tests/test_retro_weekly.py`, `scripts/check.sh` (`sh -n` on the script)
- [x] Phase 2 — the release assets: `.github/workflows/release.yaml`, `README.md`. The check step unpacks only the skills tarball and asserts each retro tarball holds exactly `retro-weekly`, executable.

## Verification

- `python3 -m unittest discover -s tests` → 39 retro tests, whole suite 214+, all OK (observed).
  `./scripts/check.sh` → exit 0, 25 checks passed.
- A run with this machine's real tools into `RETRO_DIR=/tmp/retro-t04` → exit 0; headings
  `## Time to done` (a real table) and `## Candidate rulings`; the sessions line reads
  "greenbelay has no flagged-sessions query", because the installed greenbelay predates the
  query (greenbelay#455, unreleased here). The old report 2026-12-07 has the same two headings
  plus its session sections.
- PATH without greenbelay → exit 0, the "not installed" line (test). A transcript with no
  dotted `version` → a `Skipped:` line, `claude` not run (test). `install` on Linux → exit 1,
  no plist (test).
- After the tag, not before: the release's tarball for this machine holds exactly
  `retro-weekly` (executable) and its sha256 matches `SHA256SUMS`; recorded in the PR that
  pins it.

## Implementation review

- implementation-review (opus): round 1 approve-with-changes (README splice, per-line transcript read, names, unticked phases: all fixed); fresh round on the final tree approve-with-changes (name the rulings read: fixed); Delta approve; final Delta (TERM reaping) approve-with-changes: the TERM test also passes before the fix, and a missing started FIFO would hang it (deliberate: it checks exit 143 and an empty report dir; the reap itself is by construction).
- code-review unix, backend, lang:python, platform (sonnet): approve-with-changes in round 1, approve or approve-with-changes in the Delta; stop_claude does not `wait` after `kill` (deliberate: the work dir is removed either way); `sort`/`uniq` stay in the claude allowlist (deliberate: carried from the dotfiles script).

## Rollback

Revert the PR; nothing publishes before a `v*` tag. A tag already pushed
with a bad asset set is not re-pushed: the fix ships as the next version.

<!-- panel: repos=skills adds=cli reviewers=backend,lang:python,platform,tui,unix body-sha=bfe24ab21fb7 -->
