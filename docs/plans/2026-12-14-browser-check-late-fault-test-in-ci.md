---
status: approved
branch: prog/follow-ups/t13-browser-check-late-fault-test-in-ci
repos: [skills]
adrs: []
ticket: skills:follow-ups/t13-browser-check-late-fault-test-in-ci
---
# CI runs the browser-check late-fault test

## Why

The test that a fault after the report reaches stderr (and the other
`RunnerPage` tests) skip unless Playwright 1.60.0 and its headless shell are
cached. CI caches neither, so a regression of that path passes the branch.

## Decision

Install, not an offline test: the path under test is the real process
writing a real report to a real pipe, which a stub would not exercise.

## Changes

1. `.github/workflows/ci.yaml`: cache `~/.cache/browser-check` and the
   Playwright browser cache keyed on `PLAYWRIGHT_VERSION` read from
   `run.mjs`; a step runs the runner once against a `data:` page to
   install both (the Linux job is pinned to ubuntu-24.04: Playwright 1.60.0
   has no headless shell for ubuntu-latest, now 26.04); the test step sets `BROWSER_CHECK_REQUIRED=1`.
2. `tests/test_browser_check.py` `require_browser`: when
   `BROWSER_CHECK_REQUIRED` is set, a missing install fails instead of
   skipping, so a missing install (not a missing node, which the install step
   already needs) cannot skip the test silently in CI.

## Verification

Local, run on the branch (Playwright 1.60.0 installed into a scratch cache
by the install step's own command):

- cache present, `BROWSER_CHECK_REQUIRED=1`: all 5 `RunnerPage` tests pass,
  including `test_fault_after_the_report_reaches_stderr` (71 s).
- cache empty, `BROWSER_CHECK_REQUIRED=1`: 5 failures, "Playwright 1.60.0 is
  not installed in the browser-check cache".
- cache empty, variable unset: `OK (skipped=5)`.

CI: a green run with `BROWSER_CHECK_REQUIRED=1` means the test ran, because a
missing install now fails. The run id goes in the ticket's Resolution.
