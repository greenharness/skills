+++
type = "task"
mode = "afk"
status = "open"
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
