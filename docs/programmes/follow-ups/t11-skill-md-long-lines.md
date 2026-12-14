+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Should the two long lines in create-verify-skill's SKILL.md be wrapped

## Question

Filed from t05's final answer (PR #87, session e7f32e51). The implementation review
of `create-verify-skill` flagged two long lines in `SKILL.md` that were left unwrapped
on purpose, because the Launch text was being changed at the time. Should they be
wrapped to the file's line width now that t05 has closed?

## Look at

- `parts/workflow/skills/create-verify-skill/SKILL.md`: the Launch section, where the
  stall and capped-wait text now lives.
- The repository's line-length convention for skill prose (greenharness-skills' lint
  or formatter config, if any).

## Answer looks like

Both lines are wrapped to the file's width with no change in wording, the SKILL.md
tests still pass, and the generated text is unchanged.

## Resolution

gist: wrapped the one wrappable long line in create-verify-skill's SKILL.md (Launch, 105 columns, same words); line 3 is the front-matter description and stays one line

The other long line is the single-line YAML `description`; wrapping it would need a folded scalar and change the parsed text, so it stays. Tests (`tests.test_create_verify_skill`) pass; no other file carries the text.
