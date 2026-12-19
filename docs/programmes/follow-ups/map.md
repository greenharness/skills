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

2026-11-19, boundary: t03 closed. The `duro-mockup` copies are kept, and
each goes in its repository's greenrack sweep.

2026-12-13, fold of t04 (PR #89, merged): t04 closed. Its Resolution
filed no ticket of its own; the late-fault test gap is t13. The five
sibling tickets' `repos` named `greenharness-skills`, which
`relais programme check` refuses, so each now reads `skills`, the
checkout's name (t04's Resolution notes the siblings still failed).

- Done: [t03](t03-delete-stale-duro-mockup-copies.md). The sweep's
  `skill install` swaps each copy, and its leftover check catches the
  mentions written by hand. Nothing changed in the three repositories.
- Next: [t01](t01-verify-skill-pilot-measure.md), due 2026-12-19. No
  ticket is ready before then.
- Filed 2026-11-22 from the inbox: [t05](t05-verify-launch-no-fixed-deadline.md),
  ready.
- Filed 2026-12-13 from the greengate ship plan: [t06](t06-merge-when-green-points-at-greengate-ship.md),
  ready.
- Filed 2026-12-13 from relais-modularise t25: [t07](t07-sweep-kills-live-jobs-in-worktree.md),
  ready.
- 2026-12-13, fold of t06: closed. PR #88 merged (`be236d5`); `merge-when-green` now
  calls `greengate ship`. Filed from its Resolution: [t08](t08-merge-when-green-ship-measure.md),
  the 14-day measure, due 2026-12-27; [t09](t09-merge-when-green-forgejo-ship.md), Forgejo
  stays manual until `greengate.ship.forgejo-merge` has merged once; [t10](t10-merge-when-green-test-name.md),
  a low-priority test rename.
- Repos: the tickets named `greenharness-skills`, which is not this checkout's name, so
  `relais programme check` failed on all of them. Now `repos = ["skills"]`, as t04 has.
- 2026-12-13, fold of t05: closed. PR #87 merged (`6e46a42`); `create-verify-skill`'s
  Launch waits on CPU progress. Filed from its final answer: [t11](t11-skill-md-long-lines.md),
  two long lines in `SKILL.md` left unwrapped; [t12](t12-verify-launch-test-fails-on-old-text.md),
  no check yet that the new test fails on the old text.
- Filed 2026-12-13 from t04's Resolution: [t13](t13-browser-check-late-fault-test-in-ci.md),
  ready.
- 2026-12-14, fold of t07: closed. PR #93 merged (`1c7f28e`); the sweep holds a worktree a
  live job runs in, for up to 24 h. Filed from its final answer: [t14](t14-sweep-skill-md-type-checker-stopped.md),
  ready. Its Resolution's f108 line is relais's to correct: filed there as relais f165.
  `relais programme check docs/programmes/follow-ups` exits 0; t07's repos already read `skills`.
- 2026-12-14, fold of t10: closed. PR #96 merged (`b094c14`); `test_alone_and_foreground` is now
  `test_ship_call_alone_and_foreground`, assertions unchanged. Nothing filed from its Resolution.
  The session's two stumbles were not filed here: the `relais programme claim` exit-3 warning is
  relais f41 (`programme claim` records a greenbelay owner claim) already covers its design;
  the `greenbelay plan-review record` ledger hang is greenbelay's to file.
- 2026-12-14, fold of t11: closed. PR #98 merged (`4428848`); the Launch line in
  `create-verify-skill`'s `SKILL.md` is wrapped to 80 columns, same words. The 281-column
  front-matter `description` stays one line, since a folded scalar would change the parsed
  text. The PR changed only the expected three files. Nothing filed from its Resolution.
- 2026-12-14, fold of t13: closed. PR #104 merged (`30e4c48`); CI installs and caches
  Playwright 1.60.0, runs with `BROWSER_CHECK_REQUIRED=1`, and the Linux job is pinned to
  `ubuntu-24.04` (no headless shell for 26.04). Filed from its final answer: [t15](t15-ci-runner-pin-holds-until-check.md),
  nothing warns when the pin can be lifted, ready.
- 2026-12-19, fold of t01: closed. PR #115 merged; the plan's Outcome widens the verify
  skill (an override of the rule's drop result for duro-app; no `--check`, 0 stale steps).
  Filed from its Resolution: [t17](t17-widen-verify-skill-to-application-landscape.md),
  the first widening, ready; [t18](t18-verify-launch-under-host-load.md), Launch under
  host load, ready.
- [t18](t18-verify-launch-under-host-load.md): the progress signal was right;
  vite's fixed 60 s module-fetch deadline fails under load, so a loaded host
  now gets its own verdict (`fail: overloaded:`, exit 75), a blocker in F2.
  Filed: duro-app t50 and sre-agent t32, each launcher adopts it.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
