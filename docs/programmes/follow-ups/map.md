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
- [main-condor](main-condor-measure-whether-forgejo-finishes-a-merge-the-gat.md): Forgejo 15.0.11 behind a 120 s cut. A merge cut before the base ref moves is aborted (PR open, `main` unchanged); cut after, it stays merged. A 504 alone does not say which, and `greengate ship`'s read-back already handles both, so t34 stands. Not tested on the homelab forge: filed as a homelab follow-up, and the homelab httproute comment that says the merge always completes is filed there too.
- [dreamy-barrel](dreamy-barrel-decide-whether-the-cv-f289-optimizedeps-change-l.md): the `cv-f289` optimizeDeps change does not land. Its directory is gone on this host, so no diff survives to land; the ticket prunes the stale worktree record. `decided-by: agent (ADR-0080)`.
- [t26](t26-forgejo-poll-recipe-real-forge-check.md): on the real homelab forge the installed `forgejo-recipes` poll prints one verdict per check, none lost or doubled: 47/47 on homelab PR #2426, 56/56 over two pages on PR #2434 with both failures named. The recipe does not change.
- [t28](t28-worktree-sweep-after-t24.md): on 2026-12-24 the claim check answered for `skills` and the sweep removed one worktree, `skills-wt-patchy` (PR #168 merged at its head, owner gone). Under load the board still times out for other repositories until t31. `decided-by: agent (ADR-0080)`.
- [t08](t08-merge-when-green-ship-measure.md): `merge-when-green` is rolled back off `greengate ship`. Over 13.5 days `gh pr checks` polls rose 4% (threshold: fall 30%) and pending exits ran at 38.5% (threshold: 10%). The line is in t06's Resolution. `decided-by: agent (ADR-0080)`.
- [t09](t09-merge-when-green-forgejo-ship.md): closed as moot. t08 removed the `ship` path it asked about, so Forgejo stays on the curl recipe. `decided-by: agent (ADR-0080)`.

## Handoff

2027-01-01, held run of decisions f512 (decisions PR #1321, merged): two tickets
filed from its leftovers.
[minor-chime](minor-chime-sync-installed-browser-check-to-v0-41-0.md) refreshes the
installed `browser-check` from v0.41.0, which holds #132.
[swift-ibis](swift-ibis-re-run-browser-check-login-branch-with-132-text.md), blocked by
minor-chime, re-runs the login branch and decides whether the `not checked:` relay
tail is a literal.

2026-12-27, fold of t08 (skills PR #183, merged): t08 closed, its decision is in
Decisions above, and its line is appended to t06's Resolution. t09 is decided and
closed as moot. Filed from its leftovers:
[hearty-cloud](hearty-cloud-refresh-the-installed-merge-when-green-after-pr.md),
refresh the installed `merge-when-green` from a release holding PR #183, filed here.
In the greengate map: ebony-bolt, `ship` reads a macOS job cancelled before a
runner took it as red.

2026-12-24, held run of frank-jester: closed. greengate PR #842 is in v6.25.0
and later, and 6.25.1 is installed here. That release also carries f98 while
t35 is still open; greengate's `sage-coyote` records it.

2026-12-24, fold of dreamy-barrel (skills PR #172, merged as 87c6cbf): dreamy-barrel
closed. The stale `cv-f289` record was already gone from customer-vision, so the prune
found nothing; the optimizeDeps change does not land (decided above). No leftovers.

2026-12-24, fold of t28 (skills PR #170): t28 closed; the sweep removed
`skills-wt-patchy`. No leftovers.

2026-12-24, t29 held: the live dotfiles checkout does not contain dotfiles PR
#83 and its owning session is gone. Filed:
[shiny-eel](shiny-eel-decide-how-the-live-dotfiles-checkout-gets-past.md), how
that checkout moves; t29 waits for it.

2026-12-23, fold of t26 (skills PR #165, merged as 3fa88cd): t26 closed, its
answer is in Decisions above. No leftovers.

2026-12-23, fold of t34 (skills PR #155, merged as ef608cc): t34 closed with
option b, `decided-by: agent (ADR-0080)`. greengate keeps its 300 s Forgejo
merge limit; the homelab gateway stays at 120 s, the ceiling on that forge.
t34's Resolution reopens only if a `greengate ship` there ends exit 13 after a
504. Filed from its leftovers: [frank-jester](frank-jester-confirm-greengate-pr-842-is-in-the-installed-rel.md),
the tag and installed-version check for greengate PR #842; and
[main-condor](main-condor-measure-whether-forgejo-finishes-a-merge-the-gat.md),
whether Forgejo finishes a merge the gateway cuts at 120 s.

2026-12-23, fold of main-condor (skills PR #160, merged as 7da04da): the
answer is in its Resolution, and it is decided above. Filed from its leftovers:
[poised-amulet](poised-amulet-test-the-merge-cut-windows-the-forge-did-not-cov.md),
the two merge-cut windows the throwaway forge did not cover (a cut after the
ref moves but before `post-receive` marks the pull request merged, and t24's
405 retest); here. In the homelab map: woven-dragon, the wrong "always
completes" comment in `httproute.yaml`; and exotic-star, a measured slow merge
on the homelab forge, which needs a reviewed plan first.

2026-12-23, fold of glib-falcon (skills PR #159, merged as 99ba2a4): both
stray `pnpm dev --port 5199` servers in `cv-f289` (pids 85445 and 80625) were
dead leftovers of session da7ba798, stopped with TERM. Filed from its
leftovers: [primal-jelly](primal-jelly-find-out-why-the-skills-worktree-sweep-apply-did.md),
why the skills worktree sweep `--apply` did not finish within 10 minutes; and
[dreamy-barrel](dreamy-barrel-decide-whether-the-cv-f289-optimizedeps-change-l.md),
the stale `cv-f289` worktree record in customer-vision. customer-vision has no
follow-ups map, so that ticket is filed here with `repos = ["customer-vision"]`.

Note for t09 (left untouched): `git config --global greengate.ship.forgejo-merge`
now reads `on`, but t09's handoff says it is unset. Nobody has checked whether
a real Forgejo merge has gone through `greengate ship`; t09 stays held until one has.

Open:
- [hearty-cloud](hearty-cloud-refresh-the-installed-merge-when-green-after-pr.md),
  the installed `merge-when-green` after PR #183, ready.
- [t35](t35-merge-when-green-accepts-behind-base-without-overlap.md), step 1d
  of `merge-when-green` accepts a clean head behind its base, ready.
- [t36](t36-refresh-installed-tag-release-after-pr-143.md), the installed
  `tag-release` after skills PR #143, ready.
- [t37](t37-refresh-installed-workflow-part.md), the installed `workflow`
  part and its two hand edits, ready.
- [t38](t38-grh-greengate-pin-6-22-0.md), grh's greengate pin at 6.22.0 or
  later, ready.
- [t29](t29-dotfiles-apply-after-pr-83.md), the first dotfiles apply,
  waiting until the live checkout holds PR #83.
- [t30](t30-worktree-sweep-unreadable-board-keeps.md), an unreadable board
  keeps the worktree, ready.
- [t31](t31-worktree-sweep-board-no-siblings.md), the sweep passes the
  board's no-siblings flag, waiting on greenbelay t104's release.
- [minor-vine](minor-vine-bound-the-retro-weekly-term-ignoring-stub-loops.md),
  bound the stub loops, ready.
- [poised-amulet](poised-amulet-test-the-merge-cut-windows-the-forge-did-not-cov.md),
  the two merge-cut windows the throwaway forge did not cover, ready.
- [primal-jelly](primal-jelly-find-out-why-the-skills-worktree-sweep-apply-did.md),
  why the skills worktree sweep `--apply` did not finish, ready.

## Not yet specified

- Nothing.

## Out of scope

- Nothing.
