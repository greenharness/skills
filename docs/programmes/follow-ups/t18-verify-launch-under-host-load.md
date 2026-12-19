+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills", "duro-app"]
+++
# Does the verify skill's Launch survive a loaded host

## Question

Filed 2026-12-19 from t01's Resolution (PR #115, merged). Both failed F2 runs
(sre-agent t41, duro-app t45) came from host load (load average 480 to 840).
t45 stalled on 2026-12-13 although duro-app #173 had lengthened Launch's
wait on CPU progress (t05). Is the progress signal wrong under that load, or
is such a host one where F2 cannot run and should say so?

## Look at

- duro-app's `verify-duro-app` Launch step and the t45 transcript.
- `create-verify-skill`'s Launch text (t05, PR #87) and
  `test_launch_waits_on_progress`.
- The plan's Outcome, host-load paragraph.

## Answer looks like

Either a Launch rule that a loaded host does not defeat (with a test), or a
verdict that reports host overload as its own blocker instead of a failure,
or the reason neither is worth it.

## Resolution

gist: a loaded host gets its own verdict, `fail: overloaded:` (exit 75), a blocker in F2, not a repair.

The progress signal was not wrong. In t45 (load 694 to 838 on 12 logical
CPUs) the launcher logged 91 `transport invoke timed out after 60000ms`
lines from vite's SSR module runner, a fixed 60 s deadline the app cannot
set (`transport.timeout ?? 6e4` in vite 6.4.6's `module-runner.js`). The
server then answered 500 and went idle, which the progress wait rightly read
as a stall. No Launch rule can wait out a deadline inside the toolchain, so
such a host is one where F2 cannot run, and it now says so:

- `create-verify-skill` Launch: a timing failure at 30 or more load per CPU
  prints `fail: overloaded: load <l> on <n> CPUs` and exits 75, after a
  clean teardown; every `fail:` line and a ready Launch print the load, so
  the provisional 30 can be recalibrated.
- `worktree-task` F2: that verdict is a blocker report, outside the repair
  budget; a third in a row goes to the person as a failure.
- Tests: `test_host_overload_is_its_own_verdict` and
  `test_f2_overload_is_a_blocker_not_a_repair`, red on the old text (14
  failures), green on the new.
- Plan: `docs/plans/2026-12-19-verify-host-overload-verdict.md`.

Follow-up: duro-app's and sre-agent's generated launchers adopt the verdict
in their own repositories.
