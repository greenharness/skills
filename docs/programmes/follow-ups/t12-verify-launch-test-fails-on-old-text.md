+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Does test_launch_waits_on_progress fail on the pre-PR text

## Question

Filed from t05's final answer (PR #87, session e7f32e51). `test_launch_waits_on_progress`
in `tests/test_create_verify_skill.py` pins the new Launch text, and the plan's Verification
entry says it passes on HEAD. Nobody ran it against the old text to confirm it fails there.
The implementation review suggested recording that check, and the session did not follow
the suggestion. Does the test actually catch a regression to the fixed-deadline text?

## Look at

- `tests/test_create_verify_skill.py`: `test_launch_waits_on_progress` and what it asserts.
- The commit before PR #87's merge (6e46a42^1, i.e. db6a1ee) for the old
  `create-verify-skill/SKILL.md` Launch text.

## Answer looks like

Run the test against the pre-PR `SKILL.md` text and record the result in the ticket's
Resolution. If it passes there, tighten the assertion so it fails on the old text, and
pin that with the test. Either way the Resolution says which.

## Resolution

gist: `test_launch_waits_on_progress` already fails on the pre-PR text, so no assertion needed tightening.

Checked against `parts/workflow/skills/create-verify-skill/SKILL.md` at 6e46a42^1 (the file lives under `parts/workflow/skills/`, not at the repo root; whitespace normalised as the test does). None of the four needles is present there, so each of the four `assertIn` subtests fails on the old text:

- `wait on progress, not a fixed wall deadline`: absent
- ``fail as `stalled` when it gains under 2 CPU-s in 30 s``: absent
- `cap the wait below the Bash tool's 600 s ceiling`: absent
- `` `timeout` at 600000``: absent

Ran it: `git show 6e46a42^1:parts/workflow/skills/create-verify-skill/SKILL.md` written over the file, then `python3 -m unittest tests.test_create_verify_skill.Generator.test_launch_waits_on_progress`: `FAILED (failures=4)`, one per needle. The file was restored afterwards.

No code changed. No follow-ups.
