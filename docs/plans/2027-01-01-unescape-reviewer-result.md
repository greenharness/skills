---
status: active
branch: prog/follow-ups/f510-skills-unescape-reviewer-result-before-patch
repos: [skills]
ticket: decisions:follow-ups/f510-skills-unescape-reviewer-result-before-patch
plan-id: p-01MB76HR9YCKEZ4BDDR9QZCDD5
---
# Unescape a reviewer's result before copying it into a plan or patch

## Review panel
👉 **Decide:** none — approve if two skill sentences and a pin test close f510.
**Changed by review:** Codex patch marked raw; stdin-patch stopgap for plan-apply --accept; whole suite.
📍 skills · 296 words · next: Phase 1: land the skill sentences and the test. Panel: architect, backend, po (sonnet-5-6).
**Verdicts:** 3 approve; 0 carried; words 204 → 296 (×1.45).

## Picture

```
reviewer <result> --harness escapes--> <task-notification>
   --session copies--> plan / patch   (skill step: unescape first)
```

The skills gain one step between notification and copy.

## Goal

The Claude Code harness HTML-escapes a background reviewer's `<result>` in the
`<task-notification>` (f319). A session that copies text from it into a plan or
a patch copies `&lt;`, `&gt;`, `&amp;` too. Two skills tell a session to do
that copy: `plan-review` (a `patch` object for `plan-apply`, including the
merged pair; the Codex patch comes from a file and is already raw) and `worktree-task` F4b (a finding quoted into a fix).
Each names the unescape step: `&lt;` to `<`, `&gt;` to `>`, `&amp;` to `&`, in
that order, `&amp;` last. No harness change.

## Phases

### Phase 1: the step and its test

1. `parts/workflow/skills/plan-review/SKILL.md`: one paragraph after the `plan-apply` remainder list,
   and a clause in step 6.6 saying the Codex patch is already raw.
2. `parts/workflow/skills/worktree-task/SKILL.md` F4b step 5: one sentence on findings copied into a fix.
3. `tests/test_unescape_reviewer_result.py` pins the sentence in both skills.

## Non-goals

No harness change; the fleet does not own it. No greenbelay change: `plan-apply --accept` reads a background reviewer's escaped notification itself, with no session copying, so it needs its own unescape in greenbelay's `notifications()`. That is filed as a leftover, and the skill text tells the session to pass an unescaped `patch` object meanwhile.

The PR body records a search of `parts/**/SKILL.md`: only `plan-review` and `worktree-task` copy a reviewer's result.

## Code review
- skills: none — markdown and a test only

## Verification

`python3 -m unittest tests.test_unescape_reviewer_result` fails 2 on origin/main's skill files and passes 2 on the branch; `python3 -m unittest discover -s tests` passes.

## Full reviews (reference)

Round 1: architect, backend, po approve-with-changes (plan-apply --accept reads the escaped notification: filed as a leftover; Codex patch is raw; whole suite). Round 2: all approve. Codex: not installed.

<!-- panel: repos=skills adds= reviewers=architect,backend,po body-sha=10c94dc3fde4 -->
