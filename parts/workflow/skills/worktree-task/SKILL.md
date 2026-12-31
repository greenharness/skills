---
name: worktree-task
description: Create or tear down a per-task git worktree, isolated from the live checkout — landing the approved plan as the first commit and running the verification loop (and, for UI, the localhost preview) before the single push. Use at the start of substantive edit/commit work in any repo, and again when that work is done.
---

# worktree-task

Standing rule (see `~/.claude/CLAUDE.md` § Git worktree isolation for agent work): do substantive edit/commit work in a per-task worktree, not the shared/live checkout — the user runs their own git activity (branch switches, commits, releases) in that same checkout concurrently, and collisions have repeatedly clobbered uncommitted work on both sides.

The convention for worktree paths: a **sibling directory** named `<repo>-wt-<slug>`, e.g. `../app-wt-toast`. Use that convention unless the user specifies otherwise.

## Args

- `args` empty, or `start <slug>` / `<slug>`: **start** mode — create a new worktree.
- `args` = `finish` / `done`: **finish** mode — rebase, push, and remove the *current* worktree (run this from inside the worktree, or pass the path).
- `args` = `cleanup <slug>` / `remove <slug>`: **cleanup** mode — abandon and remove a worktree without pushing (use for scrapped work; confirm with the user before discarding uncommitted changes).

If no slug is given in start mode, derive a short kebab-case one from the task at hand and confirm it with the user before creating the worktree.

## Start

### Start the worktree

From `<repo-root>`, for each repository the plan's `repos:` names (else the
current repository), run:

```bash
greenbelay worktree start <repo-root> <slug> --branch <branch-name> [--ticket <key>]
```

It fetches, reads the board, adds the worktree with `--no-track`, and
bootstraps dependencies frozen to the lockfile. stdout is the worktree path:
`cd` into it. Run it bare and read the exit status; never pipe it or the
board into `head` or `tail` (greenbelay refuses that as `survey-trimmed`).

- Exit 1 is the open decision: another unmerged board entry works the same
  branch or ticket, and the JSON lists it. Write one line per entry (what it
  is, the next action), read its plan or pull request, message that session
  or ask the person. Start again only when no other session works this change.
- **Message the owner the board names, never a guess.** The name in the
  board's `owner: <name> [<ref>] / <id>` line (`.owner.name` in `--json`,
  without the `[<ref>]`) is the `SendMessage` address. Send only to a name
  `ListAgents` lists, pass `notify_when_idle: true` so an exit is reported,
  and ask for a one-phrase reply (`mine, on it` / `take it over` /
  `not mine`). Re-read the branch tip before the message: a diagnosis made on
  an older commit may be stale. No owner line, or an owner not listed: ask the
  person. On 2026-12-17 a question went to a guessed session that then ended,
  and sat unread for an hour while the board's owner line named the right one.
- On any exit, read the board's "just landed" list: a commit there that
  already does this task means stop and tell the person. On exit 0 the verb
  matched no entry on this branch or ticket; a session on another branch doing
  the same change is for you to spot in that list.
- Exit 3 (fetch or board unavailable) creates nothing: run `git fetch origin`
  and `git log --oneline HEAD..origin/<default>`, say the board is a gap, and
  make the worktree with `git worktree add --no-track` from `origin/<default>`.
  The same fallback applies where greenbelay is absent.
- Pick `<branch-name>` by this repo's convention (`git branch -a`).
- After the bootstrap `git status --short` must be empty. A lockfile that
  changed means the wrong installer: undo it, never commit it. A bootstrap
  that fails is a blocker report before any edit.
- Copy gitignored inputs (an `.env`, a certificate) from the live checkout only
  when the gate names them. Never symlink `node_modules` into the worktree.
- A branch that already exists (an earlier session's worktree): run
  `git branch --unset-upstream` in it.


### Refresh the fleet pack (when the repository vendors one)

A repository that vendors the decisions pack (`.adr/packs/decisions.pack`
in its `.adr.yaml`) resolves fleet rules from that copy, and nothing tells
it when a decision changes: on 2026-09-29 every consumer was weeks behind
and none knew the `work.*` rules. The refresh rides this branch
(`guidance.generated-block-rides-the-change`), never a fleet sweep:

```bash
greentopo add --check --quiet --budget 20; rc=$?
```

Branch on `rc` (zsh: `status` is read-only, never use it as a name):

- `1` (behind, or edited): `greentopo add <the pack's source>` (the source `.adr.yaml` names), read
  the diff, `greentopo heads --write` where the repository has its own corpus,
  and commit `chore(adr): refresh the fleet pack` — before the plan commit;
- `0` (current, or unknown because GitHub was unreachable): continue;
- `2` or `3`: one line to the person, never a blocker.

### Land the plan

The approved plan is the branch's FIRST commit, before any code.

1. **Which plan.** The path this session's ExitPlanMode result gave. If this
   session approved no plan, ask the person for the path. Never pick the
   newest file in `~/.claude/plans/` — with parallel sessions, mtime is not
   task identity. **programme-run case**: a ticket agent started
   by a programme driver calls no ExitPlanMode and asks nothing. Its plan is
   the file it wrote and ran the `plan-review` skill on, in its own
   transcript; the person's approval of the programme, recorded as its
   map's `status = "approved"` (a `standing` follow-ups map runs the same
   way, and so does a map with no front matter), is the approval. That
   file is already `docs/plans/<date>-<slug>.md` in the worktree: step 3 is
   done (`greenbelay plan-panel` wrote its `plan-id`), and step 4 compares
   `greenbelay plan-sha --short` of that file, front matter and all, with
   its `body-sha`, since it is the file the panel hashed.
2. **Reuse before writing.** If `docs/plans/` already holds an `active` plan
   for this work, continue it instead of adding a second one.
3. **Write it** as `docs/plans/<approval-date>-<slug>.md` (slug: the H1,
   kebab-case, ≤5 words), with front matter per
   [plan-template.md](plan-template.md): `status: active`, `plan-id` (copied
   word for word from the approved plan-mode file), `branch`, `repos`,
   `adrs`, and `ticket: <map-repo>:<programme>/<id>` when the plan resolves
   a programme ticket this session took (step 5 claims it). Never guess a
   ticket from the plan's prose. When this repo is not the plan's home (the repo owning its
   decision), write a **pointer file** of the same name instead
   (`canonical:`, `phases:`, `status:` for this slice, and for a ticket
   plan the canonical plan's `ticket:` plus `canonical-plan-id:` holding its
   `plan-id`), and copy this
   repository's line from the canonical plan's `## Code review` section
   into the pointer's own `## Code review` section, verbatim.
   Keep every inline code span (a glob, a command, a `prop: value`) on ONE
   source line, even a long one: in a prettier-gated repository a span that
   wraps is escaped or dedented (`**/*.{ts,tsx}` became another glob), which
   changes the meaning and the `plan-sha`. Run prettier twice on the file;
   any change on the second pass, or a new `\` inside a span, means one wraps.
4. **Check its review**, before writing it:
   - **No `## Review panel` heading** (an old plan, or one the person had
     skipped): land it as it is, with a
     one-line note in its Decision log.
   - **The section is there:** the last line must be the machine comment
     with a `body-sha`. If it is not, refuse; never treat the plan as
     unreviewed.
   - **Compare the sha:** run `greenbelay plan-sha --short <source>` on
     the approved source file in `~/.claude/plans/` (the file the hook
     judged). Never run it on the landed copy, whose front matter
     `plan-sha` does not strip. It must equal `body-sha`.
   - **On a mismatch** (the body changed after its review), do not land.
     Either re-run `/plan-review` as a delta and land once it passes, or
     the person accepts it unreviewed, recorded in one Decision-log line.
   - **Where the reviews go:** move `## Full reviews (reference)` into a
     sidecar, `docs/plans/<name>.reviews.md`. Link it from a
     `📄 Full reviews:` line inside `## Review panel`, which is outside
     the reviewed body.
   - **Check the landed copy:** `greenbelay plan-sha --short <landed>`
     must still equal `body-sha`: `plan-sha` skips front matter.
   - **A linked picture** (`.svg` or `.html` in its `## Picture`): copy
     each file from beside the approved source into `docs/plans/` under
     the same name, byte for byte, refusing if a different file of that
     name exists. Then, when `~/.claude/skills/plan-picture/check.py`
     exists, it must exit 0 on the landed plan.
5. **Claim its ticket** before the commit, when the plan's front matter
   has `ticket: <map-repo>:<programme>/<id>` and no driver started this
   session (a driver claims the ticket under the session's id before it
   starts the session, so a driver-started session skips this step). Run it from inside the task
   worktree, which is how relais knows the plan there is this session's own:
   ```bash
   relais programme claim <programme> <id> --dir <plan root>/<map-repo>/docs/programmes/<programme>
   ```
   - Exit 0: go on.
   - Exit 3: another session holds the ticket. Its first stderr line names
     it (a claim, a `prog/` branch, or a plan whose `ticket:` names it).
     Commit nothing, report the holder, and message that session or ask
     the person. Never `--steal`
     unless the person says so.
   - Any other exit: report the stderr line and stop.
   - Without relais: say so in one line and go on.
   - A relais older than the board question sees only claims and `prog/`
     branches; a `could not ask greenbelay board` line means the same, and
     the claim still counts.
6. **Commit it alone** (with its sidecar): `docs(plan): <slug>`.
7. **Boundary 1.** When implementation does not start in this turn, run
   [Handoff](#handoff) now: the landed plan is the whole handoff.

Skip all of this for a change describable in one sentence: it joins the
open batch branch with no plan.

**New screen or material UI choice, on a stack with a mockup contract** (`handoff.fresh-directions-trigger`):
before implementing, run the design extension's mockup skill, when one is installed, for 2–4 directions (its
checks must pass), let the person pick through options, and commit the
picked artboard on this branch. A fix that restores an existing design
reuses the picked artboard.

## Finish

Run from inside the worktree. The steps are labelled; every "return to"
below names one of them.

- **F1. Rebase.** `git fetch origin -q && git rebase origin/main`. Resolve
  conflicts in place, never in the live checkout.
  - **A rebase does not start a new review.** Whether F4b's earlier pass
    still holds is the hook's judgement at the push, not yours: go on to F6
    and let `amont land` or `git push` answer. A push that goes through
    with `reviewed-by-patch` or `reviewed-by-patch-notes-moved` in the
    journal needed none. A refusal that names the review is an expected
    answer, not a failed check: it sends you back to F4b.
  - **A conflict in the root `CHANGELOG.md`** means a note went under
    `## Unreleased` instead of a fragment (`amont changelog new`, a file under
    `changes/`): move the note to a fragment and take main's `CHANGELOG.md`
    whole. Where `changes/` does not exist yet, a conflict that only keeps
    both sides of the release notes (the root `CHANGELOG.md`, which the
    branch already modifies, and nothing else) usually changes no line the reviewer read: launch no review,
    brief or Delta, and let the push decide. It still misses when main changed a rule file (`AGENTS.md`, `CLAUDE.md`,
    `.adr.yaml`, `.adr/`, `.claude/`), or when the resolution adds a line
    of its own (an `## Unreleased` heading put back after a release).
  - **Anything else resolved by hand** (code, tests, a rule file) changes
    the patch: run F2 again on what you touched, and expect the push to ask
    for the review it is owed.
- **F2. Verification loop**. Check
  the changed behaviour observably, against the plan's Verification section.
  When the repository has a `verify-*` skill, follow it for this check; when
  it has none and the check needs a running app, `create-verify-skill`
  writes one.
  - UI: launch the `browser-check` agent with `model: "haiku"` (failure: `agent-model-fallback`) on the local dev server (its start, login and seed
    from the `verify-*` skill's Launch and Drive, when there is one) with
    the route, viewport, theme, steps, questions and the tree block, the line
    `greenbelay tree-sha --block` prints after the last commit (the first 12
    hex characters after `sha=` are the `<sha>` the evidence is filed
    under); it opens
    the changed route, exercises the interaction (click, type, mobile width),
    reads console and network, and files screenshots under
    `attestations/<sha>/`. A commit after the check changes the tree, so run
    the check again before the push: greenbelay's `push-browser-check` gate
    reads the report bound to the pushed tree, and an older one does not
    count. Read only its report: the screenshots stay out of
    this session, and a debug probe (a shot taken to see what the page
    does) is never read back: it is a `browser-check` question, asked with
    named properties. Done when the report answers every question and every path
    it lists exists. Where a picked artboard exists (`handoff.prove-fidelity`),
    name in the brief the elements and properties to measure; compare the
    measured values to the artboard yourself, open one screenshot beside it
    for what numbers cannot show, and list every difference BEFORE the guide: fix each, or name it
    `deliberate: <reason>`. When accessibility seems to need a design
    change, look first for a fix that keeps the design (an `sr-only`
    copy, aria, a live region outside the control).
  - Non-UI: a piloted run — the CLI on a real input, the
    service plus requests, an operator on kind, `kustomize build` /
    `flux diff`. A focused test can be the check for a library, test-only
    or docs change; a green general suite alone never is.
  - Budget: one attempt plus at most 3 repairs of the same failure, then
    stop and report without pushing. Missing credentials or infrastructure
    is a blocker report, not a fix. Changes the person asks for do not
    count against the budget.
  - A verify skill's `fail: overloaded:` verdict (exit 75) is a blocker
    report too, not a repair and not counted against the budget: do not
    push, and run F2 again once the load falls. A third `overloaded` in a
    row is reported as a failure to the person, not waited out again.
- **F3. Record.** In the plan: input → expected → actual per check, tick
  the phases, append Decision log / Outcome. Set `status: done` only if
  verification passed AND this PR implements the last phase. Record only
  what was observed before the push: never a "pending" row for CI, the
  merge or a release — those live in the PR checks and the tag
 . Offer to turn
  a lasting decision into an ADR in this same PR
 . Screenshots and raw output go
  OUTSIDE the worktree (`~/.claude/greenbelay/attestations/<sha>/`).
  They last 30 days unless a plan cites them as `attestations/<name>` or
  the directory holds a `.keep`; then they move to `.trash-<secs>-<name>`
  for 7 days (`greenbelay attestations` lists what stays and why).
- **F4. Commit.** Where amont is installed this commit IS the project gate
  (the gate runs the tests at pre-commit); only a repo without amont runs a
  separate `make check` or equivalent here. Commit with
  `greengate commit <path>… -m <subject>`: it stages only the paths you name,
  proves HEAD moved and prints the sha. Run `git status` first to choose the
  paths, and give the subject yourself. Exit 10 refused before staging: fix
  what it names. 11 a hook rejected it (paths stay staged): fix the finding
  and run it again. 12 HEAD did not advance: inspect `git log` and the index
  before anything else. Run `amont agents-md` yourself and name its block.
- **F4b. Implementation review** (skipped
  when the branch carries no plan). One independent reviewer reads the
  diff against the plan and the active rules. The greenbelay
  `implementation-review` hook checks at the push that it happened for
  the tree being pushed, so run it after F4, on the committed tree. The
  session that pushes launches the reviewers itself, whether it is the main
  session or an agent: from greenbelay 6.7.0 the hook also reads the
  session's side transcript (`<session>/subagents/*.jsonl`), so an agent's
  own review counts for the tree it binds. A programme ticket agent runs
  this whole step itself; its driver never reviews for it.
  1. Post `📍 <project>: implementation review, round 1, about 2 min.`
  2. Build the brief with one command, in the worktree (the pack refreshed
     at Start), never by hand (a hand-built brief once carried
     rule statements only, and the reviewer passed a placeholder name):
     ```bash
     greenbelay review-brief --plan <landed plan> > <scratch>/brief.md
     ```
     It prints, in order:
     - the `<<<TREE repo=… sha=…>>>` block (the same as `tree-sha --block`:
       `HEAD` without `docs/plans/`) and a `<<<RULES sha=…>>>` line;
     - the `<<<CANDIDATES sha=… n=…>>>` block (from greenspotter):
       one line per candidate line the diff adds, ending
       `<<<END CANDIDATES>>>`, or `<<<CANDIDATES unavailable>>>` when greenspotter
       could not run;
     - the plan's Verification section;
     - the diff stat, and the full diff under 60 KB;
     - the code rules in full;
     - the constraint index;
     - the decisions that apply to the changed paths, each resolved;
     - a `## Candidates` section with each candidate's pattern and line;
     - the plan's Non-goals;
     - in the plan section, the plan's `## Code review` line for this
       repository (`Declared code review for <repo>: …`).

     For a pointer plan, pass the canonical plan's path. The merge-base is
     the remote's default branch; pass `--base <ref>` for a stacked branch.
     Exit 1 means the repository or its base could not be read: pass
     `--base <ref>` (a stacked or local-only branch). Exit 3 means greentopo
     failed and nothing was printed; fix greentopo, never hand-build the brief
     instead. A repository with no `.adr.yaml` has no decided code rules:
     the brief says so and carries no RULES line.
  2b. **Interface review** (advisory; skipped unless the diff touches the
     repository's UI). Trigger: the `ui` areas from `greentopo traits`, matched
     against `git diff --name-only <base>..HEAD`; no match, no step. Build
     one brief for the `interface-review` agent: the base sha, the scope
     block, the `greentopo traits` output, the `greentopo resolve` output for the ui
     and design-system keys (it answers at the repository's declared
     `in_scopes`; no hand-typed `--scope`), with the
     exemption list of `design-system.every-measure-is-a-token`, the full
     diff (no 60 KB cut)
     and the removed lines of `git diff -U0 <base>..HEAD`. Launch it in
     the same message as step 3's `implementation-review` launch, so the
     two run in parallel. Findings are advisory:
     each is fixed or recorded `deliberate: <reason>` under a separate
     `## Interface review` section of the plan. There is no hook gate, no
     Overrule question and no Delta round of its own. Interface fixes land
     before the closing commit; a fix that changes code returns to F1, and
     the implementation-review pass on the new tree is its Delta. When the
     plan's `## Code review` declares `ui-design`, interface-review is that
     profile instead (step 2c), gated, and this advisory launch is skipped.
  2c. **Code-review profiles** (skipped when the plan has no
     `## Code review` section, or its line for this repository is
     `none — …`). For each profile the line declares, build its brief:
     ```bash
     greenbelay review-brief --profile <role> --plan <landed plan> > <scratch>/brief-<role>.md
     ```
     It carries the TREE and RULES lines, `Profile: <role>` and the judge
     rules that profile reviews, and no candidates: candidates are
     implementation-review's alone. The agent is `code-review-<role>`; for
     `lang:<x>` it is `code-review-language`, for `ui-design` it is
     `interface-review` with step 2b's inputs added to its brief. Each
     prompt carries, in order: the TREE line verbatim; `Round 1.`; the
     RULES line verbatim; `Profile: <role>` (exactly one, matching the
     agent: the hook counts nothing else); the brief's path with "read it
     in full" (the brief is long, and a path keeps the prompt small; the
     hook reads the `Profile:` line and the TREE block only from the
     prompt's header, the lines before any heading, fence or diff, so they
     must come before any pasted text); "Read the plan and the diff. Open at most 10 more
     files or 1,500 lines. Follow your output contract." The push hook
     refuses a push that misses a declared profile, naming the agent to
     launch.
     Every review launch carries its seat's `preferred-model` as `model`:
     `model: "sonnet"` for a `code-review-*` profile in step 2c, and
     `model: "opus"` for `interface-review` (step 2b, or as the `ui-design`
     profile in 2c) and `implementation-review` (step 3). When one fails
     because that model is unavailable, follow `agent-model-fallback`:
     relaunch the same agent once with no `model`, with the same prompt, TREE
     line and `Profile:` line. Record `<model> → root` on its line in step 5.
  3. Launch the `implementation-review` agent once, in the foreground,
     with, in order: the TREE line verbatim; `Round 1.`; the RULES line
     verbatim (the push check journals a review whose prompt lacks it, or
     carries a stale one); the CANDIDATES block verbatim, from its first
     line to `<<<END CANDIDATES>>>` (the push check reads the ids from the
     prompt, not from a file); the brief, inline or as its path with "read
     it in full" (an inline brief repeats these lines at its top; leave
     them); when the block lists any id, "Your result must carry a
     `Candidates:` block ruling on every listed id";
     "Read the plan and the diff. Open at most 10 more files or 1,500
     lines. Follow your output contract." A background launch counts only
     after its completion notification. Launch it in ONE message with every
     step 2c profile, so they all run in parallel.
  4. Post `returned: <verdict> (<tokens>, <seconds>)`, one line per
     reviewer as each returns (`k/N returned: <role> <verdict> …`).
     A background reviewer's `<result>` arrives HTML-escaped in its
     notification (the harness does it; a foreground result is already raw): before copying text from it into a fix, a patch or
     the plan, unescape `&lt;` to `<`, `&gt;` to `>`, then `&amp;` to `&`,
     `&amp;` last.
  5. Record it in the plan under `## Implementation review`, one line per
     reviewer and at most 5 lines in all, about 20 words each, verdict
     first: the verdict; findings fixed;
     findings kept as `deliberate: <reason>`; tokens and seconds. This is
     the branch's **closing commit**,
     the counterpart of the plan commit that opened it: in the same commit
     set `status: done` (or keep `active` and name the next phase), with
     every Verification row holding its observed result and none pending.
     Commit `docs(plan): <slug>, done` (or `…, phase N`). The canonical
     tree does not change, so the review stays bound. It stays the LAST
     commit: anything committed after it (a CI fix) returns to F1, and the
     closing commit is made again on top.
  6. `approve`, or `approve-with-changes` with every finding fixed or
     named deliberate: continue to F5. A fix that changes code returns to
     F1, and the **second** pass through F4b is the `Delta`: a fresh block
     for the new tree, `Delta.`, the RULES line (absent in a repository
     with no `.adr.yaml`) and the CANDIDATES block from a fresh
     `review-brief`, the round-1 findings, the diff since,
     "answer resolved / not resolved / new blocker for each". The Delta may
     resume the same reviewer with `SendMessage` (the block first in the
     message) instead of a fresh launch: the hook counts a resumed round on
     its new tree. Prefer a **fresh, small** launch
     per seat with `greenbelay review-brief --interdiff <head>
     [--profile <role>]` (the stale line names
     `<head>`): the headers plus only what changed, instead of resuming a
     50-80k-token context. Never assert in prose that something is
     unchanged; the interdiff shows it. When it refuses (rules changed,
     60 KB or more), build the full brief. Among the step 2c profiles, one
     that said `rework` or `approve-with-changes` re-runs as a Delta too;
     one that said `approve` keeps its pass when the hook can carry it: the
     same landed plan and `## Code review` line, its reviewed commit an
     ancestor of the pushed one after the merge-base, and
     implementation-review passed the new tree. A rebase carries nothing by
     ancestry, so its profiles re-run unless the hook carries the pass: the
     branch patch is unchanged and no rule file moved (journalled
     `reviewed-by-patch`), or, with no rule file moved, only the root
     `CHANGELOG.md`'s context moved (journalled
     `reviewed-by-patch-notes-moved`). The same carry covers
     `implementation-review` itself: then no round and no delta is due. Never
     launch a round to find out whether a pass carries; the push answers (F1).
     A resumed profile round may omit its `Profile:` line; it keeps its
     launch's.
     **A Delta's `approve-with-changes` ends the rounds**, for each seat:
     its findings never start a round 1. Each round's fixes land as one
     commit, so the gate runs once per round (a lone wording fix is its
     own commit). A wording finding rides with another fix when there is
     one; else it is fixed when the comment states something false, and
     recorded `deliberate: wording, after the Delta` when it is style or
     placement. Every fix of a Delta's findings gets the **confirming
     Delta**: one more Delta on `review-brief --interdiff <head>`, never a
     fresh round 1, and the one exception to the bound below. Nothing
     fixed after it is reviewed again, so any finding it raises beyond
     cosmetic style or placement (a `rework`, a missed case, a defect in
     code, a comment, documentation or an instruction: a doctest, a
     directive, a false claim) goes to the person with the marked question
     below. A cosmetic finding is named deliberate, or the plan text is
     corrected (`docs/plans/` only): it starts no pass.
     A fix confined to `docs/plans/` needs no pass at all: the push
     carries the review by patch, and the commit gate and CI skip a
     plan-only tree. A comment-only code fix still changes the patch and runs
     the gate, since a comment can be a doctest or a directive. There is no
     third pass: a `rework` that survives the Delta goes to the person with
     a **marked** AskUserQuestion — its text starts with
     `[implementation-review <repo>@<sha64>]` (the full id from
     `tree-sha`), or `[implementation-review <repo>@<sha64> profile=<role>]`
     for a profile's rework, its options are exactly `Overrule`, `Fix`, `Hold`, with
     both positions stated and `answers` never pre-filled. `Overrule` is
     recorded by the hook itself and in the plan as `deliberate:
     overruled — <reason>`; `Fix` returns to F1 and the next F4b is a
     fresh round 1; `Hold` stops without pushing.
  - Never write under `~/.claude/greenbelay/implementation-review/`: the
    hook alone writes a pass file, and refuses a Write, Edit or Bash there.
- **F5.** If the SHA to push differs from the verified tree in more than
  the plan commit, return to F2.
- **F6. Non-UI push.** First, in the same turn, `git rev-parse --abbrev-ref @{u}`:
  it must fail (no upstream) or name `origin/<branch>`. Any other answer
  (`origin/main`, `origin/dev`) would make the land a push to the default
  branch: run `git branch --unset-upstream` first. Then land the branch: `amont land --json`, alone in its
  command (or after one `cd <worktree> &&`), in the foreground. From amont
  2.0 it runs every push gate the push owes before git connects, then
  pushes; below 2.0, run `amont rehearse --wait` first. Exit 0 is the proof:
  the remote branch is the sha it pushed. Exit 4 means the remote accepted
  the push but shows another sha: read `remote_after` before anything else.
  1 is refused (a gate failed before the push, or the push was refused;
  nothing was pushed). 3 is unreachable (nothing pushed) or unverified (the push
  was accepted but could not be read back): run the `git ls-remote` that
  land prints before landing again. 5 is `answer-needed` (greengate 6.9 or
  later; `amont` is its alias): a blocking `test-selected` asks which tests cover the change, and
  nothing was pushed. Answer in `.greengate/test-selection.md` as the
  `## Answer` section of `.greengate/test-selection-request.md` says: the
  tests the selection missed, or `none` only when it covers the change.
  Then run the same `amont land --json` again (`--tag` kept, as its last
  stderr line says), bare and never through `tail`. Never land again before answering: it exits 5
  again. A second 5 after an answer gets one fix from the rewritten
  request; a third holds the work for the person. The push guards judge a land as they
  judge a `git push`, but only in that shape; any other shape is held
  under deny. Where amont or greenbelay is missing, or `amont --version`
  is below 1.54 (the guards would not
  see the land), push as before: `git push -u origin <branch>` bare,
  confirmed with `git ls-remote origin refs/heads/<branch>`; with amont 2.0
  or later there, run `amont rehearse --wait` first, as its own command, or
  that bare push is refused (`push refused: … have not run on`). Then open ONE
  pull request whose body carries the verification record.
- **F7. UI push** (the push carries interface changes in a repository with a
  user interface). The person works
  on several projects at once and will not remember where this one stood.
  **Never ask for an approval without a guide.** A programme ticket agent
  has no person to ask, and needs none: the person's approval of
  the programme covers its tickets' previews. It runs steps 1–3 and the cold
  load in 3b, compares every existing screen against the base, puts the
  guide, the screenshots, the comparison and a one-line text summary of the
  differences in the PR body, and pushes as in F6. The hook passes the push
  when the branch's plan names its open ticket (`ticket:`) of an approved,
  standing or legacy (no status block) map, and journals `programme`. It asks nothing and holds
  nothing for a preview; a hold the hook still prints names its cause and
  fix on stderr (a map still `proposed`, a closed ticket, a ticket whose
  `repos` omits this repository): fix that, never ask.
  0. **Planned evidence**. A programme ticket takes the programme pass
     above instead; this step is for a plan the person approved through
     ExitPlanMode.
     If the plan approved through ExitPlanMode has, in its body, a
     `## Preview` section whose first non-empty line starts with
     `evidence:`, do steps 1–3 (server, screenshots, guide; not 3b),
     compare every existing screen against the base, and put the
     guide, screenshots and comparison in the PR body. Ask nothing, then push
     as in F6: the hook passes the push and journals `evidence`. If the
     comparison shows a visible change the plan did not decide, the
     exemption lapses: run steps 1–7 as usual. The hook still holds the push,
     so ask as usual, when the section was added after the plan's first
     commit, the branch carries only a pointer plan (`canonical:`), the plan
     landed on main before the branch, the base ref is missing, or the push
     touches screens drawn from a picked mockup.
  1. Dependencies are already there from the Start bootstrap; re-run that
     step only if the rebase in F1 changed the lockfile. Start the dev
     server on a free port and keep it up until the person answers (on a
     programme ticket, until the push).
  2. **Screenshots.** Take `before.jpg` from `origin/main`'s build or from a
     step taken earlier, and `after.jpg` from this commit, at the same route
     and state. Put them in `~/.claude/greenbelay/attestations/<sha>/`,
     where `<sha>` is the first 12 hex characters after `sha=` in a
     `greenbelay tree-sha --block` run now, at the start of F7, for the
     commit being pushed (3b reuses that line, so one commit's evidence sits
     in one directory; a commit after this step means running step 2 and 3b
     again),
     outside the worktree. **Measure before reading:** run `cmp before.jpg
     after.jpg` (or a `browser-check` with named properties) first, and open
     at most one pair, only for what numbers cannot show on a picked
     artboard. Never open a debug probe.
  3. **Write the guide** in that directory as `guide.md`, from
     [preview-guide-template.md](preview-guide-template.md). Fill every
     section:
     - Where we are;
     - What you should see;
     - Try it: numbered steps, the exact URL, each click named by its visible
       label and position, and after each step what should appear;
     - Reference;
     - Already checked.
     Write it for someone who has not seen this session.
  3b. **Cold load before register.** The person's browser has none of the
     agent's logins, and the page they get must show the change without
     them: a guide once said "signed in" for a state only the agent's own
     browser had, and the person approved a page they could not see. Skip
     3b on the step 0 evidence path, and when `cmp before.jpg after.jpg`
     says the pair is byte-identical: the `unchanged` path asks nothing and
     stays as it is. A fallback to steps 5–7 (the hook journals
     `unchanged-skipped`, or holds a step 0 push) runs 3b first.
     Launch `browser-check` (`model: "haiku"`; failure:
     `agent-model-fallback`) on the exact URL step 5 will open, with the
     tree block step 2 took for the commit being pushed (never F2's: a
     review fix after F2 changed the tree). The caller's
     brief to it says to open the page with `new_page` and an
     `isolatedContext` of a fresh name, never in the default context: that
     one keeps an earlier agent's login across runs (measured: a cold load
     after another agent's sign-in showed the signed-in page). It reports,
     as measured facts, the script-visible cookies and storage it holds for
     the origin after the load, the final URL, whether a sign-in form or
     login route is showing, and whether the text or element "What you
     should see" names is on the page. HttpOnly cookies are not
     script-visible: the isolated context, not this report, is what makes
     the load cold.
     - **A wall is the agent's to fix, outside the commit.** Change only the
       running preview: seed a throwaway account in the dev data, start the
       server with the repository's existing dev-login switch, or pick a
       route that renders the change signed-out. With a throwaway account the
       cold load signs in with exactly the credentials "Try it" step 1
       gives. Never a code change (it returns to F1, and a committed
       auto-login ships an auth bypass), and never a session token in the
       URL, the guide or the PR body. Two rounds at most.
     - **On a programme ticket**, a wall that stays after two rounds asks
       nothing and takes none of the branches below: record what the cold
       load showed in the guide and the PR. A login the agent cannot provide
       is the secret hold (the ticket is held, and the driver lists it); an
       ordinary defect returns to F1.
     - **Still a wall after two rounds, or a fix that needs code:** ask the
       person one unmarked question: the preview needs a login the agent
       cannot provide, with what the cold load showed. Options: `I'll sign in
       or give a login`, `Skip the page, review the PR evidence`, `Hold`. It
       carries no `[preview` marker and names no localhost URL
       (`ask-unopened-page` would otherwise require a fresh open before step
       6). It comes before step 4, so no registration is pending; on a fallback
       the answer lapses the earlier one. Then, by answer:
       - `I'll sign in or give a login`: put that sign-in in "Try it" step 1
         and run 3b again with it (a round past the two). If it passes,
         steps 4–6, registering again. If the wall stays (a login typed into
         their own browser is invisible to the isolated context, and a given
         login can be wrong), ask once more with only `Skip the page, review
         the PR evidence` and `Hold`, and follow that answer's branch;
       - `Skip the page, review the PR evidence`: skip step 5, register
         (step 4), and word the marked question to name no URL and point to
         the PR evidence;
       - `Hold` stops.
     - "Try it" step 1 of the guide says what sign-in the page needs and how
       it was provided; it never says "signed in" for a state only the
       agent's browser had.
  4. **Register it** in the foreground, as the last command of its Bash call
     (anything joined by `&&` or `;` may come before it; never pipe it,
     redirect it or put it in `$(…)`):
     `greenbelay preview register --url <url> --guide <that guide.md> --open`
     It refuses an incomplete guide. `--open` opens the rendered guide page
     in the person's browser.
     Its JSON prints `question_prefix` (`[preview <id>] <label>`): the
     question in step 6 starts with it, verbatim. A register that did not
     bind says so right after it runs; run the command it prints.
     When it prints `"unchanged": true`, the guide's one before/after pair
     is byte-identical, and the hook approves the preview when it binds
     it, if the files still match. Skip steps 5 and 6, put the guide and
     both screenshots in the PR body, and push as in F6; say so in one
     line. If the push is still held, or the hook journals
     `unchanged-skipped`, run 3b, then steps 5 to 7. This holds only for
     the real pair of step 2: `before` from the base build (not an earlier
     step's shot), `after` from this commit, at the same route and state.
     Never copy one shot onto the other; every `unchanged` approval is
     journalled and audited.
  5. **Open the app for them in their own browser**: `greenbelay open
     '<url>'`, alone in its command (the machine's opener,
     `greenbelay.opener`), with the URL
     deep-linked to the state step 1 of "Try it" reaches where a route or
     query can carry it. When the question in step 6 names this URL, the
     `ask-unopened-page` hook refuses it until this open ran. Never open the
     person's page with chrome-devtools MCP, Playwright or any headless or
     automation Chrome: that window is the agent's, it lives in a separate
     profile and the person does not see it, or sees it as a stray window.
     Those tools are for the agent's own checks only. When the state needs
     clicks a URL cannot carry, open the URL and let step 1 of "Try it" say
     the click. Say what was opened.
  6. **Print the brief in the terminal**: the guide's sections, short. Then,
     in the SAME turn, ask ONE marked question with AskUserQuestion, only
     when 3b passed, was skipped by its own rule, or the person chose `Skip
     the page`:
     - its text begins with the register's `question_prefix`, verbatim,
       then the project and the one-line change (the id in the marker is
       what binds; it starts with the commit's short sha);
     - options exactly `Approve`, `Request changes`, `Hold`, with no
       "(Recommended)" suffix;
     - never pre-fill `answers`.
  7. On `Approve` (or the person typing `approve`/`ship`/`lgtm`/`looks
     good` as the next prompt), push as in F6. On `Request changes`, apply
     what the person describes, then return to F1. On no answer, wait with
     the server up.
  - An approval given before the person had a guide is not informed. Hold
    the push, give the guide, and ask again.
- **F8.** Any code change after F4 returns to F1. A rebase returns to F1
  only to run F2 again when its conflict resolution touched something beyond
  `CHANGELOG.md` and the note moved into `changes/`; the review follows the hook's answer at the push (F1). A
  user-visible change records its release note as a fragment, `amont
  changelog new` (amont 6.3.1 or later; a file under `changes/`), never as an
  edit under `## Unreleased`; a release collects the fragments.
- **F9. Merge on green**. Do not stop at an open pull
  request, and do not ask: run the `merge-when-green` skill on every
  implementation PR this finish opened. It merges once every check on the
  head has completed with success, and only when all of these hold:
  - the F4b review is `approve`, or `approve-with-changes` with every
    finding fixed or named deliberate;
  - any `merge-after: <repo>#<n>` in the PR body has merged, with its
    release out when it names one;
  - the person has not said to hold it.

  A red check is a failure under the F2 budget. Read the log, fix it in this
  worktree, and return to F1; the next F4b is a fresh round 1 on the new
  tree. Keep the worktree until the merge, for exactly this.

  A PR that must wait for a release, or for another PR, stays open with its
  `merge-after:` line, and the report says what it waits for. Never cut the
  release yourself.
- **F10. Teardown: required, and the finish is not done without it.** Run it
  after the merge in F9, or once the push succeeds (`amont land` exit 0,
  or `git ls-remote` after a `git push`) for a PR that F9 left open. It is never "cleanup for
  later": skipping it has left merged worktrees behind.
  1. Remove this worktree from the **primary** checkout, never from inside
     itself. First `cd <repo-root>`, in its own call, when the session's
     working directory is this worktree: relais spawns its worker with the
     session's cwd, so removing that directory makes every spawn fail with
     `ENOENT` and a live run is marked `mod_gone` (seen 2026-11-07).
     ```bash
     greenbelay worktree finish <worktree-path>
     ```
     It removes only merged, clean, unowned work and never uses `--force`;
     exit 1 names what it judged unsafe (an untracked file, an unpushed
     commit, a PR not yet merged). For a PR F9 left open, whose commits are
     pushed and whose clean tree you keep, use `finish --abandon` (it needs a
     clean tree, every commit on a remote and no owner) or keep the worktree
     and say so. Inspect the rest before deciding; do not force. If an orphan lease
     already holds a worktree, continue in a fresh one on a new branch.
  2. Sweep the other worktrees in this repo. A merged PR elsewhere does not
     clean itself up. Run it from the primary checkout: after step 1 the
     shell's cwd can be the worktree just removed.
     ```bash
     cd <repo-root> && python3 ~/.claude/skills/worktree-sweep/sweep.py --repo <repo> --apply
     ```
     It removes only worktrees that are clean, fully pushed, merged and
     contained in a release tag, and leaves anything it cannot verify. It
     also stops the language servers (rust-analyzer, gopls, pyright, the
     TypeScript server) of every checkout that no longer exists, the one
     removed in step 1 included. See the `worktree-sweep` skill.
  3. In the report, say what was removed and what the sweep kept, one line
     each.
  4. End the report with the plan's `### 🧑 Your steps` block, as its last
     lines before the handoff line of step 5, under `Your steps (the agent cannot run these):`, one numbered
     line per step in the form ``N. `command` — because <why>``.
     - **Which plan.** For a pointer plan (`canonical:`), read the block from
       the plan `canonical:` names: a pointer never holds it.
     - **When.** Read it before step 1 removes the worktree, or later with
       `git show <branch>:<plan path>`; a PR F9 left open has the plan only
       on its branch.
     - **What counts**, as `plan-panel` counts it: each top-level `- ` line
       of the block is a step, a `- [ ]` line included; a `* ` bullet and an
       indented line are not. Skip fenced lines. The block stops at the next
       heading, or at a `Phase N` or 🧑 decision item. The number of lines
       you print equals `plan-panel`'s `steps:N` for that plan.
     - With no block, or an empty one, the block is the single line
       `Your steps: none.`, before the handoff line.
       When the plan cannot be read (a missing file, or a `git show` that
       fails), print `Your steps: unknown (plan not readable at <path>)`,
       never `none`.
  5. **Boundary 2.** Run [Handoff](#handoff). Its line comes after the
     Your steps block and ends the report.

- One implementation pull request per repo per plan; F9 merges it with the `merge-when-green` skill. That skill's step 6 fast-forwards the live checkout after the merge, so this finish does not touch it: before the merge there is nothing new on `origin/main` to bring in.
- A release (`tag-release`) ends with the same sweep, because a worktree becomes sweepable only once its PR is in a release tag.

No release unless the person asks for one.

## Handoff

A session ends at a boundary with its state in the repository, so that a
`/clear` loses nothing. Run this without being asked: the person does not
type "write the handoff".

### Follow-ups go to the inbox, at any time

When you notice work that is not this task, append one line, under 512
bytes, with a single `>>`. The inbox is one per repository, shared by its
worktrees, and never committed:

```bash
d=$(git rev-parse --path-format=absolute --git-common-dir) &&
  inbox="$d/greenharness/inbox.md" &&
  s8=$(printf %s "${CLAUDE_CODE_SESSION_ID:-nosession}" | cut -c1-8) &&
  mkdir -p "${inbox%/*}" &&
  printf '%s %s %s\n' "$(date +%F)" "$s8" '<text>' >> "$inbox"
```

- `<text>` may start with `due=YYYY-MM-DD`, and names the repository when
  the follow-up is about another one. It is single-quoted: write a `'` in
  it as `'\''`.
- Shell variables do not survive between tool calls: recompute `inbox`
  and `s8` with the first three lines in every command that uses them.
- Without a session id the line carries `nosessio`. Such a line is never
  filed as anyone's own, only as an orphan.

### When

At each of these boundaries:

1. the plan has landed and implementation does not start in this turn
   (Land the plan, step 7);
2. the PR has merged and the worktree is torn down (F10 step 5);
3. a programme ticket is closed and its PR merged;
4. a release is verified and swept (`tag-release`);
5. a **size boundary**: the context is past about 400k mid-phase, when a
   hook or the person says so. Follow
   [Steps at a size boundary](#steps-at-a-size-boundary-mid-phase), not
   the Steps below.

Only when nothing of **this session** is in flight. Other sessions'
worktrees and runs do not count. At a size boundary only the second and
third items hold: its task worktree, with its uncommitted edits, unpushed
commits and open PR, is the state the handoff names. A PR whose checks
are still being polled is a poll, so it blocks. At the other boundaries,
all of these hold:

- its worktrees have no uncommitted or unpushed work (at boundary 1, the
  plan commit may be unpushed);
- after step 0's sweep, none of its background tasks, polls or relais runs
  is still running or waiting on a decision;
- no question to the person is unanswered;
- no worktree it made is left to tear down (boundary 1's own excepted);
- no PR of its own is open. A PR that F9 left waiting on a `merge-after:`
  is in flight: write the handoff, naming what it waits for, but print no
  line.

If anything is in flight, say what it is and print no handoff line.

### Steps

0. **Stop what this session left running.** A `/clear` does not stop this
   session's tasks: they run on with nothing watching them, and the next
   session opens with "didn't finish before the previous session ended".
   - List this session's own tasks from its transcript: each `Agent`
     launch, each Bash call with `run_in_background`, each Monitor, whose
     completion notification has not arrived, and each agent or teammate
     that answered but may still be idle or waiting. Other sessions' tasks
     are not yours.
   - Decide each from what the session knows:
     - its result is still needed (a land, a merge poll, a relais run, an
       agent whose answer the handoff depends on): it is in flight. Say
       what it is and print no clear line;
     - it is not needed (superseded, a Monitor or poll whose answer
       arrived, an agent that already answered, the dev server of a
       finished preview): `TaskStop` it;
     - a stop that fails, or a task it cannot judge: in flight, as above.
   - A task that may hold uncommitted work in a worktree this session made
     is in flight until that worktree is clean: a stop would cut the work
     short.
   - For a task judged not needed, when unsure whether its id is still
     live, `TaskStop` it: an id that is gone answers `No task found`, which
     is not a failure.
   - Run the sweep again just before step 4: step 3 can start a merge poll
     for a docs PR.
   - One line in the answer, covering both sweeps, names what was stopped
     (`stopped: <id> <what>, …`), or `stopped: none`. It comes before the
     clear line, never after it.
1. **File the inbox** of every repository this session touched. Skip a
   repository with no `inbox.md` and no leftover `.filing` file.
   - First take the inbox atomically, when `inbox.md` exists, in the same
     command as the three lines that set `inbox` and `s8`:
     ```bash
     take="${inbox%.md}.$s8.$$.filing" && mv "$inbox" "$take" &&
       touch "$take" && printf '%s\n' "$take"
     ```
     The name is this shell's own, so it never overwrites another take, and
     appenders start a new file, so no two sessions file the same line.
     `touch` dates the take when it is made (`mv` keeps the last append's
     time), which the age test below relies on. `$$` changes with every
     tool call: use the printed path, as written, in every later command.
   - Read the taken file. Also read the takes a dead session left behind:
     `find "${inbox%/*}" -name 'inbox.*.filing' -mtime +0` lists those
     taken more than a day ago. A younger one is another session still
     filing, so leave it.
   - File the lines that carry this session's id, and every line dated two
     or more days before today (an orphan: its session is gone).
   - Each filed line becomes a `task` ticket, `mode = "afk"`, in the
     plan's programme map, or else in this repository's
     `docs/programmes/follow-ups/` (write its `map.md` on first use).
     That `map.md` begins with three front matter lines: `+++`,
     `status = "standing"`, `+++`. An existing one without front matter
     gets the same three lines when you file into it.
   - Create the ticket with relais, which reserves its id on the remote
     before it writes the file. Never pick an id yourself, and never
     number from a tree:
     ```bash
     relais programme new-ticket <slug> --name '<name>' --type task --mode afk [--due YYYY-MM-DD]
     ```
     - Exit 0: stdout is `<pair>\t<path>`. Fill the file's `## Question`,
       `## Look at` and `## Answer looks like` from the line.
     - Exit 23: the remote cannot be reached and nothing was written. The
       line stays unfiled: append it back below.
     - Exit 8: the map is not open (`proposed`, `abandoned` or `done`) and
       nothing was written. File into `docs/programmes/follow-ups/`
       instead, or append the line back.
     - Exit 1 (the remote refused, or no free id after 20 tries) or any
       other nonzero exit: report its stderr line, and append the line
       back.
   - Append each line not filed back to `inbox.md`, one `>>` each, then
     delete your own take and the leftovers you read, nothing else.
     `relais programme check --with-ref origin/main <dir>` exits 0. An
     `unverified` warning is not a pass: run
     `git fetch origin '+refs/programmes/ids/*:refs/programmes/ids/*'`
     and check again. A ticket it reports as never allocated is renamed
     with `relais programme rename-ticket <slug> <stem>`.
2. **Write the handoff** into the repository, never into memory or a file
   outside it.
   - **In a programme:** replace the map's `## Handoff` section (between
     Decisions so far and Not yet specified; never a second one). It holds
     the date and the boundary; what is done and what merged; the live
     state; what is next, in order, by ticket name; accepted gaps and
     lessons; and the plan's Your steps when it has any, so a clear does
     not lose them.
   - **Without a programme:** the plan is the handoff. Check that its next
     open phase, or its Outcome, states the next action.
3. **Land it** with the change it describes: in the ticket's closing
   commit, or the plan's last commit, before that PR merges. Only what the
   merge itself reveals goes in one docs PR afterwards, merged with the
   `merge-when-green` skill; the line waits for that merge.
4. **End the answer with the line**, as its last line, with nothing after
   it:

   ```
   safe to /clear; next: `<prompt>`
   ```

   - The backticks around the prompt are part of the line: the clear-relay
     plugin arms on nothing else, and a bare prompt fails silently.
   - The prompt is one line, not empty, at most 2,000 characters, with no
     backtick inside it.
   - It is what a fresh session needs to resume: for example
     `implement docs/plans/<file> in <repo>`.
   - **In a programme the role decides the line.** A session a driver
     started is a ticket session: it reports to the driver (`DONE <PR>` or
     `HELD <reason>`) and ends with no clear line. A session the person
     started in the programme is the driver: it names the programme's drive,
     never one ticket. Run
     `relais programme next --from <repo>:<programme>`. It reserves nothing:
     the driver's claim is the arbiter.
     - Exit 0: its stdout is `<repo> <slug> drive`, a tab, then the ready
       ticket ids. The prompt is `resume <repo> <slug> drive: <ids>`, and the
       whole line reads
       ``safe to /clear; next: `resume <repo> <slug> drive: <ids>` ``.
     - Exit 22: nothing is startable in this programme. `next` printed a
       `parked: …` line first on stdout (`parked: next due <date>` or
       `parked: nothing due`). End with `safe to /clear; ` followed by that
       line, for example `safe to /clear; parked: next due 2026-11-24`,
       instead of a `next:` line. The relay submits nothing on it. When it
       also printed `ready elsewhere: <repo>:<slug> (<n> ready)` lines, name
       those programmes for the person just above the parked line and start
       none of them: starting another programme is the person's call.
     - Any other exit: say relais's stderr line, print no clear line, and
       never fall back to an open-ended prompt.
     - Without relais: name the map's own next ticket, or park. Never name
       another programme from memory.
   - When the next step is the person's, park: the map's Handoff already
     carries the person's steps.
   - A clear-relay plugin, when installed, clears and submits the prompt
     after a countdown the person can stop. Without it, the person types
     `/clear` and pastes the prompt.

### Steps at a size boundary (mid-phase)

The phase is not done: the handoff carries the step underway and what the
session learned, so the next session continues it rather than starting
over.

1. **File no inbox.** Its lines wait for the next boundary that is not a
   size boundary.
2. **Keep uncommitted edits as they are.** Make no WIP commit: half-done
   code would go through the pre-commit gates. The task worktree survives a
   `/clear`; the handoff lists the edits.
3. **Write the handoff** into the repository, never into memory:
   - **In a programme:** the ticket's own `## Handoff` section, in the
     ticket file on its `prog/<slug>/<id>` branch. Never the map's shared
     section: tickets run in parallel, and one shared section would be
     overwritten and conflict at merge.
   - **Otherwise:** a `## Handoff` section in the plan, replaced each time.

   Its first line is `<date> mid-phase at <N>k` (`<N>` the context size in
   thousands of tokens). Then:
   - the phase and the step underway;
   - what this phase has committed;
   - the uncommitted files and the state of each;
   - what was learned: facts found, dead ends;
   - the next action, exact enough to start without rereading the
     session.
4. **Commit it alone** in the task worktree, staging only that file by its
   path: `docs(plan): handoff <phase>`. Leave it unpushed. Touch no other
   file until the commit returns: a pre-commit gate may set unstaged edits
   aside while it runs.
5. **Stop what this session left running**, as in step 0 of the Steps
   above, with one difference: the task worktree's own uncommitted edits
   are expected here, so they hold nothing back; a task still writing to
   them is in flight. One `stopped:` line, before the clear line.
6. **End the answer with the line**, as its last non-empty line. When the
   notice that asked for the handoff asks for an opening line for the
   person, write that line first. Run no `relais programme next`:
   it names the drive's ids, not this ticket. The prompt starts with
   the phase and the gist, since the countdown shows only its first 30
   characters:
   - **Outside a programme:**
     ``safe to /clear; next: `resume <phase>: <gist>; worktree <abs worktree>, plan <plan file>; read its ## Handoff` ``
   - **In a programme:**
     ``safe to /clear; next: `resume <repo> <programme> <ticket>: mid-phase, <gist>` ``

     The ticket stays held by its `prog/<slug>/<id>` branch, local or
     pushed, across the clear; the resumed session finds its worktree from
     that branch (`git worktree list`) and refreshes the claim.

The resumed session reads the `## Handoff`, checks that `git status` in the
worktree shows the files it lists, and continues from its next action.
When they differ, it stops and reports the mismatch before editing, rather
than redoing work the handoff names as done.

## Cleanup (abandon)

```bash
greenbelay worktree finish <worktree-path> --abandon
```

It needs a clean tree, every commit on a remote and no owner, and deletes the
branch guarded on the judged tip. On exit 1 it names what it would lose: show
that to the person, who decides to commit and push it, or to remove the work by
hand (`git worktree remove --force`, `git branch -D`) after they confirm. Then
`python3 ~/.claude/skills/worktree-sweep/sweep.py --procs --apply` stops its
language servers.

Only the by-hand removal can lose work, and it waits for the person's confirmation.

## Never

Move work between a worktree and another checkout with a WIP commit, not `git stash` — `refs/stash` is shared across all worktrees of a repo. If a stash is genuinely needed, follow the "Git stash policy (worktrees)" section of `~/.claude/CLAUDE.md`: `git stash push -u -m <tag>`, then apply that entry by its sha.

Don't restore a mutated file with `git checkout -- <file>` while the tree holds uncommitted work: it reverts to the last commit and takes every unstaged edit with it. Copy the file aside and copy it back.

Never `cp -r` a worktree to make a scratch copy for a probe: the copy carries the worktree's `.git` file, a `gitdir:` pointer to the real `.git/worktrees/<name>`, so a `checkout -b`, `add` or `commit` inside the copy moves the REAL worktree's HEAD and index (seen 2026-11-03). Use `git worktree add --detach /tmp/x <sha>` and remove it after, or `git archive HEAD | tar -x -C /tmp/x` and a fresh `git init`. A read-only tool in a copy is fine; any git command is not.

A builder fork inherits the main session's plan mode: do not enter plan mode while a fork builds. Its review is not the obstacle to a push: from greenbelay 6.7.0 a fork that runs F4b itself has its review counted from its side transcript (F4b).
