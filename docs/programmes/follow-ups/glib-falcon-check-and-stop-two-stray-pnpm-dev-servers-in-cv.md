+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Check and stop two stray pnpm dev servers in cv-f289

## Question

Two `pnpm dev --port 5199` processes (pids 80625 and 85445) were seen on
2026-12-23 with parent pid 1, up 2 days, listening on no TCP port. They come
from session `da7ba798`. Their directory, `/private/tmp/cv-f289`, still
exists, so they were not part of deft-cairn's ticket. Decide whether each is
a dead leftover, and stop it if so. Pids are reused: check the start time
and command again before any signal.

## Look at

- `ps -axo pid,ppid,etime,command`, filtered for `pnpm dev --port 5199`: the
  two pids above, parent pid 1, at filing time.
- `ls /private/tmp/cv-f289`: the directory the processes run in.

## Answer looks like

- Each pid is either stopped (TERM, then KILL if it persists) after its
  start time and command match the seen values, or shown to belong to a live
  session.
- The Resolution names, for each pid, which of the two it was and the source
  of the leak.
