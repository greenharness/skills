---
status: active
branch: prog/follow-ups/f323-skills-browser-check-login-change-review
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f323-skills-browser-check-login-change-review
---
# Review of skills#79: browser-check login hand-off

## Goal

skills#79 merged with no panel or implementation review. Review it and fix
what the review finds.

## Non-goals

- Changing greenbelay's `push-browser-check` gate (filed separately).

## Code review

none (one agent-text file)

## Findings and fixes

1. Wording drift: the prose says the `hand-off:` line is `chrome-pilot with
   this brief`, the block says `chrome-pilot with this brief (login required)`.
   Fix: one literal in both.
2. Contradiction: the login rule says a login route "cannot be checked here",
   but the claude-in-chrome fallback runs in the person's own logged-in
   Chrome. Fix: the rule applies to an isolated profile only.
3. The caller gets no instruction for chrome-pilot's own replies
   (`login needed: <site>`, `not connected: ...`). Fix: name them in the
   hand-off paragraph so the caller tells the person.
4. Ruled out: hand-off names `chrome-pilot` while its definition lives in
   user-level agents; the name matches and the brief is passed verbatim.
5. Out of this change: a login-page report has `browser:` and `url:` lines, so
   greenbelay's gate counts it as a check (filed as a leftover).

## Verification

`scripts/check.sh` exits 0 (26 checks passed, incl. the parts/ scan). Grep `chrome-pilot with this brief` in
browser-check.md: the `hand-off:` literal appears identically in the prose and
the block; grep `isolated profile`: the login rule is scoped to it.

Review round 1 (implementation-review) added: the relay instruction rides the
report's `not checked:` line, where the caller reads it, not only the agent
body; and a Claude-in-Chrome login page reports `hand-off: none`.
