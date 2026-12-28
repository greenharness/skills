# Full reviews: green PRs merge in turn

- backend: round 1 approve-with-changes (hook cost per write, owner id, bounded wait, who writes `held`, replay is a best case, observable Phase 3, names in the picture); round 2 approve-with-changes (a waiting poll stamps `held`; `leave` once on fallback); final body: approve.
- lang:python: round 1 approve-with-changes (lease and git contract, bounded wait, owner id, missing tests, injected clock); round 2 approve-with-changes (the same `held` stamp).
- lang:rust: round 1 approve-with-changes (both grh pins, upgrade grh before the install, the ignored tarball test); round 2 approve-with-changes (install `workflow` too).
- tui: round 1 approve-with-changes (tool timeout, exit 10, expired place, repair command, status rows); round 2 approve-with-changes (repository in the repair command, `ref busy`, the 30 minutes in the WAIT line).
- unix: round 1 approve-with-changes (remaining exits, exhausted retries, no prompts, timeouts, streams); round 2 approve.
- codex: approve-with-changes. High, both applied: detached land with renewals so the place outlives a long gate; the race between the last ancestry check and the merge stays until the server refuses an outdated head.
- Every finding of these rounds was accepted.
- Delta for Phase 1b (greengate): backend approve-with-changes, then approve on the final body (the grh pin finding rejected in part: that pin is two majors behind and only serves new machines); lang:rust approve-with-changes (`brew upgrade`); architect approve-with-changes (pin the pushed commit's shape; renaming the predicate rejected); po approve-with-changes (a dated recount with revert thresholds).
