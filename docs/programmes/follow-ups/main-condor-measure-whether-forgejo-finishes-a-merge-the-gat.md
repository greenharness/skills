+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Measure whether Forgejo finishes a merge the gateway cuts

## Question

t34 chose option b: greengate keeps its 300 s Forgejo merge limit, and 120 s
is the ceiling on the homelab forge. Not verified: whether Forgejo finishes or
aborts a merge that the homelab gateway cuts at 120 s. Answer it from the
records first. Do not create a slow merge on the homelab forge without a
reviewed plan. t34's Resolution reopens only if a `greengate ship` there ends
with exit 13 after a 504.

## Look at

- greengate `crates/greengate-runtime/src/forge.rs`: `classify_merge_failure`
  and `forgejo_merge_argv`.
- The t24 ticket's Resolution: the test forge's aborted merge and its 405.
- homelab `kubernetes/homelab/apps/forgejo/httproute.yaml`: the comment on
  merges that finished after a gateway timeout.

## Answer looks like

A Resolution that says whether a merge the client abandoned at 120 s finished
on Forgejo, with the evidence cited (a test-forge run or a recorded result).
If no record settles it, it says so and names the one command that would.

## Resolution

gist: it depends on where the merge is at the cut: before the base ref moves Forgejo aborts it, after it the merge stays; 120 s behind the gateway behaves like a client hang-up.

The records did not settle it: the homelab comment saw merges finish after a 504 (cut at 15 s), t24's test forge saw one aborted (cut at 30 s), and neither says which step was running. A test-forge run on 2026-12-23 does. Nothing was run on the homelab forge.

Setup: Forgejo 15.0.11-rootless (the homelab's version, on SQLite) in podman, with a `sleep 150` git hook on `main` to make one step of the merge slow. The cut came either from Envoy v1.35 with a 120 s route timeout, or from `curl --max-time 120` straight to Forgejo.

| slow step | cut at 120 s by | client saw | 90 s later |
|---|---|---|---|
| `pre-receive` (ref not moved) | Envoy | 504 `upstream request timeout` | open, `main` unchanged |
| `pre-receive` (ref not moved) | curl | exit 28 | open, `main` unchanged |
| `post-receive` (ref moved) | Envoy | 504 | merged, `main` moved (already so at the cut) |
| `post-receive` (ref moved) | curl | exit 28 | merged at the cut; not re-read later |

- Forgejo does not carry the request on. In both Envoy cases its router logged `500 Internal Server Error in 120035ms` / `120092ms` for the merge, and no slow hook wrote its end line.
- So a 504 alone does not say whether the merge happened. `greengate ship` already reads the pull request back (exit 0 when merged, 13 when still open), which is right for both outcomes. No change to t34.
- Not covered: a cut after the ref moved but before Forgejo's own `post-receive` marked the pull request merged (the added hook ran after it), and a slow step on the homelab forge itself (CephFS, Postgres).
- t24's 405 after an aborted merge was not retested cleanly: the curl `pre-receive` pull request later read `mergeable: true` and ended merged by a further request.
