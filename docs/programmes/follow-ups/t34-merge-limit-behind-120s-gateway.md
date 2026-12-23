+++
type = "grilling"
mode = "hitl"
status = "open"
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
