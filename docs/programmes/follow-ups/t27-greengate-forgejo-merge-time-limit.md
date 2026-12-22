+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["greengate"]
+++
# Give greengate's Forgejo merge call a longer time limit

## Question

Filed 2026-12-22 from t24's leftovers (skills PR #137). `forgejo_merge_argv`
in `crates/greengate-runtime/src/forge.rs` (line 218) uses the 30 s
`--max-time` shared with every other Forgejo call. On the test forge a merge
cut off at 30 s was aborted, and that PR then answered 405.

Decided: give the merge call its own 300 s `--max-time`, the limit the
`forgejo-recipes` merge call already uses, and keep 30 s for every other call.
`decided-by: agent (ADR-0080); reopen: ask for a grilling ticket in this map.`

## Look at

- `crates/greengate-runtime/src/forge.rs`: `forgejo_merge_argv` (line 218),
  the shared `--max-time` (line 175), and the tests that pin the argv
  (around lines 523 and 533).
- The installed `forgejo-recipes` merge call, for the 300 s value and its
  reason.

## Answer looks like

A greengate PR where `forgejo_merge_argv` passes a 300 s `--max-time` and
every other Forgejo argv keeps 30 s, a test pins both, and the PR merges
through `merge-when-green` on green CI. The Resolution names the PR and the
test names.
