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

## Handoff

2026-12-22, fold of t23 (skills PR #136, merged as 2a684b9): t23 closed.
The 3-round cap now counts only a conflict, a red gate or check, or a review
finding; a base that only moved is retried, and 10 such rounds end in
`WAIT:`. Filed from its leftovers: [t25](t25-release-merge-when-green-clean-rounds.md),
the release and the installed-copy refresh, ready. No plan named a release,
so it is a ticket, not a fold step.

- Open: [t08](t08-merge-when-green-ship-measure.md), the 14-day measure, due
  2026-12-27; [t09](t09-merge-when-green-forgejo-ship.md), Forgejo stays
  manual until `greengate.ship.forgejo-merge` has merged once;
  [t22](t22-social-planner-verify-probe-timeouts.md), probe timeouts in
  social-planner's launcher, ready.
- Filed 2026-12-22 from t23's leftovers:
  [t25](t25-release-merge-when-green-clean-rounds.md), the release of the
  clean-round rule and the refresh of the installed copy, ready.
- Filed 2026-12-22 from homelab PR #2426:
  [t24](t24-forgejo-status-list-drops-rows.md), a finished Forgejo check read as
  pending, ready.
- Nothing is in Not yet specified or Out of scope.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
