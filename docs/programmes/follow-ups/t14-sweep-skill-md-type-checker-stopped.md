+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Does worktree-sweep's SKILL.md say a type-checker run is stopped

## Question

Filed 2026-12-14 from t07's Resolution (PR #93, merged `1c7f28e`). The sweep
now holds a worktree a live job runs in, unless the process is a language
server, an idle interactive shell, or older than `JOB_HOLD_HOURS` (24). A
one-off `pyright src` run under `node` matches the language-server test, so
the sweep stops it instead of holding the worktree. The reviewer flagged this
and the change was accepted, but `worktree-sweep/SKILL.md` does not say so.

Should the SKILL.md name this case, or should the classifier hold a one-off
type-checker run that is not a language server?

## Look at

- `parts/workflow/skills/worktree-sweep/sweep.py`: `classify_proc` and the
  language-server test that matches `node …/tsserver.js` and
  `pyright-langserver`.
- `parts/workflow/skills/worktree-sweep/SKILL.md`: the paragraph on the live
  job hold.
- `tests/test_sweep_live_job.py`: the existing cases, to add the `pyright`
  one-off case beside them.

## Answer looks like

Either SKILL.md states that a one-off type-checker run under `node` is
stopped as a language server, with a test that pins it, or `classify_proc`
holds such a run with a test that a `pyright src` under `node` is held. The
Resolution says which.
