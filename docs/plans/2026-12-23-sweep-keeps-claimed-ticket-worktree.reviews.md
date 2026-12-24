# Full reviews

- backend, round 1: approve-with-changes (51k, 69 s). Skipped claims fail open; cached failure; message prefix; test stubs. All applied.
- lang:python, round 1: approve-with-changes (40k, 48 s). `complete: true` required (rejected: `local_only` is normal); test stubs; failure cache (applied).
- backend, round 2: approve-with-changes (65k, 87 s). Carried: `partial.kind` unreachable/refused/failed gives UNKNOWN; name `resource.ticket.slug`/`id`.
- lang:python, round 2: approve-with-changes (56k, 37 s). Carried: match `skipped` entries whatever the `repo_key`.
- codex: approve-with-changes. High: stale `wt.branch` at `remove()` (applied). Carried: full-classify and fresh-read tests.
- backend, delta on the codex fix: approve-with-changes (22k, 17 s). Carried: reread after the prunable return, detached is a value, for every branch; tests for switched, detached and unreadable.
