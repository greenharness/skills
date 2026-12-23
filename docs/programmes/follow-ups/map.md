+++
status = "standing"
+++
# greenharness-skills: follow-ups found while doing other work

## Destination

Every follow-up a session noticed outside its own task, and every
measure a plan scheduled for later, is either answered or closed as not
worth doing. Reached when no ticket here is open.

## Notes

- Filed from a session's inbox at its boundary (worktree-task Handoff),
  one task ticket per line, and from a plan's dated check (ADR-0077).

## Decisions so far

- [t02](t02-fold-pilot-feedback-into-generator.md): the pilots'
  process, signal and shared lessons are in `create-verify-skill`;
  launcher, untyped-config scan and role coverage wait for a third
  repository.
- [t03](t03-delete-stale-duro-mockup-copies.md): the `duro-mockup` copies
  in duro-app, application-landscape and happier stay until each
  repository's greenrack sweep (greenrack-rename t08) replaces them.
- [t04](t04-browser-check-runner-fault-paths.md): all three runner fault
  paths fixed, each with a test that failed first. The late-fault test
  runs only where Playwright 1.60.0 is cached; that gap is
  [t13](t13-browser-check-late-fault-test-in-ci.md).

- [t35](t35-merge-when-green-accepts-behind-base-without-overlap.md): step 1d of `merge-when-green` accepts a clean head behind its base when no path overlaps, from greengate f96's option (a); filed 2026-12-23 from f96's leftovers, the `land` half is greengate f98.

## Handoff

2026-12-23, fold of t25 (skills PR #147, merged as 65fd097): t25 closed.
skills v0.38.4 and grh v0.16.19 are released, and the installed
`merge-when-green` is byte-identical to v0.38.4. Filed from its leftovers:
[t36](t36-refresh-installed-tag-release-after-pr-143.md), the installed
`tag-release` after skills PR #143; [t37](t37-refresh-installed-workflow-part.md),
the installed `workflow` part and its two hand edits; and
[t38](t38-grh-greengate-pin-6-22-0.md), grh's greengate pin at 6.22.0 or later.

2026-12-23, fold of t32 (skills PR #149, merged as cd3dbdb): t32 closed.
Two of the 19 removals after a board timeout hit a live claim (decisions
f359, relais t62), both fresh worktrees at origin/main with no work lost;
t30 and t33 stay open. Filed from its leftovers:
[loyal-acorn](loyal-acorn-which-stale-window-the-board-used-for-a-claim-at.md),
which stale window the board used to call a claim live at removal.

Open:
- [t08](t08-merge-when-green-ship-measure.md), the 14-day measure, due
  2026-12-27.
- [t09](t09-merge-when-green-forgejo-ship.md), Forgejo stays manual until
  `greengate.ship.forgejo-merge` has merged once.
- [t22](t22-social-planner-verify-probe-timeouts.md), probe timeouts in
  social-planner's launcher, ready.
- [t26](t26-forgejo-poll-recipe-real-forge-check.md), the poll against a
  real homelab PR, waiting on homelab t182's certificate renewal.
- [t28](t28-worktree-sweep-after-t24.md), the worktree sweep re-run, ready;
  helped by t31.
- [t29](t29-dotfiles-apply-after-pr-83.md), the first dotfiles apply,
  waiting until the live checkout holds PR #83.
- [t30](t30-worktree-sweep-unreadable-board-keeps.md), an unreadable board
  keeps the worktree, ready.
- [t31](t31-worktree-sweep-board-no-siblings.md), the sweep passes the
  board's no-siblings flag, waiting on greenbelay t104's release.
- [t34](t34-merge-limit-behind-120s-gateway.md), the merge limit behind the
  120 s gateway, a grilling ticket.
- [loyal-acorn](loyal-acorn-which-stale-window-the-board-used-for-a-claim-at.md),
  the stale window behind t32's live-claim call, ready.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
