# Full reviews: weekly retro tool

Round 1 (sonnet): backend, lang:python, platform, tui, unix, all approve-with-changes.
Accepted: release Check step glob (blocking), exec-bit assertion, rollback,
claude exit code captured before is_error, atomic report write and exit 1,
signal traps, RETRO_DIR in the plist, `--help`, no "No session flagged" beside a gap,
`sh -n`/`-x` in check.sh, `partial` status, more tests.
Rejected as scope for a port: stderr progress and --quiet, notification gap counts,
RETRO_TIMEOUT (no timeout(1) on macOS), `last_report` in status, merging the phases.

Round 2: backend, lang:python, tui, unix approve-with-changes; platform approve.
Carried into implementation (plan wording, no behaviour change): the Picture and
Goal wording on unpublished reads; a Tests list and real-launchctl install check
in Verification; stream split and message shapes; `status` exit codes and reason;
HUP exit 129; launchd log path.
