+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["greenharness-skills"]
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
