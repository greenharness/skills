+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["application-landscape"]
+++
# Give application-landscape's verify launcher the host-overload verdict

## Question

Filed 2026-12-19 from t17's Resolution (application-landscape PR #362). Its
`verify-application-landscape` launcher does not yet print the host-overload
verdict that t18 added to `create-verify-skill` (skills PR #119): under load
it still reports a timing failure as a plain failure. Does the launcher adopt
the verdict, so a loaded host gets `fail: overloaded:` and exit 75 as its own
blocker?

## Look at

- application-landscape's `.claude/skills/verify-application-landscape/scripts/verify.py`,
  its Launch timing failure path.
- skills' `t18-verify-launch-under-host-load.md` Resolution: the verdict's
  rule (30 or more load per CPU, exit 75, clean teardown) and its two tests,
  `test_host_overload_is_its_own_verdict` and `test_f2_overload_is_a_blocker_not_a_repair`.
- skills' `parts/workflow/skills/create-verify-skill/SKILL.md`, the Launch
  text the generated launcher must match.

## Answer looks like

The launcher prints `fail: overloaded: load <l> on <n> CPUs` and exits 75 on a
timing failure at 30 or more load per CPU, after a clean teardown; every
`fail:` line and a ready Launch print the load. A test covers it and failed
first on the old text. The change is merged in application-landscape with its
checks green.

## Resolution

gist: application-landscape's launcher prints `fail: overloaded:` and exits 75 on a timing failure at 30 or more load per CPU (application-landscape PR #363).

`verify.py` marks Launch's stall and cap, a Drive journey whose every failed
check (the sign-in included) timed out, and an e2e ceiling overrun as timing
failures. At 30 or more 1-minute load per CPU, and for Launch only after a
successful teardown, it prints `fail: overloaded: load <l> on <n> CPUs` after
the plain line and exits 75. Below 30, with `load unknown`, after a failed
teardown or on a non-timing failure it exits 1 as before. Every `fail:` line
and the ready Launch print the load; stdout stays the pidfile path. A timeout
is read from the exception type (`Reply.timed_out`, `socket.timeout` on
Python 3.9), not from message text.

- Tests: `HostOverload` in `test_verify.py` (34 tests in all); against
  origin/main's `verify.py` the new file gave 3 failures and 7 errors, now OK.
- Plan: application-landscape `docs/plans/2026-12-19-verify-launcher-overload-verdict.md`.
  Review: one backend plan review in place of the 9-seat panel (a Python
  launcher only), implementation review and code-review backend and unix; only
  lows remained.
- Carried, not filed: the e2e timeout kills Playwright's direct child only, so
  grandchildren may keep the load up; a `fail:` line and the verdict line can
  show two load readings; an `http()` line over 90 columns; the 30 stays
  provisional until the printed loads recalibrate it.
