---
status: done
branch: prog/follow-ups/t18-verify-launch-under-host-load
repos: [skills]
ticket: skills:follow-ups/t18-verify-launch-under-host-load
plan-id: p-01MA5W9P07KD85RH0W8PTDB67R
---
# Verify reports host overload as its own blocker

## Review panel

- 👉 **Decide:** none — approve if a timing failure on a host at 30 or more load per CPU should be a blocker, not a repair.
- 📍 skills · 1 PR · next: land the plan. Panel: backend (sonnet-5-5), codex.
- **Changed by review:** exit 75 only after a clean teardown, stdout kept; provisional threshold with its arithmetic; a third overloaded verdict goes to the person.
- **Verdicts:** 1 approve-with-changes, codex approve-with-changes; 6 carried; words 535 → 691 (×1.29, exempt: contract fix); remove 0, merge 0.
- 📄 Full reviews: [2026-12-19-verify-host-overload-verdict.reviews.md](2026-12-19-verify-host-overload-verdict.reviews.md)

## Picture

```
Launch or Drive fails (stall, cap, deadline, toolchain timeout)
        |
        v
  load1 / CPUs >= 30 ? --yes--> teardown; fail: overloaded (exit 75)
        |                          |
        no                         v
        |                 F2: blocker report, not a repair;
        v                 no push, run F2 again once load falls;
                 a third in a row goes to the person
  fail: <plain> (load printed)
        |
        v
  F2: a failure, repaired under the budget
```

A failed Launch or Drive splits on the host's load per CPU: overload
becomes its own blocker verdict, anything else stays a plain failure.

## Goal

A generated verify skill tells host overload apart from a failure, and
`worktree-task` F2 treats it as a blocker, not a failed check.

Both failed F2 runs of the pilot measure (follow-ups t01) came from host
load: sre-agent t41 (load 480 to 720) and duro-app t45 (load 690 to 840,
after duro-app #173 made Launch wait on CPU progress). The t45 log answers
the ticket's either/or: the progress signal was not wrong. Vite's SSR module
runner has a fixed 60 s wall deadline per module fetch
(`transport.timeout ?? 6e4` in `vite/dist/node/module-runner.js`, a
timeout the app cannot set), and the log holds 91 `transport invoke timed
out after 60000ms` lines at one instant; `/health/ready` then answered 500
and the server went idle, which the launcher rightly read as a stall. t41
failed the same way in Drive, on its own 60 s journey timeout. No Launch
rule can wait out a deadline inside the app's toolchain, so the answer is
the verdict, not a longer wait.

## Change

1. `parts/workflow/skills/create-verify-skill/SKILL.md`, Launch: a new
   bullet. When Launch or a Drive step fails (a stall, the cap, a missed
   deadline, a toolchain timeout in the log), read the 1-minute load per
   logical CPU, `os.getloadavg()[0] / os.cpu_count()`, at that moment. At
   30 or more, report `fail: overloaded: load <l> on <n> CPUs` and exit 75
   instead of the plain failure; below it, the plain failure as today. A
   pass under load stays a pass. F2 detects the verdict by exit code 75 and the
   `fail: overloaded:` line prefix. Where `os.getloadavg` is unavailable the
   launcher prints `load unknown` and reports a plain failure. Every `fail:`
   line prints the load and the CPU count, so a later measure can recalibrate. The bracket that sets 30 (provisional):
   passes at about 18 per CPU (220 on 12 CPUs), failures at 40 to 70 per CPU
   (480 to 840 on 12 CPUs); no passing sample exists between 18 and 40, so the
   printed load lines recalibrate it. The
   text names a server's own wall-clock timeouts as the reason no wait can
   fix it. Update Launch's existing exit-code paragraph in the same change:
   sample load when the failure occurs, complete the existing teardown,
   then emit the overload verdict on stderr and exit 75 only if teardown
   succeeded. Preserve signal exits (`128 + signum`) and exit 1 for cleanup
   failures or surviving processes. Launch stdout remains the pidfile path
   alone. Pin this precedence and output contract in the text tests.
2. `parts/workflow/skills/worktree-task/SKILL.md`, F2 budget: an
   `overloaded` verdict is a blocker report like missing infrastructure,
   not a repair and not counted against the budget; do not push, and run F2
   again once the load falls. A third `overloaded` verdict in a row is
   escalated to the person as a failure, not waited out again.
3. `tests/test_create_verify_skill.py`: pin both texts, run red on the old
   text first (t12's lesson).

## Non-goals

- No change to duro-app's or sre-agent's generated launchers here: each
  adopts the verdict in its own repository (a follow-up).
- No patch of vite's runner timeout.
- The Launch and Drive text is guidance for generated verify skills; no
  launcher code in this repository changes.

## Implementation review

- implementation-review (opus) round 1: approve-with-changes; Drive pointer and scoped `fail:` line fixed; Verification and Picture fixed here (26k, 43 s).
- Delta: approve-with-changes; all resolved here; deliberate: wording, after the Delta (one long reflowed Launch line) (19k, 22 s).

## Code review

- skills: none — markdown and a test of its text

## Verification

- Input: `python3 -m unittest tests.test_create_verify_skill` with the new
  tests and the SKILL texts of `c84bdde`. The tests pin: exit 75 and
  `fail: overloaded:` on stderr only after a clean teardown, `128 + signum`
  kept, stdout the pidfile path alone, timing failures only, the load on
  every Launch and Drive `fail:` line and on a ready Launch, `load unknown`,
  the Drive pointer, and in F2 the blocker outside the budget with a third
  in a row going to the person. Expected: the new tests fail. Actual: 13
  tests ran, FAILED (failures=16), every failure a new needle.
- Input: the same with the new texts. Expected: all tests pass. Actual: 13
  tests ran, OK.

<!-- panel: repos=skills adds= reviewers=backend body-sha=5ca5ff750858 -->
