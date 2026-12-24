+++
type = "grilling"
mode = "hitl"
status = "closed"
blocked_by = []
repos = ["greengate"]
+++
# Merge limit on a Forgejo behind the 120 s gateway

## Question

greengate PR #842 gave a Forgejo merge its own 300 s `--max-time`
(`forgejo_merge_argv`) and a 305 s process deadline. The homelab gateway cuts
`/api/v1` requests at 120 s (`apps/forgejo/httproute.yaml` in the homelab
repository), so on that forge a merge gets 120 s and the 300 s limit does not
apply. The longer limit has also never been run against a real slow merge.

Which should greengate do for a forge behind the 120 s gateway?

- a. Raise the gateway's `/api/v1` timeout for the merge route, then run a
  real slow merge on that forge to confirm it.
- b. Keep 300 s, accept 120 s as the ceiling on the homelab forge, and rely on
  the `rerun:` path for checks that turn green late. Recommended: no
  infrastructure change, and reversible.

Why not a? It changes the homelab gateway, a shared resource, for a merge
that has not been seen to time out there.

## Resolution

gist: greengate keeps its 300 s Forgejo merge limit; the homelab gateway stays at 120 s, which is the ceiling on that forge (option b).

decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/t34-merge-limit-behind-120s-gateway.md.

- No code or gateway change. The `/api/v1` rule in the homelab repository (`kubernetes/homelab/apps/forgejo/httproute.yaml`) keeps `request: 120s`. Its comment records a median merge of 11.9 s, a tenth of that limit.
- A correction to option b's wording: `rerun:` (exit 75) covers checks that turn green late, not a merge cut at 120 s. A 504 reads as an unknown outcome in `classify_merge_failure`, so `greengate ship` reads the pull request back: merged at the judged head is exit 0; still open is exit 13, and the merge request is not repeated in that call.
- Accepted and not verified: no slow merge was run. Whether Forgejo finishes or aborts a merge the gateway cuts at 120 s is not known (the route comment saw merges finish after a gateway timeout; t24's test forge saw one aborted when the client hung up, and the pull request then answered 405).
- Reopen when a `greengate ship` on the homelab forge ends exit 13 after a 504.
- As of 2026-12-23 the newest tag, greengate v6.24.0, does not contain PR #842.
