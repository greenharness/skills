+++
type = "task"
mode = "afk"
status = "open"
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
