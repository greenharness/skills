+++
type = "research"
mode = "afk"
status = "open"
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
