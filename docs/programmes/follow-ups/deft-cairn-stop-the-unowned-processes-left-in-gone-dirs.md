+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Stop the unowned processes left in gone dirs

## Question

Filed 2026-12-23 from t28's sweep audit. The sweep leaves a process running
when its directory is gone and its owner is unknown. Which of these are dead
leftovers, stopped by what, and which tool or test left them behind?

Seen still running on 2026-12-23, both with parent pid 1:

- pid 79041, up 8 days: `node … @react-router/serve … ./build/server/index.js`,
  directory `/private/tmp/tv-f34`.
- pid 84358, up 4 days: `/bin/sh …/tmp5czmd6m9/stubs/claude -p RETRO BODY…`,
  directory `tmp5czmd6m9/out` under the temporary directory.

The audit also listed two `greengate` processes under `/private/tmp/f565/`
(pids 24985, 73090); both had exited by the time of filing.

## Look at

- The `worktree-sweep` skill's `--procs` section.
- Check each pid's command and directory again before stopping it: pids are reused.

## Answer looks like

Each process stopped or shown to be in use, and the source of each leak named,
with a ticket in that repository's follow-ups map when its code needs a fix.

## Resolution

gist: both leftovers stopped on 2026-12-23; one came from a `pkill` pattern that matched nothing, one from a mutation run of a retro-weekly test whose cleanup was added the same day.

Both processes had parent pid 1 and a directory that no longer existed. Each
pid's start time and command were read again just before the signal.

- pid 79041, `@react-router/serve` in `/private/tmp/tv-f34`: listening on no
  socket. Stopped with TERM. Source: a greenrack ticket session (f34,
  `0458a593`) started it on 2026-12-14 with `nohup pnpm start` on port 3457,
  then ran `pkill -f react-router-serve` and
  `git worktree remove --force /tmp/tv-f34`. The pattern cannot match: the
  process's arguments say `@react-router/serve/bin.js`. It was an ad hoc
  command, so no repository's code holds it.
- pid 84358, the `claude` stub in `tmp5czmd6m9/out`: it ignored TERM and
  looped over `sleep 1`. Stopped with KILL. Source: a mutation check in this
  repository on 2026-12-18 (session `e9f33d55`), which removed `kill -9` from
  `tools/retro-weekly/retro-weekly` and ran
  `test_a_claude_that_ignores_term_is_killed`. The test's 60 s limit killed
  the script's shell, not the stub. Commit 2599473, the same day, added
  `kill_pidfile` cleanups to both TERM-ignoring tests. The stub loops are
  still unbounded, so a killed test runner, which runs no cleanup, would
  leave one again.

The two `greengate` processes (pids 24985, 73090) were already gone. After the
two stops, `sweep.py --procs` listed one other unowned process, a `greengate`
test (pid 892, under `/private/tmp/c9609.91439/`), which had exited by the
next look.
