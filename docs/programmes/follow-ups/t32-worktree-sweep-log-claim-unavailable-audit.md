+++
type = "research"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Did the sweep remove a claimed worktree after a board timeout?

## Question

From greengate f93 (greengate#834). Until t30 lands, the worktree sweep goes on without its claim check when `greenbelay board` times out. On 2026-12-22 that happened for greengate, homelab, decisions, greenrack, homelab-preview-operator, relais and skills. Did the sweep remove any worktree, after a `claim check unavailable` line, whose ticket had a live claim at the time?

## Look at

- `~/.claude/worktree-sweep/sweep.log`: every removal that follows a `claim check unavailable` line for the same repository.
- For each such removal, the ticket of its branch and that ticket's claim at the time (relais state records, `greenbelay board` history, the programme map's Handoff).

## Answer looks like

A list of removals after a timeout, each with its ticket and whether the claim was live, or `none`. A removed claimed worktree whose work is lost is named with its branch and whether the branch still exists on the remote.

## Resolution

gist: two of 19 removals after a board timeout hit a live claim, both fresh worktrees at origin/main, no work lost.

Method: on 2026-12-22 the sweep log holds 19 `REMOVED` lines for a branch
whose repository logged a `claim check unavailable ... timed out` line
earlier in the same pass (greengate, homelab, decisions, relais,
greenbelay, homelab-preview-operator and skills among them). Each branch's
ticket was matched to `~/.local/state/relais/claims/log.jsonl` and the
last claim event before the removal read.

- 17 removals followed a `release` of the ticket's `work` claim (5 to 252
  minutes before; f280's was two days before). Not claimed. Five
  (homelab t180, t185, f85-greengate, dec-f355, skills-f355) have no event
  inside the window checked; the ticket ids were released earlier in the
  log, so they are not claimed either.
- 2 removals followed a refresh with no later release, so the claim was
  held:
  - `decisions-wt-f359` (`prog/follow-ups/f359-relais-repos-origin-read-is-literal`),
    removed 18:56:56 after a `decisions` timeout at 18:56:52. Session
    `f96091c4` last refreshed 18:40:35, again 19:15 and released 20:53.
  - `relais-wt-t62` (`prog/fleet-orchestrator/t62-reap-log-read-after-live-tick`),
    removed 23:56:12 after a `relais` timeout at 23:56:00. Session
    `d270da56` last refreshed 23:18:51, again 00:57 and released 02:24.
  Whether the claim was still "live" by the board's clock is not in the
  log (the tick's stale window is not recorded there), but both claimers
  kept refreshing afterwards.
- No work lost. Each removed worktree sat at a commit already on
  `origin/main` (`02707a7eb`, `00731359d`, both ancestors of origin/main),
  with no commits of its own. Both branches still exist on the remote and
  both PRs merged (decisions #1116, relais #1283).

This is t33's case (a fresh worktree at `origin/main` with a live claim
removed by the content gate), now with a second instance. t30 fixes the
timeout half; t33 the fresh-worktree half. Neither is made redundant.
