+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills", "application-landscape"]
+++
# Write application-landscape's verify skill, folding author-e2e

## Question

Filed 2026-12-19 from t01's Resolution (PR #115, merged). t01 decided to
widen the verify skill, overriding the drop result for duro-app. The plan's
order is application-landscape (folding `author-e2e`), then social-planner,
website-builder, customer-vision. Does `create-verify-skill` produce a
working `verify-application-landscape` that replaces `author-e2e`, with one
real F2 run?

## Look at

- `docs/plans/2026-11-19-create-verify-skill.md`, Outcome: the widening
  order and the tables.
- `parts/workflow/skills/create-verify-skill/SKILL.md`.
- application-landscape's `.claude/skills/author-e2e`.

## Answer looks like

A `verify-application-landscape` skill merged in that repository, its run
recorded, and `author-e2e` folded in or kept with the reason. The next
repository in the order gets its own ticket from this one's fold.

## Resolution

gist: verify-application-landscape merged (application-landscape PR #362); author-e2e kept with a pointer.

Merged 2026-12-19 as application-landscape PR #362 (checks green, merge
commit). `create-verify-skill` produced `.claude/skills/verify-application-landscape/`
(SKILL.md, `scripts/verify.py`, 21 unit tests, three feature files: apercu,
data-objects, landscapes) and a `.gitignore` negation.

Run recorded (host load 33 to 210 throughout):

- Launch 9 to 24 s over four runs (about 4-5 CPU-s to ready); Doctor exit 0;
  the three journeys passed; the repo's own `apercu` and `data-objects` e2e
  specs passed through the fallback; `landscapes` e2e was refused as skipped
  (gated on `E2E_DEV`), as designed.
- A second Launch while up was refused with `fail:`; Cleanup left an empty
  process group, a same-named decoy alive and the state directory gone;
  SIGINT before ready (exit 130) and SIGTERM at four offsets (143) left no
  listener, state directory or pidfile.
- Evidence went to `/tmp/t17-run-lcDQ` and `/tmp/t17-final-KBep`, outside the
  worktree; `git status` there showed only the intended edits.
- A fresh agent with only the skill passed the `apercu` feature.
- 12 repairs while generating (wrong page markers, a shadowed `http`, brief
  wording, a stale 415 s cap, and similar); none in the fresh-agent run
  beyond four small wording fixes it prompted. No blockers.
- Design: the built server is used, loopback-forced by a preload, since it
  honours `AUTH_DEV=1` (it never sets `NODE_ENV`); the environment is built
  from nothing and a `.env*` file in the worktree makes Launch refuse.

Phase A's gotchas (hydration marker, French locale and Accept-Language,
cold-start reload, dev-login gating) are in the feature files: hydration in
all three, locale in apercu and landscapes, reload in the README, data-objects
and landscapes, `AUTH_DEV` in all of them.

`author-e2e` is kept: it authors Playwright specs (scout, oracle, write,
prove), where verify starts and drives the app for F2. It now points at the
new skill and no longer says dev login needs `E2E_DEV=1`.

Unverified: SIGHUP and SIGKILL of the launcher, Cleanup's reused-pid and
survivor branches, a real stall, two simultaneous Launches, the `E2E_DEV=1`
path, the paid-plan journey, whether the browser used OPFS or IndexedDB.

Next in the order: social-planner. Its ticket is not filed yet; the fold of
this ticket files it.

decided-by: agent (ADR-0080); reopen: set status = "open" in docs/programmes/follow-ups/t17-widen-verify-skill-to-application-landscape.md
