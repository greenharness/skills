---
status: done
branch: prog/follow-ups/t04-browser-check-runner-fault-paths
repos: [skills]
adrs: []
ticket: skills:follow-ups/t04-browser-check-runner-fault-paths
plan-id: p-01M9QYCE29042QBGQ7EH934T85
---
# The browser-check runner keeps its fault paths clean

## Review panel

👉 **Decide:** none — approve if fixing all three fault paths, each with a red-first test, beats closing them.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python, lang:typescript (sonnet); codex: skipped in a programme run.
**Changed by review:** a `phase` decides where a fault goes; shutdown bounds its browser waits and suppresses the report; sweep placement stated.
**Verdicts:** 3 approve-with-changes, then 2 approve and 1 approve-with-changes (low); 3 carried; words 614 → 747 (×1.22); remove 0, merge 0.

📄 Full reviews: [browser-check-runner-fault-paths.reviews.md](2026-12-13-browser-check-runner-fault-paths.reviews.md)

## Picture

```
fault or signal          before the report            after the report
SIGINT / SIGTERM   -->   shutdown(130 / 143)          shutdown(130 / 143)
uncaught fault     -->   shutdown(2)  [was: browser   stderr line, exit 0
                         closed only; npm and tmp     [was: note pushed
                         dir left behind]             into a printed report]
shutdown: stop npm, remove the install dir, close the browser, exit
next install: remove playwright-*.stale-* siblings first
```

The picture shows which path each fault takes, before and after the fix.

## Goal

The browser-check-fallbacks review (2026-11-19) kept three fault paths of
the Playwright runner as deliberate. Each is small to fix and testable
offline or with the cached browser, so all three are fixed: a fault after
the report reaches stderr, a fault before the report shuts down like a
signal, and a `.stale-*` aside left by a crash is swept at the next install.

## Non-goals

- `.tmp-*` install directories left by a SIGKILL: a live install of
  another run looks the same, so nothing sweeps them.
- A second signal during shutdown exiting at once: shutdown waits are
  already bounded (5 s for npm).
- Any change to the report's shape or to exit codes 0, 2, 130 and 143.

## Code review

- skills: backend, lang:python, lang:typescript

## Behaviour

- **Where a fault goes.** A module `phase` replaces the `report` test in
  `onFault`: `setup` (until the steps start, `newContext` included) calls
  `shutdown("fault", 2)`; `steps` puts it in `stepsError`, as today;
  `after-steps` (title, shots, `closeBrowser`, serialising) keeps today's
  `notes` line, so `test_rejection_after_the_steps_return_still_gives_one_report`
  stays green; `reported`, set right after the stdout write, prints one
  line, `browser-check-runner: fault after the report: <stack>`, on stderr,
  with exit 0 and stdout still the one report. (Today that note is pushed
  into an already printed report, and is lost.)
- **Fault before a report.** `stopOnSignal` becomes `shutdown(reason,
  code)`: it stops a running npm (SIGTERM, then waits for its close up to
  5 s), removes the unfinished install directory, and closes the browser,
  a pending launch included, each wait bounded by 5 s, then exits with
  `code`. It sets `shuttingDown` first, and `main` skips the stdout write
  when it is set, so a run that finishes during the wait never prints a
  report and then exits non-zero. `closeBrowser` stays the normal path's
  close only. SIGINT (130), SIGTERM
  (143) and a fault before a report (2) all call it. A second call while one
  runs returns the first one's promise, so a signal during a fault's
  shutdown does not run it twice. The fault's stack is printed on stderr
  first, as today.
- **Stale aside.** In `installPlaywright`, after `mkdirSync(parent)` and
  before `mkdtempSync` and npm, the runner removes every sibling directory
  in `browser-check/` whose name starts with `playwright-` and contains
  `.stale-`; an error, `readdirSync`'s included, is ignored. A warm cache
  runs no install, so it sweeps nothing until the next install.
  An aside is never read, only removed, so removing another run's aside
  is safe. Chosen over naming the aside with `mkdtemp`: a crash between
  the two renames leaks the aside whatever its name; only a sweep reclaims
  it.
- `SKILL.md`'s exit-status section says that exit 2 from a fault before
  the report also stops npm and removes the install directory, and that a
  fault after the report is on stderr with exit 0.

## Phases

- [x] Phase 1 — three fixes, each with a test that fails first:
  `parts/workflow/skills/browser-check-runner/run.mjs`,
  `parts/workflow/skills/browser-check-runner/SKILL.md`,
  `tests/test_browser_check.py`,
  `docs/programmes/follow-ups/t04-browser-check-runner-fault-paths.md`

## Verification

Each test is written and run red on `origin/main`'s `run.mjs` before the fix:

- Late fault: a steps module wraps `process.stdout.write` so a
  `setImmediate` throw fires right after the report is written → exit 0,
  stdout parses as one report, stderr holds `fault after the report` and
  the error text. Runs when Playwright 1.60.0 is cached (it is here); it
  skips elsewhere, so it is local evidence only.
- Fault before a report: `node --import <preload> run.mjs` with a fake
  `npm` (`echo $$ > pidfile; exec sleep 60`); the preload throws from a
  timer once that pid file exists, and the test kills the pid in a
  `finally` if it is still alive → exit 2, empty stdout, the error on stderr, no directory
  left in `browser-check/`, and the fake npm's pid gone within 10 s.
- Stale aside: the offline install test seeded with
  `browser-check/playwright-1.60.0.stale-99999/x` → exit 2 (offline) and
  `browser-check/` empty.
- `SKILL.md` names `fault after the report` and the exit 2 cleanup.
- `scripts/check.sh` exits 0.

Observed (input → expected → actual):

- Late fault → exit 0, report, stderr line → red on `origin/main`'s runner
  (`'fault after the report' not found in ''`); green on the branch.
- Fault before a report → exit 2, empty stdout, nothing left, npm gone → red
  on `origin/main` (`['playwright-1.60.0.tmp-a6mPBy'] != []`; with pipes the
  leaked `sleep` held stderr open for the full 60 s); green on the branch.
- Stale aside → `browser-check/` empty → red on `origin/main`
  (`['playwright-1.60.0.stale-99999'] != []`); green on the branch.
- `SKILL.md` → `test_exit_status_names_the_fault_paths` green.
- `tests/test_browser_check.py` → 23 of 23 pass (the Playwright page tests
  ran, not skipped); `scripts/check.sh` → exit 0, 226 tests OK.

## Implementation review

- implementation-review (opus): approve-with-changes; Delta approve-with-changes: phase ticked and results recorded here; `fault during shutdown` to stderr; `repos` fix named in the Resolution.
- backend (sonnet): approve-with-changes; Delta approve-with-changes: exit code set at shutdown start, one stderr line. Deliberate: `read_pid` None on a half-written pidfile (echo runs before the fault can fire).
- lang:python (sonnet): approve-with-changes, Delta approve: helpers moved and hardened. Deliberate: SKILL assertion pins only the phrase.
- lang:typescript (sonnet): approve-with-changes, Delta approve: explicit fallback, JSDoc on `phase`. Tokens: 33k+30k opus, 27k+16k, 18k+14k, 25k+14k sonnet.

## Decision log

- 2026-12-13 — `phase = "reported"` is set right after the write, as planned: no fault callback can run between the synchronous call and the next line (backend's round-2 low, carried).
- 2026-12-13 — this ticket's `repos` corrected to `skills`; the sibling tickets keep `greenharness-skills`, not this ticket's to change.

<!-- panel: repos=skills reviewers=backend,lang:python,lang:typescript body-sha=e6a60f2cb65b -->
