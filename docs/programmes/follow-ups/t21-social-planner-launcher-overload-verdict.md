+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["social-planner"]
+++
# Give social-planner's verify launcher the host-overload verdict

## Question

Filed 2026-12-19 from t20's Resolution (skills PR #121). social-planner's
`verify-social-planner` launcher (`scripts/verify.py`) does not yet print the
host-overload verdict that t18 added to `create-verify-skill` (skills PR #119),
and that t19 gives application-landscape. Under load its PGlite worker timed out
at load 450 in the f154 run, and the only handling is a SKILL.md note. Does the
launcher adopt the verdict, so a loaded host gets `fail: overloaded:` and exit 75
as its own blocker?

## Look at

- social-planner's `.claude/skills/verify-social-planner/scripts/verify.py`, its
  Launch timing failure path, and its SKILL.md note on the PGlite timeout.
- skills' `t18-verify-launch-under-host-load.md` Resolution: the verdict's
  rule (30 or more load per CPU, exit 75, clean teardown) and its two tests,
  `test_host_overload_is_its_own_verdict` and `test_f2_overload_is_a_blocker_not_a_repair`.
- skills' `t19-verify-launcher-overload-verdict-in-application-landscape.md`:
  the same change, for the other launcher.
- skills' `parts/workflow/skills/create-verify-skill/SKILL.md`, the Launch
  text the generated launcher must match.

## Answer looks like

The launcher prints `fail: overloaded: load <l> on <n> CPUs` and exits 75 on a
timing failure at 30 or more load per CPU, after a clean teardown; every
`fail:` line and a ready Launch print the load. A test covers it and failed
first on the old text. The change is merged in social-planner with its checks
green.

## Resolution

gist: social-planner's launcher prints `fail: overloaded:` and exits 75 on a launch deadline miss at 30 or more load per CPU (social-planner PR #111).

`verify.py` marks Launch's deadline expiry (not a server exit) as the timing failure. After a clean teardown, at 30 or more 1-minute load per CPU, it prints `fail: overloaded: load <l> on <n> CPUs` after the plain `fail:` line and exits 75; the two lines share one load reading. Below 30, `load unknown`, a failed or unconfirmed teardown, or a server exit keep exit 1. Every `fail:` line and the ready line print the load; the pidfile path stays the first stdout line. A `pgrep` timeout is now "survivors unknown" and `stop_group` goes straight to KILL instead of polling.

- Tests: `scripts/test_verify.py`, 12 tests; against origin/main's `verify.py` 7 fail (4 failures, 3 errors), all pass now.
- Verification: a real launch printed the ready line with load; a real launch with the threshold forced gave both `fail:` lines and exit 75 with no group left.
- Plan: social-planner `docs/plans/2026-12-19-verify-launcher-overload-verdict.md`. Review: implementation review, code-review backend and unix; only lows remained.
- Carried, not filed: `lstart()`, `listener_groups` in doctor/drive and cleanup's `ps -ww` still raise a traceback (exit 1) on a probe timeout, and `doctor` reads a timed-out `pgrep` as a live group; the 30 stays provisional until the printed loads recalibrate it.
