---
status: done
branch: prog/follow-ups/t07-sweep-kills-live-jobs-in-worktree
repos: [skills]
ticket: skills:follow-ups/t07-sweep-kills-live-jobs-in-worktree
plan-id: p-01M9R56102R5K4MGA1J9T4D8WC
---
# Worktree sweep holds a worktree a live job runs in

## Review panel

👉 **Decide:** none — approve if holding a worktree for a non-leftover job under 24 h is the right trade.
📍 skills · 1 PR · next: the sweep change and tests. Panel: backend (sonnet-5-5).
**Changed by review:** idle shells excluded; reason names pid, name, age; real-job verification added.
**Verdicts:** 1 approve-with-changes; 2 carried (code-review reason wording, Actual line); words 226 → 322 (x1.42); remove 0, merge 0.

## Goal

A detached job (`nohup bash overnight.sh`, then `cargo`) whose cwd is a
swept worktree was stopped by the sweep (exit 143). `session_verdict` holds
only for a `claude` process; every other rooted process went to `stop_tree`.

## Change

- `parts/workflow/skills/worktree-sweep/sweep.py`: `session_verdict` also
  holds as `a live job runs here` when an unprotected process is rooted in
  the path, `classify_proc` says `process`, its name is not a known language
  server (`rust-analyzer`, `gopls`, `pyright*`, `tsserver`,
  `typescript-language-server`, matched on the name or any argument's basename), and it started under `JOB_HOLD_HOURS` (24)
  ago. A start time that cannot be parsed holds. The age cap keeps a
  forgotten dev server from pinning a worktree forever (the 2026-10-29 swap
  incident).
- The hold's reason starts with `a live` and names `pid name age`, so existing callers report HOLD. It covers any non-LSP process except an idle interactive shell (a shell with only flags, no script and no `-c`, and no child), which is stopped as before. Jobs older than 24 h are stopped; `SKILL.md` says so.
- `SKILL.md`: document the gate and how a long job keeps its worktree.
- `tests/test_sweep_live_job.py`: a `bash` → `cargo` tree is held; an
  orphaned `rust-analyzer` is not; a job older than the cap is not; an idle shell is not; one just under the cap and an unparsable start both hold; the reason names pid, name and age.
- relais follow-ups f108 (another repository) says the sweep gates on "no
  process inside"; with this change that holds for jobs under 24 h. The
  ticket Resolution records it.

## Verification

Input: `cd tests && python3 -m unittest test_sweep_live_job test_sweep_live_claim test_sweep_interrupted_remove test_sweep_loads test_sweep_procs test_sweep_content_on_base`. Expected: all pass. Actual: Ran 91 tests, OK.

Input: `test_real_process_is_held`, a real `sleep 30` with its cwd in a temp dir, `session_verdict` on the live process table. Expected: `a live job runs here`. Actual: passes (not skipped).

## Code review

Declared code review for skills: none — a small script change with its own tests.

<!-- panel: repos=skills reviewers=backend body-sha=2adc7b4533e2 -->

## Implementation review

- implementation-review (opus): approve-with-changes; fixed: node-run language servers, interactive shell flags, verification wording, SKILL.md restart note, dropped the vacuous kill check; 6 candidates fine. Delta: approve-with-changes, 3 low plan-wording findings fixed (`pyright src` under node counts as a language server: accepted).
