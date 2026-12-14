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
   install both; the test step sets `BROWSER_CHECK_REQUIRED=1`.
2. `tests/test_browser_check.py` `require_browser`: when
   `BROWSER_CHECK_REQUIRED` is set, a missing install fails instead of
   skipping, so CI can never skip the test silently.

## Verification

Local: with the env var set and the cache empty the test fails; with the
cache present it passes. CI: the PR's run shows the test as run, not skipped
(`-v` output).
