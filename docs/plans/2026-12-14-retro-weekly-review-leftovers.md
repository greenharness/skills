---
status: done
branch: prog/follow-ups/f222-retro-weekly-review-leftovers
repos: [skills, decisions]
ticket: decisions:follow-ups/f222-retro-weekly-review-leftovers
plan-id: p-01M9SNQC3QSH4KNETBTCFY1Y5J
---
# Close the low review findings on retro-weekly

## Review panel

👉 **Decide:** none — approve if four low findings, each with a test, close the ticket.
📍 skills · 1 phase · next: Phase 1. Panel: backend, lang:python (sonnet).
**Changed by review:** watchdog reaps its own sleep and claude's children; timeout read from a marker; jq count bounded to names.
**Verdicts:** round 2: 2 approve-with-changes; 4 carried into implementation; words 552 → 738 (×1.34, the growth is the two high watchdog fixes); remove 0, merge 0.

## Picture

```
claude -p, one session
  |-- allowlist: Read Grep Glob jq grep head wc, greenbelay mine
  |     (sort and uniq gone: both can write a file)
  |-- watchdog: killed after RETRO_SESSION_TIMEOUT s
  |     -> "Failed: timed out after N s"
  `-- exit != 0, is_error or timeout -> failed += 1
notify: "N candidates in DATE.md; F session(s) failed" (only F > 0)
README and --help: RETRO_MAX_BYTES, RETRO_SESSION_TIMEOUT
```

The headless review keeps its read-only tools, gets a time limit per
session, counts its failures into the notification, and its two size and
time knobs are documented.

## Goal

The four low findings carried from the scheduled-retro review, each fixed
with a test where one can fail:

1. **`sort -o` writes files.** `Bash(sort:*)` lets the headless model run
   `sort -o <path>`; `Bash(uniq:*)` has the same hole (`uniq in out` writes
   `out`). A prefix rule cannot exclude a flag that may sit anywhere in the
   arguments (`sort -rno f`, `sort -k1 -o f`), so both leave the allowlist.
   The retro skill's one `sort | uniq -c | sort -rn` filter becomes one `jq`
   (`jq -n '[inputs|…name]'` then `group_by` + `length`, sorted by count; it slurps names only; its runtime and memory were measured by hand on a 164 MB transcript, which is over `RETRO_MAX_BYTES` (100 MB), so the tool would skip such a file and the number bounds the filter's cost rather than a run the tool makes; see Actual), so the headless run still has
   every filter the skill names.
2. **No per-session timeout.** A `claude -p` that hangs holds the Monday job
   forever. A watchdog subshell, started with fd 3 and its output closed,
   runs `sleep "$RETRO_SESSION_TIMEOUT"` in the background and waits on it,
   with a TERM trap that kills that `sleep` (default 1200 s; a value that is
   not a positive integer falls back to 1200). When the `sleep` ends it
   checks `kill -0` on claude, writes a marker, kills claude's children
   (`pkill -P`), then claude. The parent, after `wait`, stops the watchdog
   (kill and wait) and counts a timeout only when the marker exists and
   claude's exit is non-zero; the section reads `Failed: timed out after N s`.
   `stop_claude` also stops the watchdog on exit or a signal, so no watchdog
   `sleep` outlives the run, and stops claude with TERM, then KILL after 5 s. A TERM to the job itself is not a timeout and is
   not counted. Grandchildren of claude past its direct children are not
   reaped: accepted.
3. **The notification has no failure count.** A session whose run failed
   (non-zero exit, `is_error`, or timeout, the last read from the marker file, not from the exit status) is counted: `failed=0` before the loop, incremented in the failure branch only; the notification
   reads `N candidates in DATE.md; F session(s) failed` when F > 0 and is
   unchanged otherwise.
4. **`RETRO_MAX_BYTES` is undocumented.** The README's retro paragraph and
   `--help`'s `variables:` line name `RETRO_MAX_BYTES` (default 100 MB) and
   `RETRO_SESSION_TIMEOUT` (default 1200 s).

## Non-goals

No change to the budget, model, session count or the report's sections.
No flag-level deny rules for `sort` (they cannot be made complete).

## Code review

- skills: backend, lang:python, unix (unix added: a POSIX sh watchdog and signals)

## Phases

- [x] Phase 1 — `tools/retro-weekly/retro-weekly`: allowlist, watchdog,
  failure count in `notify`, help text; `parts/workflow/skills/retro/SKILL.md`:
  the jq count filter; `README.md`: the two variables;
  `tests/test_retro_weekly.py`: tests below. Close the ticket in decisions
  `docs/programmes/follow-ups/f222-retro-weekly-review-leftovers.md`.

## Verification

Tests added (each fails before the change):

- the `--allowedTools` value `claude` receives names neither `sort` nor
  `uniq` (the stub records its arguments);
- a `claude` stub that sleeps 30 s with `RETRO_SESSION_TIMEOUT=1`: the run
  exits 0 in under 15 s, the section reads `Failed: timed out after 1 s`,
  and the watchdog's `sleep` (a `sleep` stub on the test PATH records its pid) is recorded (its death is asserted by the fast-exit test below, since a `sleep 1` ends itself); the claude stub uses `exec sleep 31` so its own sleep is not confused with it;
- a `claude` stub that exits once the watchdog's `sleep` pid is recorded (polled up to 50 × 0.1 s with the real `sleep`), with `RETRO_SESSION_TIMEOUT=60`: the run ends in under 10 s and every recorded `sleep` pid is dead;
- an `osascript` stub records its arguments: with one failed session the
  notification carries `1 session(s) failed`; with none it carries no
  `failed`; two sessions, one exit 0 with `is_error` and one timed out,
  give `2 session(s) failed`;
- a non-numeric or zero `RETRO_SESSION_TIMEOUT` is not taken as given: a hung run is still alive after 2 s (the tests show that lower bound, not the 1200 itself);
- `--help` and README name `RETRO_MAX_BYTES` and `RETRO_SESSION_TIMEOUT`;
- no fenced block in the retro skill matches `\b(sort|uniq)\b`, and each command's first word is in the script's own `tools=` list; the new jq count
  filter is run by hand on a fixture and its output recorded under Actual.

Input: `python3 -m unittest -v tests.test_retro_weekly` and
`scripts/check.sh`. Expected: all pass (43 + new tests).

Actual: `python3 -m unittest tests.test_retro_weekly`: 55 tests OK (43 plus
12 new). `scripts/check.sh`: exit 0, 265 tests OK. The count filter test
(`test_the_skill_count_filter_counts_tool_names`) passes on the skill's own
block. Each new test was written to fail before its change; the four
review findings each map to a test above.

jq count filter, measured by hand (not by a test): on a 164 MB transcript,
4.8 s and 9.4 MB peak RSS, the same counts as the old `sort | uniq -c |
sort -rn` pipe (5.3 s). The transcript path, the counts and the timing
command were not kept in this plan, so these three numbers cannot be
reproduced from it. The filter's output on the test fixture (Read, Bash,
Bash, Bash, Read, Grep) is `3 Bash`, `2 Read`, `1 Grep`, which
`test_the_skill_count_filter_counts_tool_names` asserts. The 164 MB file is
over `RETRO_MAX_BYTES` (100 MB): the tool would skip such a transcript with
`Skipped: over the 104857600-byte limit.` and never run the filter on it, so
the measurement shows the filter's cost, not a case the tool reads. The
script's own comment cites a 61 MB transcript (read by jq windows, under $1);
that is the size the tool is meant to read, and no jq-filter timing exists
for it.

Round 3 (this follow-up of the review): added
`test_a_fast_claude_exit_reaps_the_watchdogs_long_sleep` (timeout 60, claude
stub exits once the watchdog's sleep pid is recorded, pid-recording `sleep` stub; run under 10 s, every
recorded sleep pid dead within 3 s). It went red when `stop_watchdog`'s
kill and wait were replaced by `:` ("sleep N outlived the run") and green
after the restore. The earlier hung-session test's sleep assertion cannot
fail on its own (`sleep 1` ends itself), so this is the test that covers it.
After round 3: `python3 -m unittest tests.test_retro_weekly` 56 tests OK;
`scripts/check.sh` exit 0, 266 tests OK.

Round 4 (review of the tree, backend, python, unix): the skill's count filter
now reads with `jq -R` and `try fromjson catch empty`, so a half-written line
drops out (the fixture has one; the test fails on the old filter). Hung-session
test uses the real `sleep` in claude's stub; one `record_sleeps()` helper
kills recorded pids on cleanup; one `assert_gone()` helper; `time.monotonic()`;
`shlex.quote` for stub paths; the is_error/timeout test now asserts under 15 s
and `Failed: timed out after 1 s`. New: `test_a_claude_that_ignores_term_is_killed`
(red without the KILL: the run hangs), and the unknown-command error names the
command (test red without it). The watchdog comment says "almost always".
Red checks: old filter, no kill on expiry (hung-session and is_error tests).
After round 4: 57 tests OK; `scripts/check.sh` exit 0, 273 tests OK.
Round 5 (review findings): `kill -9` is guarded by `kill -0` (pid reuse);
`stop_claude` is bounded like the watchdog and clears `claude_pid`; new test
that a TERM-ignoring claude does not block exit on SIGTERM; test cleanups
(recorded pids, process groups, FIFO open with a timeout, polled assert_gone,
monotonic clock, 2 s sleeps); the skill's other three filters read with
`jq -R` and `try fromjson catch empty`, skipped lines are not counted, and a
test feeds each a truncated last line.
Round 5 result: `python3 -m unittest tests.test_retro_weekly` OK (59 tests); `scripts/check.sh` exit 0.
Round 6 (last lows): the watchdog clears `sleeper` after its wait (pid reuse); `RETRO_MAX_BYTES` falls back to the default when not a number; the header says exit 0 means the report was written even when sessions failed; the ignore-TERM test checks the pid is gone. Result: `python3 -m unittest tests.test_retro_weekly` OK (59 tests), `scripts/check.sh` exit 0; the `RETRO_MAX_BYTES` fallback has no test of its own.
Renamed `test_the_timeout_fallback_is_1200` to
`test_the_timeout_fallback_is_not_1_5_seconds`, which is what it checks. Moved
the sort/uniq comment in the script above the `tools=` line.

## Implementation review

- Round 1, opus: approve-with-changes. Fixed: trap set before the watchdog sleep; invalid-timeout test per value; fallback cleanup; forked-child exit and elapsed assertions; pid guard; placeholder names.
- Round 1, backend, lang:python, unix (sonnet): approve-with-changes; findings as above, with the same fixes.
- Delta: backend and unix approve; implementation-review and lang:python approve-with-changes on the placeholder name, fixed in the last commit.
- Revised in round 4: the watchdog now escalates to KILL 5 s after its TERM (a claude that ignores TERM no longer blocks `wait` and the Monday job). The earlier reason, that the plan specifies TERM, was scope, not a constraint, and the plan's own aim is that a hung run never holds the job forever. Round 5 closed the residual: `stop_claude` now does the same (pkill, TERM, 5 s poll, guarded KILL). The grandchildren past claude's direct children stay accepted.
- Kept as deliberate: `pkill` is the plan's named mechanism; no stderr line on timeout, since the section reads `Failed: timed out after N s`.
- Tokens and seconds: not recorded per seat.

## Full reviews (reference)

**Round 1.** backend (sonnet, 20k, 24 s): approve-with-changes. 1 high
watchdog orphans its sleep and claude's children (accepted); 2 medium jq
slurp unbounded (accepted); 3 medium failure-count definition (accepted);
4 low fd 3 inherited (accepted); 5 low two-failure notify test (accepted);
6 low sync the installed SKILL.md (rejected: the installed copy comes from
the released part). lang:python (sonnet, 21k, 25 s): approve-with-changes.
1 high watchdog sleep left behind; 2 high PID-reuse race, marker plus
non-zero exit; 3 medium sleep-stub pid test; 4 medium is_error counted;
5 low no sort/uniq in skill blocks; 6 low timeout validation (all accepted).

**Round 2.** backend (sonnet, 18k, 18 s): approve-with-changes, round 1
resolved. Carried into implementation: medium, the Code review section
needs a `decisions` line (ticket doc only, no profile); low, a test for the
`pkill -P` path with a forked child. lang:python (sonnet, 16k, 9 s):
approve-with-changes, round 1 resolved. Carried: low, pin the fallback to
1200 for non-numeric, zero, negative and `1.5`; low, a unit test runs the
skill's jq count filter on a fixture.

<!-- panel: repos=skills reviewers=backend,lang:python body-sha=9e3ae2c938e0 -->
