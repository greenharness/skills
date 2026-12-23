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

2026-12-22, fold of t24 (skills PR #137, merged): t24 closed. The
`forgejo-recipes` poll reads every page of `/status` (dotfiles PR #83).
Filed from its leftovers: [t26](t26-forgejo-poll-recipe-real-forge-check.md),
the poll against a real homelab PR, waiting on homelab t182's certificate
renewal; [t27](t27-greengate-forgejo-merge-time-limit.md), greengate's merge
time limit, decided at 300 s (decided-by: agent, ADR-0080), ready;
[t28](t28-worktree-sweep-after-t24.md), the worktree sweep whose claim check
timed out (greengate f93 has the cause), ready; and
[t29](t29-dotfiles-apply-after-pr-83.md), the first dotfiles apply, waiting
until the live checkout holds PR #83.

- Open: [t08](t08-merge-when-green-ship-measure.md), the 14-day measure, due
  2026-12-27; [t09](t09-merge-when-green-forgejo-ship.md), Forgejo stays
  manual until `greengate.ship.forgejo-merge` has merged once;
  [t22](t22-social-planner-verify-probe-timeouts.md), probe timeouts in
  social-planner's launcher, ready; [t25](t25-release-merge-when-green-clean-rounds.md),
  the release and installed-copy refresh, ready; and t26 to t29, as noted above.
- Nothing is in Not yet specified or Out of scope.

2026-12-23, filed from greengate f93's leftovers (greengate#834, merged): the
board is slow because of its sibling plan scan, and the sweep treats an
unreadable board as "no claims". Filed
[t30](t30-worktree-sweep-unreadable-board-keeps.md), an unreadable board keeps
the worktree, ready; [t31](t31-worktree-sweep-board-no-siblings.md), the sweep
passes the board's no-siblings flag, waiting on greenbelay t104's release; and
[t32](t32-worktree-sweep-log-claim-unavailable-audit.md), whether a claimed
worktree was removed after a board timeout, ready. t28 (re-run the sweep once
the claim check answers) stays open and is helped by t31.

2026-12-23: filed [t33](t33-sweep-removes-live-claimed-fresh-worktree.md)
from relais fleet-orchestrator t62: the sweep removed a live ticket's
worktree that had no commits yet ("HEAD on origin/main, nothing else
held"), ready.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
