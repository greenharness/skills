---
status: done
branch: prog/follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving
repos: [skills, greengate, grh, homelab]
adrs: []
ticket: homelab:follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving
plan-id: p-01MAXT5P4XRJ041QQ92M2N2NGA
---
# Green PRs merge in turn

## Review panel

👉 **Decide:** none — approve if fewer CI runs are worth a longer typical wait (median 12 → 32 min, 90th percentile 872 → 137).
📍 skills, greengate, grh, homelab · 4 phases · 3 releases · done. Panel: 7 seats, codex.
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
| **Merge in turn (chosen)** | replaying the week's 226 merges: 150 rebase runs instead of 371; 108 once docs CI takes 8 min | unchanged | the skill, one script and a greengate exemption | its place expires after 30 min; the next in line goes |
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
The owner is a random 8-hex id kept in the worktree's own git directory (`merge-turn-owner`):
a resumed session keeps its place, and a public remote learns neither host nor path.

Reading is `git ls-remote`, then a fetch with `--no-write-fetch-head`. Every write
is one `git push --porcelain --force-with-lease=<ref>:<sha read>` (empty for a new
ref), so two writers never both win. A stale lease, or a ref that moved or could not be
locked, is a lost race: read again and retry, 8 times with jitter, then exit 75 with `ref busy`, or
exit 1 with git's reason when the ref is still locked. Any other rejection exits 1. The pre-push hook runs and is not bypassed. git never prompts
(stdin `/dev/null`, `GIT_TERMINAL_PROMPT=0`, ssh `BatchMode=yes`), runs under `LC_ALL=C`,
and each call has a 60 s timeout, which exits 1. A signal stops git and its hook, then exits 128+n.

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
- `leave` that exits non-zero is run again, at most 3 times, then the 30-minute expiry is said (exit 10 is reported, not retried);
  a merge already made stands.
- `leave` on every other end: a red gate or check, a conflict, a review finding, a stop.
  Take a new place once the problem is fixed.
- `take` exits 10: another worktree is merging this PR; report it and stop.
- `take` ends any other way (1, 2, no interpreter, a signal): say so in one line, try
  `leave` once, and go on with today's rounds. The line saves runs; fallback preserves today's checks.
  Without atomic server enforcement, a merger that ignores the line can advance
  the base after the final ancestry check, allowing an untested combined result.
- The counted and clean round limits stay as the backstop.

## Phases

- [x] Phase 1 (skills): the script, its tests and step 1d:
  `parts/gate/skills/merge-when-green/merge_turn.py`,
  `parts/gate/skills/merge-when-green/SKILL.md`, `tests/test_merge_turn.py`,
  `tests/test_merge_when_green_base_current.py`, `scripts/check.sh` (compile the script). A test
  asserts that the commit `take` pushes has no parent and git's empty tree (greengate's exemption depends on both).
- [x] Phase 1b (greengate): a push of the line owes no push gate, as a ticket-id
  reservation does: `is_reservation` accepts a parentless empty-tree commit under
  `refs/merge-turn/` too, and nothing else. `crates/greengate-runtime/src/pushrefs.rs`,
  `crates/greengate/tests/it/push_gates.rs`, `changes/merge-turn-refs-owe-no-gate.md`;
  release greengate and `brew upgrade greengate` on this Mac (the hooks run `/usr/local/bin/greengate`).
- [x] Phase 2 (skills release, then grh): tag skills v0.41.0; in grh's
  `catalog.toml` move both pins (`skills_version` with its sha256, and `retro-weekly`'s version
  and four sha256s), bump grh in `Cargo.toml` and `Cargo.lock`, write its `CHANGELOG.md`; release
  grh, upgrade this Mac's grh to it (the catalog is compiled in), then `grh install greengate workflow`;
  `greengate --version` must still show Phase 1b's release.
- [x] Phase 3 (homelab): the ticket's Resolution, merged through the new step 1d:
  `docs/programmes/follow-ups/nice-pearl-a-small-pr-starves-while-main-keeps-moving.md`.

## Non-goals

- Changing `greengate ship` or enabling homelab's outdated-branch protection.
  The client checks ancestry; homelab's configured server rule currently does not.
  Finish this ticket's queue rollout, then `lanky-buckle` enables and verifies the
  server rule. Claim an atomic tested-on-current-base guarantee only after that.
- Making other mergers take turns: the relais stranded pass (it merges with
  `greengate ship`), sre-agent, a person. Each costs the holder one more round.
- grh's greengate pin (v4.11.0, for new machines): moving it two majors is its own change;
  a machine on it falls back to today's rounds.
- Shorter CI (homelab `woven-spring`, `fluffy-cobble`), and closing skills `t35`, which this answers with no.

## Code review

- skills: backend, lang:python, unix
- greengate: backend, lang:rust, unix (tui left out: no output change)
- grh: none — a version pin and release notes
- homelab: none — markdown only

## Decision log

- 2026-12-28: Phase 1b added. Timed on the real remotes, `take` took 7 to 9 s on skills,
  but homelab's pre-push refused it: `push refused: 3 push gates have not run`. greengate
  exempts only `refs/programmes/ids/`. Skipping the hook, or storing the line in the
  ticket-id namespace, would go around the gate; naming the second namespace keeps its rule.
  On a machine with an older greengate, `take` exits 1 and the skill goes on as today.
- 2026-12-28, implementation review: the owner is a random id kept in the worktree, not a hash of
  the host name, which macOS changes with the network (a resumed session would have got exit 10).

## Verification

- Phase 1, `tests/test_merge_turn.py`, against a real bare repository:
  - two processes that `take` at once: exactly one exits 0, the other 75;
  - first come, first served over three PRs, and `leave` passes the turn on;
  - over a simulated 45-minute land renewed every 9 minutes, a live waiter never takes over
    (one land, and gaps below 20 minutes, are instructions: the step 1d text pins hold them);
  - an entry past 30 minutes without a beat, or 2 hours held, is skipped and dropped (clock and poll
    interval are injected, so no test sleeps);
  - a lost lease retries and keeps both entries; a missing remote or unparsable ref exits 1 and writes nothing;
  - another worktree on the same PR gets 10; `status` leaves the ref's sha unchanged; a remote whose `pre-receive` refuses gives 1;
  - `tests/test_merge_when_green_base_current.py` pins the new step 1d text;
  - **the starved PR**: a small PR whose base moves during its CI, with four other PRs
    that are green at the same time. Without turns it needs a round per merge; with
    turns every PR merges after at most one rebase, and each merged head contains the base's tip.
- Phase 1, by hand: `take`, `status` and `leave` on the skills remote itself,
  timed, through the real pre-push hook (homelab's is checked in Phase 1b). Over 10 s per write, the
  release waits. Observed 2026-12-28 on `refs/merge-turn/_probe`, all exit 0: `take` 6.8 s and 8.0 s
  (`held: #999999 has the turn on _probe`), `status` 5.2 s and 4.4 s (one row, then `no one in line`), `leave` 9.0 s.
- Phase 1b: in `push_gates.rs`, the line's commit to `refs/merge-turn/main` is neither refused nor gated;
  a commit with a parent, or with files, under that prefix, and the same commit on a branch, still are.
  Observed 2026-12-28 in a clone of homelab with a bare remote, git running the real hook: greengate 6.26.0
  refuses `take` (`push refused: 3 push gates have not run`, exit 1); this branch's 6.27.0 build lets it
  through (exit 0, 1.9 s, the ref is on the remote) and `leave` too.
  After the release, 2026-12-28, homelab's Forgejo with the installed greengate 6.27.0, `--base _probe --pr 999999`,
  all exit 0: `take` 5.8 s and 6.6 s (`held: #999999 has the turn on _probe`), `leave` 7.0 s, `status` 2.4 s and 2.5 s
  (one row, then `no one in line`).
- Phase 2: `cargo test --locked --test catalog_tarball -- --ignored` passes on the grh pin commit; the installed `SKILL.md` and `merge_turn.py` equal the release's files.
  Observed 2026-12-28: the test passes (1 of 1); after `grh install greengate workflow --yes` with grh 0.16.23,
  `diff -r` between the release's `merge-when-green` and the installed one is empty, and `greengate --version` is 6.27.0.
  grh PR 107 merged through a real turn: `take` 0, 1d `rc=0`, merge, `leave` 0, no rebase.
- Phase 3: the homelab PR lands with `take` and `leave` on the live ref: `status` shows its entry
  while it holds and not after; at most one rebase after `take` exits 0, unless a merger outside the line
  moved the base (named if so). Rounds are recorded.
  Observed 2026-12-28, homelab PR 2644: `main` moved during its first CI run (1d `rc=1`); `take` 0 at 12:03, `status`
  shows it holding; one rebase, one CI run, 1d `rc=0`, merged at 12:07; `leave` 0 and `status` no longer lists it. Four
  other PRs were in line by then, one holding and three waiting.
- After the release: a dated follow-up ticket, due 2027-01-05, repeats the Judgement count on 7 days of homelab.
  Before: 1.64 green-but-unchanged runs per merged PR, median 12 and 90th percentile 872 minutes from first
  green to merge. Expected about 0.66, 32 and 137. Above 1.2 runs, or a median above 60 minutes, step 1d's turn is
  reverted in a skills release, unless mergers outside the line are the cause (then they get a ticket).

## Implementation review

- skills, implementation-review: approve-with-changes on the confirming Delta; every earlier finding fixed.
- skills, backend and lang:python: approve-with-changes; unix: approve. Round-1 and Delta findings fixed.
- deliberate, decided-by: agent (ADR-0080): two test gaps stay, filed as a follow-up. With the second-signal and
  `nohup` guards removed the suite still passes; a probe showed both work (exit 143 with the hook gone; exit 0 with the ref written) and both break without them.
- greengate: implementation-review, backend, lang:rust, unix approve.

<!-- panel: repos=skills,greengate,grh,homelab adds=contract reviewers=architect,backend,lang:python,lang:rust,po,tui,unix body-sha=a8d05ba70ebb -->
