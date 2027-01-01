+++
type = "task"
mode = "afk"
status = "open"
blocked_by = ["minor-chime"]
repos = ["skills"]
+++
# Re-run browser-check login branch with 132 text

## Question

Filed 2027-01-01 from the leftovers of decisions follow-ups f512 (decisions
PR #1321). f512 ran the pre-#132 installed agent on
`https://github.com/settings/profile`. Its `hand-off:` line matched #132's
literal, and its `not checked:` line began with
`login required (https://github.com/settings/profile)`. The line did not
carry #132's tail `; run chrome-pilot with this brief, relay its
not-connected or login-needed line to the person`. With #132's text
installed (minor-chime), does the real run emit both lines as #132 writes
them? Is that tail a verbatim literal, or an instruction to the caller?

## Look at

- `parts/workflow/agents/browser-check.md` (the report template and the
  login branch), and the plan `docs/plans/2026-12-21-browser-check-login-handoff-review.md`.
- f512's Resolution in decisions
  `docs/programmes/follow-ups/f512-skills-browser-check-login-branch-real-run.md`,
  which holds the earlier report.

## Answer looks like

- A `browser-check` run on a login-gated page with the refreshed agent,
  its report block quoted.
- A decision on whether the relay tail is a literal
  (`decided-by: agent (ADR-0080)`). If it is a literal and the run drops it,
  fix the agent text or its template, and add a test that fails first.
