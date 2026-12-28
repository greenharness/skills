---
status: active
branch: prog/follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving
repos: [skills, grh, homelab]
adrs: []
ticket: homelab:follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving
plan-id: p-01MAXT5P4XRJ041QQ92M2N2NGA
---
# Green PRs merge in turn

## Review panel

👉 **Decide:** none — approve if waiting in line is worth fewer CI runs.
📍 skills, grh, homelab · 3 phases · 1 release · 1935 words · next: Phase 1. Panel: backend.
**Changed by review:** long gates renew the place; every exit of `take` has a next step; the race left at merge time is stated.
**Verdicts:** 1 approve; 0 carried; words 1373 → 1935 (×1.41).
📄 Full reviews: [reviews](2026-12-28-merge-in-turn.reviews.md)

## Picture

```
today:  PR green --> base moved --> rebase --> full CI --> base moved --+
                         ^                                              |
                         +----------------------------------------------+

after:  PR green --> base moved --> wait in line (no CI) --> my turn
                                                               |
        merge <-- head holds the base's tip <-- CI <-- rebase <-+
        others in line do not merge, so the base stays put

line:   refs/merge-turn/<base> on the remote; merge_turn.py take / leave
```

A green PR used to race every other PR with a full CI run per lap; after this plan it waits in line without CI, then rebases once and merges.

## Goal

A small PR lands on a busy `main` after one rebase, not ten, and the CI runs
spent on heads that never merge mostly stop. Step 1d of `merge-when-green`
keeps its ancestry test unchanged: the green head must contain the last fetched
base tip. Guaranteeing this at the instant of merge additionally requires atomic
server enforcement against an outdated head. Homelab gains that enforcement in
`lanky-buckle`, after this ticket; until then the existing final-check race remains.

## Judgement (decided-by: agent, ADR-0080)

Counted on homelab, 2026-12-21 to 2026-12-28, from Forgejo's own run tables and
git (789 CI rounds on 269 PRs, 226 merged):

| Count | Rounds | Runner minutes | On docs-only PRs |
|---|---|---|---|
| all checks green | 695 | 5532 | 482 rounds |
| green, then rebased with the patch unchanged (the waste) | 371 (53%) | 3214 (58%) | 257 rounds, 1226 min |
| of those, base had moved when CI ended | 336 | | |

A docs-only run costs 3.6 runner minutes at the median but 23 minutes of wall
time. Homelab's `fluffy-cobble` (skip heavy jobs on docs-only PRs) can remove at
most the 1226 minutes, 38% of the waste, and none of the rounds.

| Option | Runs saved | Tested-on-current-base guarantee | What changes | A session dies halfway |
|---|---|---|---|---|
| **Merge in turn (chosen)** | replaying the week's 226 merges: 150 rebase runs instead of 371; 108 once docs CI takes 8 min | unchanged | the skill and one script | its place expires after 30 min; the next in line goes |
| Accept a base that moved without path overlap (skills `t35`, as `greengate land` does) | up to 307 | broken: in 301 of the 307 `main` moved `docs/`, which the docs-links check reads on every PR | skill, `greengate ship` (f394) and the server rule (f396) reversed | nothing held |
| Accept a base that moved only in paths no check reads | 3 of 336 | kept | a map of what each check reads, per repository | nothing held |
| Batch the docs closure PRs | not measured; fewer merges, but a code PR still races | kept | relais's fold | a half-built batch |
| Keep step 1d as it is | 0 | kept | nothing | nothing held |

The turn loses on waiting: replayed with today's CI, the median wait from first
green to merge goes from 12 to 32 minutes, while the 90th percentile falls from
872 to 137. With docs-only CI at 8 minutes they are 1 and 56. The replay takes
each PR's median CI time as its turn. It is a best case: it leaves out `amont land`,
the host slot queue, and the mergers in Non-goals, which take no turn.
`t23` rejected turns because they need a lock shared by sessions and machines;
a git ref updated with a lease is one, as programme ticket ids already are.

## Stock option

GitHub's merge queue is the stock tool: it needs an organisation-owned public
repository or Enterprise Cloud, and it merges with "merge when ready", which the
skill forbids. Forgejo 15 has none, and homelab is on Forgejo. No stock option
covers both, so a script of about 200 lines on git alone does.

## Behaviour

`merge_turn.py`, beside the skill, keeps the line in one ref on the
repository's own remote, `refs/merge-turn/<base>`: a commit with an empty tree
whose message is a JSON list, oldest first, of `{pr, owner, since, beat, held}`.
The owner is the first 8 hex characters of a sha256 over host name and worktree path:
a resumed session keeps its place, and a public remote learns neither.

Reading is `git ls-remote`, then a fetch with `--no-write-fetch-head`. Every write
is one `git push --porcelain --force-with-lease=<ref>:<sha read>` (empty for a new
ref), so two writers never both win. A stale lease, or a ref that moved or could not be
locked, is a lost race: read again and retry, 8 times with jitter, then exit 75 with `ref busy`. Any
other rejection exits 1. The pre-push hook runs and is not bypassed. git never prompts
(stdin `/dev/null`, `GIT_TERMINAL_PROMPT=0`, ssh `BatchMode=yes`), runs under `LC_ALL=C`,
and each call has a 60 s timeout, which exits 1.

- `take --repo <worktree> --base <base> --pr <n> [--wait S]` joins the back of the
  line, or refreshes the PR's `beat`, once per call. The first live entry holds the
  turn; the `take` that finds its own entry first stamps `held`. `--wait` (at most 540)
  polls every 15 s, read only, except that a poll that finds its own entry first stamps
  `held` before it exits 0; the last poll ends inside the budget.
- `leave --repo … --base … --pr <n>` gives the place up; absent is success.
- `status --repo … --base …` prints one row per entry (position, PR, owner, age of
  the beat, holding or waiting), under 80 columns, or `no one in line`; it writes nothing.
- `take` and `leave` print one line on stdout; git, hook and error text goes to stderr.
  Exit codes: 0 held / left / printed, 75 waiting (the PR ahead and the count
  are named), 10 a live entry for this PR belongs to another worktree (its owner and expiry are
  named), 1 the ref cannot be read or written, 2 usage. Exit 1 prints what failed and the next
  command; for content it cannot parse that is
  `git -C <worktree> push origin --delete refs/merge-turn/<base>`.
- An entry is dead when its `beat` is older than 30 minutes, or when it has
  held the turn for more than 2 hours. Dead entries are dropped by the next writer. A
  `take` that finds its own entry dead says `place expired; rejoined at position <k>`.

In step 1d of `merge-when-green`:

- `rc=1` before the checks have finished: wait for them on the present head
  (step 2), do not rebase. Only a conflict with the base (`git merge-tree`
  exits 1) is rebased at once, outside the line.
- Right before the merge, after the checks are green and the review holds:
  `take --wait 540`, alone in its command, in the foreground, with a Bash `timeout` of
  600000 ms, repeated while it exits 75. Say the waiting line once, and again when the PR
  ahead changes. After 3 hours of 75, stop
  without `leave` (a re-run within 30 minutes keeps the place) with
  `WAIT: #<n> is green, #<m> holds the turn on <base>; rerun within 30 min to keep the place` and `/merge-when-green <n>`; a
  ticket session reports it as `HELD wait:`.
- On 0, read 1d again. `rc=0`: merge, then `leave`. `rc=1`: rebase, run
  `greengate land --detach` in the foreground, and follow its receipt with bounded
  waits of at most 9 minutes. Renew with `take` between receipt waits and between
  CI waits, keeping heartbeat gaps below 20 minutes throughout gates and CI.
  A receipt-wait timeout leaves land running: renew and resume the same receipt,
  never start another land. Require a successful land receipt and green checks,
  then `take` and 1d again. A 75 from `take` while holding means ownership is not
  confirmed: do not merge, wait for the turn again.
- `leave` on every other end: a red gate or check, a conflict, a review finding, a stop.
  Take a new place once the problem is fixed.
- `take` exits 10: another worktree is merging this PR; report it and stop.
- `take` ends any other way (1, 2, no interpreter, a signal): say so in one line, try
  `leave` once, and go on with today's rounds. The line saves runs; fallback preserves today's checks.
  Without atomic server enforcement, a merger that ignores the line can advance
  the base after the final ancestry check, allowing an untested combined result.
- The counted and clean round limits stay as the backstop.

## Phases

- [ ] Phase 1 (skills): the script, its tests and step 1d:
  `parts/gate/skills/merge-when-green/merge_turn.py`,
  `parts/gate/skills/merge-when-green/SKILL.md`, `tests/test_merge_turn.py`,
  `tests/test_merge_when_green_base_current.py`, `scripts/check.sh` (compile the script).
- [ ] Phase 2 (skills release, then grh): tag skills v0.41.0; in grh's
  `catalog.toml` move both pins (`skills_version` with its sha256, and `retro-weekly`'s version
  and four sha256s), bump grh in `Cargo.toml` and `Cargo.lock`, write its `CHANGELOG.md`; release
  grh, upgrade this Mac's grh to it (the catalog is compiled in), then `grh install greengate workflow`.
- [ ] Phase 3 (homelab): the ticket's Resolution, merged through the new step 1d:
  `docs/programmes/follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving.md`.

## Non-goals

- Changing `greengate ship` or enabling homelab's outdated-branch protection.
  The client checks ancestry; homelab's configured server rule currently does not.
  Finish this ticket's queue rollout, then `lanky-buckle` enables and verifies the
  server rule. Claim an atomic tested-on-current-base guarantee only after that.
- Making other mergers take turns: the relais stranded pass (it merges with
  `greengate ship`), sre-agent, a person. Each costs the holder one more round.
- Shorter CI (homelab `woven-spring`, `fluffy-cobble`), and closing skills `t35`, which this answers with no.

## Code review

- skills: backend, lang:python, unix
- grh: none — a version pin and release notes
- homelab: none — markdown only

## Verification

- Phase 1, `tests/test_merge_turn.py`, against a real bare repository:
  - two processes that `take` at once: exactly one exits 0, the other 75;
  - first come, first served over three PRs, and `leave` passes the turn on;
  - a simulated 45-minute land, including host-slot waiting, renews through bounded
    receipt waits: heartbeat gaps stay below 20 minutes, another live waiter never
    takes over, and only one land is started;
  - an entry past 30 minutes without a beat, or 2 hours held, is skipped and dropped (clock and poll
    interval are injected, so no test sleeps);
  - a lost lease retries and keeps both entries; a missing remote or unparsable ref exits 1 and writes nothing;
  - another worktree on the same PR gets 10; `status` leaves the ref's sha unchanged; a remote whose `pre-receive` refuses gives 1;
  - `tests/test_merge_when_green_base_current.py` pins the new step 1d text;
  - **the starved PR**: a small PR whose base moves during its CI, with four other PRs
    that are green at the same time. Without turns it needs a round per merge; with
    turns every PR merges after at most one rebase, and each merged head contains the base's tip.
- Phase 1, by hand: `take`, `status` and `leave` on the skills remote itself
  and on homelab's Forgejo, timed, through the real pre-push hook. Over 10 s per write, the
  release waits. `relais programme new-ticket` already pushes such refs to both remotes.
- Phase 2: `cargo test --locked --test catalog_tarball -- --ignored` passes on the grh pin commit; the installed `SKILL.md` and `merge_turn.py` equal the release's files.
- Phase 3: the homelab PR lands with `take` and `leave` on the live ref: `status` shows its entry
  while it holds and not after; at most one rebase after `take` exits 0, unless a merger outside the line
  moved the base (named if so). Rounds are recorded.

<!-- panel: repos=skills,grh,homelab adds= reviewers=backend,lang:python,lang:rust,tui,unix body-sha=66659f498c3b -->
