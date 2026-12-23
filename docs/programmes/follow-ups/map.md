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
- [loyal-acorn](loyal-acorn-which-stale-window-the-board-used-for-a-claim-at.md): greenbelay's board calls a claim live for 8 h after its last refresh, but reads only the worktree record, and neither worktree removed after t32's board timeouts had one at that instant.

## Handoff

2026-12-23, fold of deft-cairn (skills PR #154, merged as 70258d9):
deft-cairn closed. Both leftover processes are stopped: pid 79041, a
`react-router` server from a greenrack ticket session's `pkill` that matched
nothing, and pid 84358, a `claude` test stub that ignored TERM. Filed from its
leftovers: [minor-vine](minor-vine-bound-the-retro-weekly-term-ignoring-stub-loops.md),
the two TERM-ignoring stub loops in `tests/test_retro_weekly.py` that have no
bound; and [glib-falcon](glib-falcon-check-and-stop-two-stray-pnpm-dev-servers-in-cv.md),
two stray `pnpm dev --port 5199` processes in `/private/tmp/cv-f289`. The
sweep's board-claim timeout was diagnosed in greengate f93 (closed); the
remaining work is t30, t31 and greenbelay t104.

Open:
- [t08](t08-merge-when-green-ship-measure.md), the 14-day measure, due
  2026-12-27.
- [t09](t09-merge-when-green-forgejo-ship.md), Forgejo stays manual until
  `greengate.ship.forgejo-merge` has merged once.
- [t35](t35-merge-when-green-accepts-behind-base-without-overlap.md), step 1d
  of `merge-when-green` accepts a clean head behind its base, ready.
- [t36](t36-refresh-installed-tag-release-after-pr-143.md), the installed
  `tag-release` after skills PR #143, ready.
- [t37](t37-refresh-installed-workflow-part.md), the installed `workflow`
  part and its two hand edits, ready.
- [t38](t38-grh-greengate-pin-6-22-0.md), grh's greengate pin at 6.22.0 or
  later, ready.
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
- [minor-vine](minor-vine-bound-the-retro-weekly-term-ignoring-stub-loops.md),
  bound the stub loops, ready.
- [glib-falcon](glib-falcon-check-and-stop-two-stray-pnpm-dev-servers-in-cv.md),
  check and stop the two `cv-f289` dev servers, ready.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
