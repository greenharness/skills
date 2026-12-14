+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Does the browser-check late-fault test run in CI

## Question

Filed 2026-12-13 from t04's Resolution. The test that a fault after the
report is printed writes `browser-check-runner: fault after the report` to
stderr and exits 0 runs only when Playwright 1.60.0 is already cached. Its
plan says it "skips elsewhere, so it is local evidence only"
(`docs/plans/2026-12-13-browser-check-runner-fault-paths.md`, l.105-106).
So CI never runs it, and a regression of that path would pass the branch.

Should CI run this test, or should the late-fault path get a test that
needs no browser install?

## Look at

- `parts/workflow/skills/browser-check-runner/run.mjs`: `PLAYWRIGHT_VERSION`
  (l.13) and the install into `${XDG_CACHE_HOME:-~/.cache}/browser-check/`.
- The late-fault test in the suite, and the condition under which it skips.
- The repository's CI workflow, for whether it can cache or install
  Playwright 1.60.0.

## Answer looks like

Either CI installs or caches Playwright 1.60.0 so the late-fault test runs
without skipping there, or the late-fault path gets an offline test that
needs no browser install. The Resolution says which, and names a CI run in
which that test ran rather than skipped.

## Resolution

gist: CI installs Playwright 1.60.0 and its headless shell (cached), and a missing install fails rather than skips, so the late-fault test runs in CI.

CI now caches `~/.cache/browser-check` and the Playwright browser cache,
keyed on the pin read from `run.mjs`, installs both with one runner call
against a `data:` page, and runs the tests with `BROWSER_CHECK_REQUIRED=1`:
`require_browser` then fails on a missing install instead of skipping. The
Linux job is pinned to `ubuntu-24.04` (Playwright 1.60.0 has no headless
shell for ubuntu 26.04, now `ubuntu-latest`; the pin names its
`holds-until`). The first run, with `ubuntu-latest`, failed on exactly that,
which is how the pin was found.

Evidence: run 49258265852 (PR #104), conclusion `success` on both jobs:
`Ran 257 tests ... OK` with no `skipped=` count, so
`test_fault_after_the_report_reaches_stderr` ran on `ubuntu-24.04` and
`macos-latest`. Plan: `docs/plans/2026-12-14-browser-check-late-fault-test-in-ci.md`.

Open: nothing warns when a later Playwright supports ubuntu 26.04; the pin's
`holds-until` comment in `ci.yaml` is the only record.
