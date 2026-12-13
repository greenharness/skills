# Full reviews: The browser-check runner keeps its fault paths clean

All seats ran on sonnet. Codex: skipped in a programme run.

## Round 1 (body 3145deda489e)

- **backend**: approve-with-changes (22k, 20 s).
  1. high: "after the report" has no state in the code; `report` is set before
     `newContext`, so a fault there would be mishandled. Accepted (merged into
     the `phase` variable).
  2. medium: shutdown waits on the browser close and a pending launch
     unbounded. Accepted (5 s each).
  3. low: say `closeBrowser` is the normal path only. Accepted.
  4. low: stale-aside test should prove the sweep ran before npm. Rejected:
     an offline npm failure with an empty `browser-check/` already shows it.
  5. low: no check for `SKILL.md`. Accepted.
- **lang:python**: approve-with-changes (24k, 31 s).
  1. high: same state gap; add `reported`. Accepted (merged).
  2. medium: a fault's shutdown can race `main` printing a report. Accepted
     (`shuttingDown`).
  3. medium: the late-fault test skips without the Playwright cache. Accepted
     (stated as local evidence).
  4. low: fake npm `$$` and `exec`, pid polled with `os.kill(pid, 0)`.
     Accepted.
  5. low: sweep inside `installPlaywright` before `mkdtemp`. Accepted.
- **lang:typescript**: approve-with-changes (26k, 37 s).
  1. high: same state gap; the existing late-rejection test must stay green.
     Accepted (the `after-steps` phase keeps the notes line).
  2. high: shutdown/main race. Accepted (merged with python 2).
  3. medium: sweep placement and warm-cache limit. Accepted.
  4. medium: stray process from the fake npm. Accepted.
  5. low: local-only late-fault test. Accepted.

## Round 2 (body e6a60f2cb65b)

- **backend**: approve-with-changes (25k, 10 s). All five resolved; the
  rejection of 4 accepted. New low: set `reported` before the write, not
  after. Carried into implementation: the write is synchronous, so no fault
  callback can run between it and the flag.
- **lang:python**: approve (27k, 7 s). All resolved. Low: enforce the
  `SKILL.md` claim with a test assertion. Carried into implementation.
- **lang:typescript**: approve (29k, 8 s). All resolved. Low: comment that
  a setup-phase shutdown and `main`'s `finally` may both close the browser,
  harmlessly. Carried into implementation.
