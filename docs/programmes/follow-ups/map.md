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

2026-12-19, fold of t17 (skills PR #119, merged): t17 closed.
verify-application-landscape is merged as application-landscape PR #362,
and author-e2e is kept with a pointer to it. Filed from its Resolution:
[t19](t19-verify-launcher-overload-verdict-in-application-landscape.md),
the launcher's host-overload verdict, ready. application-landscape has no
follow-ups map, so it is filed here; [t20](t20-widen-verify-skill-to-social-planner.md),
the widening to social-planner, the next in the order, ready.
t17's Resolution lists checks its run did not make (SIGHUP and SIGKILL,
Cleanup's reused-pid and survivor branches, a real stall, two simultaneous
Launches, the E2E_DEV path, the paid-plan journey, OPFS or IndexedDB). None
is filed: they are unrun checks, not decided follow-up work.

2026-12-19, fold of t20 (skills PR #121, merged): t20 closed.
verify-social-planner is already merged in social-planner with its real F2
runs, and no e2e setup exists to fold. Filed from its Resolution:
[t21](t21-social-planner-launcher-overload-verdict.md), the launcher's
host-overload verdict, ready. social-planner has no follow-ups map, so it is
filed here, as t19 was.

2026-12-19, fold of t19 (skills PR #124, merged): t19 closed.
application-landscape's launcher prints `fail: overloaded:` and exits 75
(application-landscape PR #363). Nothing to file: its Resolution carries three
lows (e2e timeout kills only Playwright's direct child, two load readings on
a `fail:` and the verdict line, one long `http()` line) and the provisional
threshold of 30, none decided follow-up work.

2026-12-19, fold of t21 (skills PR #126, merged): t21 closed.
social-planner's launcher prints `fail: overloaded:` and exits 75
(social-planner PR #111). Filed from its Resolution:
[t22](t22-social-planner-verify-probe-timeouts.md), the probe timeouts that
still raise a traceback, ready. The provisional threshold of 30 is not filed.

- Open: [t08](t08-merge-when-green-ship-measure.md), the 14-day measure, due
  2026-12-27; [t09](t09-merge-when-green-forgejo-ship.md), Forgejo stays
  manual until `greengate.ship.forgejo-merge` has merged once;
  [t22](t22-social-planner-verify-probe-timeouts.md), probe timeouts in
  social-planner's launcher, ready.
- Filed 2026-12-22 from homelab t188:
  [t23](t23-merge-when-green-three-round-cap.md), the 3-round rebase cap when
  the base moves during CI, ready.
- Filed 2026-12-22 from homelab PR #2426:
  [t24](t24-forgejo-status-list-drops-rows.md), a finished Forgejo check read as
  pending, ready.
- Nothing is in Not yet specified or Out of scope.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
