+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["social-planner"]
+++
# Make social-planner's verify launcher survive a probe timeout everywhere

## Question

Filed 2026-12-19 from t21's Resolution (social-planner PR #111). The launch
path now treats a `pgrep` timeout as "survivors unknown", but other probes in
`verify.py` still raise a traceback and exit 1 when a subprocess probe times
out: `lstart()`, `listener_groups` in doctor and drive, and cleanup's `ps -ww`.
`doctor` also reads a timed-out `pgrep` as a live group. Does each handle a
probe timeout as "unknown", with no traceback and no false live group?

## Look at

- social-planner's `.claude/skills/verify-social-planner/scripts/verify.py`:
  `lstart()`, `listener_groups`, the doctor and cleanup paths, and the Launch
  path's `pgrep` timeout handling to match.
- `scripts/test_verify.py`, where the t21 tests live.

## Answer looks like

A timed-out probe in each named place yields an "unknown" result with a
one-line message, never a traceback, and `doctor` does not report a live
group on a `pgrep` timeout. A test per place failed first on the old code.
The change is merged in social-planner with its checks green.
