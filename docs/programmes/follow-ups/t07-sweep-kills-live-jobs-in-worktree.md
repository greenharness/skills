+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Should the worktree sweep hold a worktree a live job runs in

## Question

Filed 2026-12-13 from relais-modularise t25. A session ran an 8-hour
measurement script detached (`nohup bash overnight.sh`, its cwd a clean
detached worktree at an origin/main commit). At 03:38 the hourly sweep that
the relais tick starts removed the worktree and stopped the script (exit
143), mid-`cargo build`. The session itself sat in another directory.

`session_verdict` (`parts/workflow/skills/worktree-sweep/sweep.py`) holds a
worktree only when a process named `claude` has its cwd inside it. Every other
process rooted there goes to `stop_tree` after `git worktree remove`: the
cleanup meant for leftovers (an LSP server, a test browser) also hits work in
progress. relais follow-ups f108's Resolution says the sweep gates on "no
process inside", which the code does not do.

Should a process rooted in the worktree that is not a known leftover (class
`process` in `classify_proc`, not `lsp`, `browser` or `mcp`), and whose
ancestors do not include a dead session's, hold the worktree as `a live job
runs here`?

## Look at

- `sweep.py`: `session_verdict`, `rooted`, `classify_proc` and the removal
  path that calls `stop_tree` on `rooted_here`.
- What a leftover looks like after its session ended: a dev server or shell
  reparented to launchd. The rule must not keep those forever (the swap
  incident of 2026-10-29 in the comment above `GRACE_SECONDS`).
- relais follow-ups f108's Resolution line on the sweep's gates.

## Answer looks like

Either the sweep holds on a live non-leftover job, with a test that a
worktree with a `bash` → `cargo` tree in it is held and one with an orphaned
`rust-analyzer` is removed, and f108's line is corrected; or the sweep keeps
stopping them, and the Resolution says how a long job keeps its worktree
(today: an untracked file, which the content gate reads as edits).

## Resolution

gist: the sweep holds a worktree a non-leftover job runs in (`a live job runs here`), for up to 24 h.

`session_verdict` now holds when an unprotected process is rooted in the
worktree, class `process`, not a language server, not an idle interactive
shell, and younger than `JOB_HOLD_HOURS` (24). A `bash` → `cargo` tree is
held; an orphaned `rust-analyzer` or an idle shell is not, and a job older
than 24 h is stopped as a leftover, so a forgotten dev server cannot pin a
worktree (the 2026-10-29 swap incident). A job that must outlive 24 h keeps
its worktree by being restarted or by raising `JOB_HOLD_HOURS`. Tests:
`tests/test_sweep_live_job.py`; docs: `worktree-sweep/SKILL.md`. The line in
relais follow-ups f108's Resolution lives in the relais repository: it is
true for jobs under 24 h and should say so there (not edited from here).
