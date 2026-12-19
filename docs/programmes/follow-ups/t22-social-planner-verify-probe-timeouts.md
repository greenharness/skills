+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: social-planner's verify launcher reports a probe timeout as "unknown" (one `fail:` line, exit 1, no traceback) in every named place (social-planner PR #112).

`verify.py` runs `lstart()`, `listener_groups` and cleanup's `ps -ww` through one `probe()` that raises `ProbeTimeout`; doctor, drive and cleanup catch it and print `fail: <probe> probe timed out, state unknown (host loaded) — retry`. `doctor` reads a `pgrep` timeout as unknown, not a live group. Review also had these covered: Launch's post-start `lstart` (stays None, cleanup falls back to the command line), drive's `git rev-parse`, cleanup's `pgrep` (signals nothing), and Launch's existing-pidfile `pgrep`.

- Tests: `test_verify.py`, 21 tests; the 9 new `ProbeTimeouts` tests fail on origin/main's `verify.py`, all pass now.
- Plan: social-planner `docs/plans/2026-12-19-verify-probe-timeouts.md`. Review: implementation review, code-review backend and unix; only lows and design notes remained.
- Carried, not filed: cleanup now refuses (exit 1) when `pgrep` is unknown instead of killing blind, so a probe-timeout retry is the operator's; probe timeouts exit 1, not 75; a corrupt pidfile still raises a traceback; `lstart` timeout in Launch is silent; `drive` writes evidence to the attestations root if `git rev-parse` fails.
