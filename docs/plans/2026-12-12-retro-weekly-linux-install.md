---
status: done
branch: fix/retro-weekly-linux-install
repos: [skills]
adrs: [ADR-0107]
ticket: decisions:scheduled-retro/t04-move-the-retro
plan-id: p-01M9M1200YXTQWZPHK3QBXWCGJ
---
# The retro tool installs cleanly on Linux

## Review panel

👉 **Decide:** none — approve if a Linux install that does nothing and passes is right for the workflow part.
📍 skills · 1 phase · 1 PR · next: Phase 1. Panel: backend, lang:python (sonnet); codex: skipped in a programme run.
**Changed by review:** tests pin the OS they mean; Linux checks and the status trade-off are stated.
**Verdicts:** 2 approve-with-changes, then 2 approve (round 2); 4 carried; words 208 → 321 (×1.54); remove 0, merge 0.

📄 Full reviews: [retro-weekly-linux-install.reviews.md](2026-12-12-retro-weekly-linux-install.reviews.md)

## Picture

```
grh install workflow (any OS)
  -> places retro-weekly, runs `retro-weekly install`, asks `status`
macOS : writes the launchd job   -> status present
Linux : writes nothing, exits 0  -> status present, scheduled false
```

The picture shows that grh's install passes on both systems.

## Goal

grh confirms a tool's integration with `status` after `install`, and the
workflow part is in `grh install --all`. A Linux install that exits 1 would
fail that whole part, so the tool installs as a no-op there.

## Non-goals

- A Linux scheduler (cron or systemd): the person's open question in the
  programme.

## Code review

- skills: backend, lang:python

## Behaviour

- `retro-weekly install` on a non-macOS system writes nothing, prints one
  stderr line and exits 0; `status` there prints
  `{"state":"present","scheduled":false}`. macOS is unchanged. `uninstall` there is a no-op. Accepted trade-off: on Linux `status` says present although nothing is scheduled; `scheduled:false`, in the header and `--help`, is the only signal.
- The tests pin `RETRO_OS=Darwin` unless one says otherwise, and one test takes the real `uname` fallback through a stub.
- This replaces ADR-0107's "install exits 1 on Linux", which assumed an
  experimental part like beacon-sender; the workflow part is not.

Follow-up: amend ADR-0107 in the decisions repository (the programme's closing step).

## Phases

- [x] Phase 1 — the no-op install: `tools/retro-weekly/retro-weekly`, `tests/test_retro_weekly.py`, `README.md`

## Implementation review

- implementation-review (opus): round 1 approve-with-changes (unticked phase, unrecorded verification, uninstall test, help line: fixed); Delta approve (low: the `uninstall` help line still says "remove the job"; deliberate, text only).
- code-review backend and lang:python (sonnet): approve-with-changes in round 1 (test assertions: fixed); both approve in the Delta.

## Verification

- `RETRO_OS=Linux retro-weekly install` → exit 0, one stderr line ("no scheduler on this
  OS"), no plist written; `status` → `{"state":"present","scheduled":false}`; `uninstall`
  leaves a plist in the agents directory alone (tests assert each, plus the real-`uname`
  path through a stub). 43 retro tests pass; `./scripts/check.sh` exits 0 (observed).
  CI runs the suite on macOS and Ubuntu.
- Pending, recorded in the grh PR: `grh install workflow --yes` on this machine still
  writes the plist; on Linux it is expected to exit 0 (no container was at hand).

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=ab65b2afb98d -->
