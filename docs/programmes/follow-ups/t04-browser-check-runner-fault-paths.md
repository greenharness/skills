+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Does the browser-check runner lose or leak anything on its fault paths

## Question

The browser-check-fallbacks review (2026-11-19) kept three of the
Playwright runner's fault paths as deliberate. Is each worth fixing now?

- A fault after the report is printed is lost: nothing reaches stderr.
- A fault before a report skips what `stopOnSignal` does on a signal:
  stopping npm and removing the temporary directory. One shutdown helper
  would serve both.
- A crash between the aside rename and the second rename of the
  Playwright install leaves a `.stale-<pid>` sibling behind, which nothing
  sweeps.

## Look at

- `parts/workflow/skills/browser-check-runner/run.mjs`: the install
  (`mkdtempSync` near l.99, the `.stale-${process.pid}` aside near
  l.116), `stopOnSignal` (l.270) and its `SIGINT`/`SIGTERM` handlers.
- `docs/plans/2026-11-19-browser-check-fallbacks.md`, where the review
  findings were kept deliberate.

## Answer looks like

Per fault path: fixed with a test that fails first, or closed as not worth
doing, with the reason. A fix writes a late fault to stderr, routes a fault
before the report through the same shutdown as a signal, and either sweeps
`.stale-*` siblings at the next install or names the aside with `mkdtemp`.

## Resolution

gist: all three fault paths fixed in the browser-check runner, each with a test that failed first.

2026-12-13, plan [2026-12-13-browser-check-runner-fault-paths](../../plans/2026-12-13-browser-check-runner-fault-paths.md):

- **A fault after the report is printed:** fixed. A `phase` variable
  routes each uncaught fault; once the report is on stdout, a fault prints
  `browser-check-runner: fault after the report: <stack>` on stderr and
  the exit stays 0. A fault between the steps and the write keeps its
  `notes` line, as before.
- **A fault before a report:** fixed. `stopOnSignal` is now `shutdown`,
  which SIGINT, SIGTERM and a fault before a report (exit 2) all call: it
  stops npm, removes the unfinished install, closes the browser, each wait
  bounded by 5 s, and a run that finishes meanwhile prints no report.
- **A `.stale-<pid>` aside left by a crash:** fixed by a sweep at the next
  install, not by a `mkdtemp` name: a crash between the two renames leaks
  the aside whatever its name. A warm cache runs no install, so the sweep
  waits for the next one.
- **Tests:** the fault-before-report and stale-aside tests run offline,
  CI included; the late-fault test needs Playwright 1.60.0 cached, so it is
  local evidence and skips elsewhere.
- This ticket's `repos` now reads `skills`, the checkout's name: the old
  `greenharness-skills` fails `relais programme check`, as it still does
  for the sibling tickets.
