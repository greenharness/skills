---
status: active
branch: prog/follow-ups/f54-browser-check-logged-in-view
repos: [skills]
adrs: []
ticket: decisions:follow-ups/f54-browser-check-logged-in-view
---
# browser-check hands a logged-in route to chrome-pilot

## Goal

`browser-check` runs headless and isolated, so a route behind a login is
checked by nobody: the agent says "not checked" and stops. It names a
hand-off instead.

## Decision

- No per-app test profile: chrome-devtools is launched `--headless --isolated`
  for every app, and a test password in a brief is a secret in a transcript.
- A brief that needs a login, or a reported bug seen only logged in, gets
  `not checked: login required` plus a `hand-off:` line. The caller runs the
  `chrome-pilot` agent (the person's own Chrome through chrome-live) with the
  same brief, and says so to the person when that Chrome is not running.
- browser-check never types credentials, never reads the person's profile.

## Change

`parts/workflow/agents/browser-check.md`: replace the isolated-browser
paragraph, add the `hand-off:` line to the report block.

## Verification

`./check.sh` (or the repository's check) passes; the agent file reads
consistently.
