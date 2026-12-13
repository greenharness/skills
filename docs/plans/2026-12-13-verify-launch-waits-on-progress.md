---
status: approved
branch: prog/follow-ups/t05-verify-launch-no-fixed-deadline
repos: [skills]
ticket: skills:follow-ups/t05-verify-launch-no-fixed-deadline
---
# Generated verify Launch waits on progress, not a fixed deadline

## Goal

`create-verify-skill` tells a generated Launch to wait while the server
group keeps using CPU, not to fail at a fixed wall deadline. duro-app
measured a start as a fixed amount of CPU work (about 75 CPU-s cold), so
its wall time follows the load (30 s at load 9, 170 s at load 220); a fixed
120 s deadline missed every loaded cold start.

## Change

- `parts/workflow/skills/create-verify-skill/SKILL.md` Launch: replace the
  "deadline of 60 s or more" bullet with a progress wait: the signal (summed
  CPU of the server's process group), a floor (stalled when it gains under
  ~2 CPU-s in 30 s), a cap that leaves one more pass and the teardown under
  the 600 s Bash ceiling, and the tool timeout callers set (600000). A fixed
  deadline stays acceptable only when the app's start is not CPU-bound.
- `tests/test_create_verify_skill.py`: pin the new text.

## Verification

Input: `python3 -m unittest tests.test_create_verify_skill`. Expected: `test_launch_waits_on_progress` passes on HEAD (it needs the new text). Actual: 11 tests OK.
