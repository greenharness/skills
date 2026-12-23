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

- [t34](t34-merge-when-green-accepts-behind-base-without-overlap.md): step 1d of `merge-when-green` accepts a clean head behind its base when no path overlaps, from greengate f96's option (a); filed 2026-12-23 from f96's leftovers, the `land` half is greengate f98.

## Handoff

2026-12-23, fold of t27 (greengate PR #842, merged): t27 closed.
`forgejo_merge_argv` gives a Forgejo merge 300 s and a 305 s process
deadline; every other Forgejo call keeps 30 s. The homelab gateway cuts
`/api/v1` at 120 s, so on that forge the merge gets 120 s. Filed from its
leftovers: [t34](t34-merge-limit-behind-120s-gateway.md), the merge limit
behind that gateway, a grilling ticket the drive decides.

Open:
- [t08](t08-merge-when-green-ship-measure.md), the 14-day measure, due
  2026-12-27.
- [t09](t09-merge-when-green-forgejo-ship.md), Forgejo stays manual until
  `greengate.ship.forgejo-merge` has merged once.
- [t22](t22-social-planner-verify-probe-timeouts.md), probe timeouts in
  social-planner's launcher, ready.
- [t25](t25-release-merge-when-green-clean-rounds.md), the release and
  installed-copy refresh, ready.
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
- [t32](t32-worktree-sweep-log-claim-unavailable-audit.md), whether a claimed
  worktree was removed after a board timeout, ready.
- [t33](t33-sweep-removes-live-claimed-fresh-worktree.md), the sweep removed a
  live ticket's fresh worktree, ready.
- [t34](t34-merge-limit-behind-120s-gateway.md), the merge limit behind the
  120 s gateway, a grilling ticket.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
