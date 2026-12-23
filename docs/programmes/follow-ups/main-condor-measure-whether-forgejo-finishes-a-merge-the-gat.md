+++
type = "task"
mode = "afk"
status = "open"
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

