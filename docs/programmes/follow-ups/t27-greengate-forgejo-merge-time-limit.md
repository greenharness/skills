+++
type = "task"
mode = "afk"
status = "closed"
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

## Resolution

gist: `greengate ship` gives a Forgejo merge 300 s instead of hanging up after 25 s (greengate PR #842); not released yet.

decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/t27-greengate-forgejo-merge-time-limit.md.

- `forgejo_merge_argv` passes `--max-time 300`; every other Forgejo argv keeps 30. Test: `only_the_forgejo_merge_gets_the_longer_max_time`.
- The ticket named only curl's limit, but `ship` also killed every child after 25 s, so that change alone would have done nothing. The Forgejo merge now has a 305 s process deadline. Tests: `only_a_forgejo_merge_gets_the_longer_deadline`, and the end-to-end `a_slow_forgejo_merge_is_not_hung_up_on` (exit 13 before the fix, exit 0 after).
- The merge is asked only when all of it fits the verb's 595 s. On Forgejo, checks that turn green after about 240 s end exit 75, and the `rerun:` command merges. Callers give `ship` a 600 s timeout whatever `--wait` is.
- Not run against a real slow merge. The homelab gateway cuts `/api/v1` requests at 120 s (`apps/forgejo/httproute.yaml`), so on that forge a merge gets 120 s, not 300 s.
- Plan and reviews: greengate `docs/plans/2026-12-23-forgejo-merge-call-longer-limit.md`.
