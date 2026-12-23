+++
type = "task"
mode = "afk"
status = "closed"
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

- Before any signal, each pid is matched on all three: the command contains
  `pnpm dev --port 5199` (a full `node …/pnpm dev` line still matches), its
  working directory is `/private/tmp/cv-f289`,
  and its start date from `ps -o lstart=` falls on or about 2026-12-21
  (up 2 days on 2026-12-23). Record each pid's `lstart` value in the
  Resolution.
- Each matched pid is either stopped (TERM, then KILL if it persists), or
  shown to belong to a live session. A pid that fails the match is left
  alone and reported.
- The Resolution names, for each pid, which of the two it was and the source
  of the leak.

## Resolution

gist: both pnpm dev servers were dead leftovers of session da7ba798; TERM stopped them and their children

decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/glib-falcon-check-and-stop-two-stray-pnpm-dev-servers-in-cv.md

Checked on 2026-12-23. Both matched before any signal: command
`node /Users/fredericrous/.local/bin/pnpm dev --port 5199`, working directory
`/private/tmp/cv-f289`, parent pid 1.

| pid | `lstart` | which of the two | output |
|---|---|---|---|
| 85445 | `Sun Dec 20 11:40:10 2026` | the first `nohup` start | `/tmp/cv-dev.log` |
| 80625 | `Sun Dec 20 11:43:30 2026` | the restart after the `vite.config.ts` edit | `/tmp/cv-dev2.log` |

The start date is 2026-12-20, a day before the ticket's "about 2026-12-21".
It is consistent with "up 2 days" at filing (the ticket landed on 2026-12-23
at 11:24, under three days after either start), and the transcript's launch
times match both pids to the second.

**Source of the leak:** session `da7ba798-b724-4bbc-a4e4-5787c467d8f8` (run
from the `decisions` repository) started each server as
`(nohup pnpm dev --port 5199 > <log> 2>&1 &)`, so each was reparented to pid 1.
It then ran `pkill -f "react-router dev --port 5199"`. The processes' command
lines read `pnpm dev --port 5199` and
`node …/@react-router/dev/bin.js dev --port 5199`, which that pattern does not
match, so nothing was stopped. The session's last transcript entry is
2026-12-20T10:48:16Z, and no process or session file of it remains.

**Stopped:** TERM to each tree (the pnpm process, its react-router child and
that child's esbuild). No KILL was needed. A later `ps` listed neither pid and
no process naming `/private/tmp/cv-f289` or `port 5199`.
