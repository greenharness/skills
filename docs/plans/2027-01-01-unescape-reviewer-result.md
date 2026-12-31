---
status: active
branch: prog/follow-ups/f510-skills-unescape-reviewer-result-before-patch
repos: [skills]
ticket: decisions:follow-ups/f510-skills-unescape-reviewer-result-before-patch
---
# Unescape a reviewer's result before copying it into a plan or patch

## Goal

The Claude Code harness HTML-escapes a background reviewer's `<result>` in the
`<task-notification>` (f319). A session that copies text from it into a plan or
a patch copies `&lt;`, `&gt;`, `&amp;` too. Two skills tell a session to do
that copy: `plan-review` (a `patch` object for `plan-apply`, the Codex patch
and the merged pair) and `worktree-task` F4b (a finding quoted into a fix).
Each names the unescape step: `&lt;` to `<`, `&gt;` to `>`, `&amp;` to `&`, in
that order, `&amp;` last. No harness change.

## Steps

1. `plan-review/SKILL.md`: one paragraph after the `plan-apply` remainder list,
   and a clause in step 6.6 (Codex patch).
2. `worktree-task/SKILL.md` F4b step 5: one sentence on findings copied into a fix.
3. `tests/test_unescape_reviewer_result.py` pins the sentence in both skills.

## Verification

`python3 -m unittest tests.test_unescape_reviewer_result` passes.
