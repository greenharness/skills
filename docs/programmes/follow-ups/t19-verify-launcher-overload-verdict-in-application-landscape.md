+++
type = "task"
mode = "afk"
status = "open"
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
