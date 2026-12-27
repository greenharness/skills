+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Should merge-when-green hand the whole procedure to `greengate ship`

## Question

Filed from the greengate ship plan (`docs/plans/2026-12-12-greengate-ship-wait-checks-merge.md`,
Acceptance). greengate v6.17.0 ships `greengate ship [<pr>] [--wait SECONDS] [--json]`:
it polls the head sha's checks to a deadline, judges them in pure code, merges with a
merge commit pinned to the judged sha, verifies the merge landed and fast-forwards the
live checkout. It was observed merging two real GitHub PRs (greengate #705, #706) and
reading, without merging, three Forgejo PRs. `merge-when-green` is about 130 lines of
prose for the same fixed procedure; agents hand-merged 1,270 times and polled
`gh pr checks` 1,047 times in 14 days. Should the skill's steps 2 to 6 become one call
to `greengate ship`, keeping the PR text, the plan check (2b), the R&D branch and the
handoff in prose?

## Look at

- `parts/gate/skills/merge-when-green/SKILL.md`: steps 2 to 6 and the R&D branch.
- `docs/ship.md` in greengate: exit codes 0 and 10 to 13, and what each tells the agent
  to do next.
- The plan's Measurement section: counts agent calls over 14 days from the day the skill
  points at `greengate ship`; its roll-back thresholds (polls fall under 30%, exit 13
  over 2%, exit 11 over 10%, any merge on an unjudged sha).

## Answer looks like

The skill calls `greengate ship <pr>` for GitHub PRs and says what to do on each exit
code, with a test pinning the text; Forgejo stays on the curl recipe until
`greengate.ship.forgejo-merge` has had one real merge; the day it lands is recorded
in the plan, which starts the 14-day measurement.

## Resolution

gist: merge-when-green now calls `greengate ship <n>` for GitHub maintenance PRs, with a per-exit-code table pinned by a test.

2026-12-13: yes. Plan `docs/plans/2026-12-13-merge-when-green-greengate-ship.md`.

- **Path:** step 1c sends a GitHub PR in `maintenance` mode on a repository with CI to one call, `greengate ship <n>`, alone in its command; exit 0, 1, 2, 10 to 13, 130 and 143 each have a row saying what to do next. Exit 11 reruns at most 3 times in all; exit 13 reads the PR first; red and pending never merge by hand.
- **Stays manual:** Forgejo (until `greengate.ship.forgejo-merge` has had one real merge), `rnd` PRs, the docs-only exemption and a `ship` exit 1. Step 2b (plan check), PR text and the handoff are unchanged.
- **Pinned:** `tests/test_merge_when_green_ship.py` (9 tests; fails on the old text, passes on the new).
- **Measurement:** the 14-day clock starts the day this PR merges (the merge commit's date). Thresholds are the greengate ship plan's: polls fall under 30%, exit 13 over 2%, exit 11 over 10%, any merge on an unjudged sha: roll the skill text back.

2026-12-27: the 14-day measure crossed two thresholds (polls, pending exits); the ship path was rolled back (t08).
