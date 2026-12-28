---
name: merge-when-green
description: Wait for a PR's checks until they pass, then merge it. Use for EVERY PR merge: whenever asked to "merge", "merge when green" or "merge once CI passes", AND without being asked, for every implementation PR an agent opened (worktree-task F9) — never gh pr merge --auto, never a hand-written poll loop or curl to /merge.
---

# merge-when-green

Standing rule: **never use `gh pr merge --auto`** on a repository without branch protection that requires status checks. There `--auto` merges the PR *immediately*, before CI has even started, instead of waiting for checks as it would on a protected repo, so it merges on red or unfinished checks.

## Args

`args` = the PR number, or a branch/repo hint to find it. If omitted, resolve the PR for the current branch: `gh pr view --json number,url -q .number`.

## Steps

1. **Identify the PR.**
   ```bash
   gh pr view <n> --repo <owner>/<repo> --json number,url,headRefName,headRefOid
   ```
   Record `headRefOid` as `<head-sha>` here, once, before mode selection (1a) and the docs-only exemption (1b). Those reads and every later judgement use that exact SHA. A later `headRefOid` read before the merge, step 1d's in step 3 included, never replaces it: one that differs goes back to step 1 without merging. A moved head, unless this skill's own 1d rebase moved it, restarts at most 3 times in the whole run, a rejected merge included; after that, report and stop. Every restart at step 1, a rebase and push included, records the new head and repeats mode selection and the exemption checks for it.

1a. **Read the project mode** (`ci.mode-decides-green`). A repository is in `rnd` when its `greengate.conf` (`amont.conf` only where that is absent) says `set mode rnd`, or has no `set mode` line at all; `set mode maintenance`, an unknown or repeated line, an unreadable file, or no file is `maintenance`. A PR is `rnd` only when its base branch's tip and its head both read `rnd`, so a PR that switches the mode, or deletes `set mode maintenance`, is judged in `maintenance`. Read both with the snippet the greengate CI templates use, copied verbatim from `templates/ci/github/js.yaml` (greengate's tests keep the template copies identical); `gg_mode` prints the mode on stdout and its cause on stderr:
   ```bash
   git -C <worktree> fetch -q origin
   # >>> greengate project mode (keep every copy identical)
   gg_mode_read() {
     local f t n
     GG_MODE=maintenance
     GG_KIND=absent
     GG_CAUSE="no greengate.conf"
     for f in greengate.conf amont.conf; do
       if git cat-file -e "$1:$f" 2>/dev/null; then
         if ! t=$(git show "$1:$f"); then
           GG_KIND=show-failed
           GG_CAUSE="git show $1:$f failed"
           return 0
         fi
         n=$(printf '%s\n' "$t" | tr -d '\r' | awk '{$1=$1} tolower($0) ~ /^set mode/ {print tolower($0)}')
         case "$n" in
           "") GG_MODE=rnd; GG_KIND=default; GG_CAUSE="no set mode line in $f" ;;
           "set mode rnd") GG_MODE=rnd; GG_KIND=rnd; GG_CAUSE="$f declares rnd" ;;
           "set mode maintenance") GG_KIND=maintenance; GG_CAUSE="$f declares maintenance" ;;
           *) GG_KIND=invalid; GG_CAUSE="$f has an unknown or repeated set mode line" ;;
         esac
         return 0
       fi
     done
   }
   gg_mode() {
     gg_mode_read "$1"
     echo "$GG_MODE"
     echo "gg_mode: $GG_CAUSE" >&2
   }
   # <<< greengate project mode
   cd <worktree> && echo "base $(gg_mode origin/<base>) head $(gg_mode <head-sha>)"
   ```
   `maintenance`: every PR takes steps 2 to 6. `rnd`: the **R&D branch** below replaces steps 2 and 4.

   **An `rnd` PR needs the job that posts its green.** Only a CI job posts `greensummit/push-gate` (greengate's `mode` job). A repository can declare `rnd` before its CI has that job (on 2026-12-14, 25 of 27 `rnd` repositories had none), and then the status never comes. So before taking the R&D branch, check that the PR head's workflows post it:
   ```bash
   git -C <worktree> grep -l 'greensummit/push-gate' <head-sha> -- .github/workflows .forgejo/workflows
   ```
   No file: judge the PR in `maintenance` (every check green, steps 2 to 6), and say in one line `rnd declared, but no CI job posts greensummit/push-gate: judged on every check`. A file: the R&D branch, as written.

1b. **Docs-only exemption: no checks to wait for.** When the repository has no CI at all and the PR changes only documentation, there is nothing to poll: merge after step 3's read. Both must hold:
   - **No CI on the repository:** no workflow file under `.github/workflows/` or `.forgejo/workflows/`, and no Actions run recorded for any commit (`actions/tasks` is empty, or the forge has no workflows). A repository with a workflow file is not exempt, even if its runs are slow or have not started.
   - **Docs-only PR:** every changed file is under `docs/` or is a root `*.md`. Check with `git diff --name-only <base>...<head-sha>`, read as its own step. Any other path (code, tests, config, a workflow file) puts the PR back on the normal poll.

   Say in the report which exemption applied and why, in one line. Exemption is a per-PR judgement: the next PR in the same repository is checked again.

1d. **Merge only a head that contains its base.** Green checks on a head built on an older base prove nothing about the merged result, and the forge's merge-state field does not say so (a PR behind its base read `CLEAN` on a repository with no branch protection; Forgejo has no such field). Ask git, the same on every forge. Take `<base>` from the PR, read as its own step; its `headRefOid` must equal step 1's `<head-sha>`, or go back to step 1 without merging. Then:
   ```bash
   gh pr view <n> --repo <owner>/<repo> --json baseRefName,headRefOid
   git -C <worktree> fetch -q origin <base> || echo "base-current fetch-failed"; git -C <worktree> merge-base --is-ancestor origin/<base> <head-sha>; echo "base-current rc=$?"
   ```
   - `rc=0`: the head contains the base's tip; go on, to the turn below.
   - `rc=1` with no `fetch-failed` line: behind. Do not merge. While the checks have not finished, wait for them on the present head (step 2) and do not rebase: the turn below decides when. Only a conflict with the base (`git -C <worktree> merge-tree --write-tree origin/<base> <head-sha>` exits 1) is rebased at once, outside the line: as in **In turn** below, but with no `take`.
   - Any other rc (128: a missing ref, or the head not in the worktree) or a `base-current fetch-failed` line: stop and report; never merge, whatever rc follows.

   **Take the turn.** Green PRs of one base merge one at a time, so a rebase is spent only on a head that can merge. The line is kept by `merge_turn.py`, beside this file, in `refs/merge-turn/<base>` on the remote. Right before the merge, after the checks are green and the review holds, run this alone in its command, in the foreground, with a Bash `timeout` of 600000 ms:
   ```bash
   python3 ~/.claude/skills/merge-when-green/merge_turn.py take --repo <worktree> --base <base> --pr <n> --wait 540
   ```
   - Exit 0: the turn is yours. Read 1d again (the command above). `rc=0`: merge, then `leave` (the same command with `leave` and no `--wait`). `rc=1`: go **In turn**.
   - Exit 75: waiting. Run `take` again, for as long as it exits 75. Say the waiting line once, and again when the PR ahead changes. After 3 hours of 75, stop without `leave` (a re-run within 30 minutes keeps the place) with `WAIT: #<n> is green, #<m> holds the turn on <base>; rerun within 30 min to keep the place` and `/merge-when-green <n>`; a ticket session reports it as `HELD wait: <that line>`.
   - Exit 10: another worktree is merging this PR; report it and stop.
   - `take` ends any other way (1, 2, no interpreter, a signal): say so in one line, try `leave` once, and go on with today's rounds, without the line: rebase, push and wait as **In turn** says, with no renewals. The line saves runs; this fallback keeps today's checks. Without atomic server enforcement, a merger that ignores the line can advance the base after the final ancestry check, allowing an untested combined result.

   **In turn.** Rebase the branch onto `origin/<base>` in the worktree and push again: run `greengate land --detach` in the foreground, and follow its receipt with bounded waits of at most 9 minutes. Wait for the new head's checks, re-check the review on the new head, then start again at step 1, which records the new head. Never `gh pr update-branch`: it makes a merge commit no local gate saw.
   - Renew the place with `take` (no `--wait`) between receipt waits and between CI waits, keeping heartbeat gaps below 20 minutes throughout gates, CI and the review re-check. A receipt wait that times out leaves the land running: renew and resume the same receipt, never start another land.
   - Require a successful land receipt and green checks, then `take` and read 1d again. A 75 from `take` while you held the turn means ownership is not confirmed: do not merge, wait for the turn again.
   - `leave` on every other end: a red gate or check, a conflict, a review finding, a stop. Take a new place once the problem is fixed.
   - `leave` itself exits non-zero: run it again, at most 3 times, then say in one line that the place expires within 30 minutes; on exit 10 the place is another worktree's: report it, do not retry. A merge already made stands.

   Keep two counts of these rounds for the whole run of this skill; going back to step 1 never resets them. A check below is one that decides green in the PR's mode (1a):
   - A round that ends all green, with the review still holding, and reads `rc=0` goes on to the merge, whatever the counts say.
   - Otherwise a round **counts** when its rebase conflicted, a push gate or a check on the new head went red, or the review re-check found a problem. After the first and the second, fix the problem and go round again; the third counted round hands the PR to the person.
   - A round is **clean** when the rebase had no conflict, the push landed, every check on the new head is green and the review still holds, yet step 1d reads `rc=1` again: only the base moved. It does not count; rebase again. After 10 clean rounds, stop with `WAIT: <base> keeps moving, #<n> is green on <short sha>` and name the command to run again, `/merge-when-green <n>`: the PR needs nothing else. That is a wait to retry, never a hand-over; a programme ticket session reports it as `HELD wait: <that line>`.
   - A round that ends any other way (a timeout, a push that failed for another reason, a check that cannot be read) stops as the step it failed in says, and is never retried as a clean round.

   Every path passes 1d: steps 2 to 6, R&D and docs-only. Step 3 and the R&D `Merge` bullet `take` the turn and read 1d again as its own step, right before the merge.

2. **Wait for the checks with `greengate ci wait`, never a hand loop.** `gh run watch --exit-status` is unreliable (it has returned exit 0 for runs that actually concluded `failure` — see `~/.claude/CLAUDE.md` § Before pushing). Run, alone in its command and with a Bash `timeout` of 600000 ms (GitHub and Forgejo alike):
   ```bash
   greengate ci wait --pr <n> --wait 540
   ```
   Keep step 1's `<head-sha>`; do not record it again here. (`--run <id>` for one run.) The cap is 540 s, above 570 is refused. Exit 0: all green, read the result as step 3. Exit 10: a check is red, the last `failed:` line names it; stop, never merge. Exit 11: blocked or unreadable, report it. Exit 75: still pending; when the detail says `no checks reported yet`, read `mergeStateStatus` (below) before any rerun, otherwise run the `rerun:` line on stderr again, at most 6 times, then report `TIMEOUT` with the check that never completed and stop. Exit 3: no such PR or run. Exit 1: report the `why:` line. Exit 2: run `greengate ci wait --help` (greengate too old: report it). Never merge on a timeout. Wrap no hand loop around it.

   **No checks reported: read `mergeStateStatus` before waiting.** When `greengate ci wait` or `gh pr checks <n>` finds zero checks ("no checks reported yet"), do not poll for a runner. Run `gh pr view <n> --repo <owner>/<repo> --json mergeStateStatus,mergeable` first. `DIRTY` or `mergeable: CONFLICTING` (a conflict with the base) means GitHub ran no workflow on the PR; name the conflict in the report and resolve it in the worktree (worktree-task F1), then push again. `UNKNOWN` is GitHub still computing after a sibling merge: read again after about 10 s before deciding. `DRAFT` means the repository's workflows skip drafts: waiting does not help. When the plan lands this PR, run `gh pr ready <n> --repo <owner>/<repo>` wait about 15 s, then read the checks again; if there are still zero checks, the workflow does not list `ready_for_review` under `pull_request.types`: report it and stop. Otherwise (the plan does not land this PR) report the PR as a draft and stop. Only `CLEAN`, `BLOCKED` or `UNSTABLE` with still no checks is a question for the runner to wait on.

2b. **Check the plan, warn only.** If the PR adds or changes a file under
   `docs/plans/`, read its front matter from the PR head: a plan still
   `active` whose phases are all ticked, or `done` with phases unticked, is
   worth one line to the person before merging. Never add a commit for it
   here — a commit re-runs CI; the status belongs in the branch's last
   commit (worktree-task F3).

3. **Read the result BEFORE deciding to merge — as its own step, not chained into the merge command.** Never write something like `cat <poll-result>; gh pr merge ...` in one compound command — a background poller's stale/wrong output has previously caused a merge to fire on red checks because the merge ran unconditionally regardless of what the `cat` printed. Inspect the actual conclusion first, THEN issue the merge as a separate tool call. Take the turn (step 1d), then read step 1d again here, as its own step, right before the merge: a sibling may have moved the base while the checks ran.

4. **If all required checks are `conclusion: success`:**
   ```bash
   gh pr merge <n> --repo <owner>/<repo> --merge --match-head-commit <head-sha>
   ```
   `<head-sha>` is step 1's, so only the judged head can merge. A merge rejected because the head moved goes back to step 1, within step 1's count of 3; any other rejection is reported and stops.

   **Read the outcome before anything after the merge**, as its own step:
   ```bash
   gh pr view <n> --repo <owner>/<repo> --json state,headRefOid,mergeCommit
   ```
   Go on to steps 6 and 7 only when `state` is `MERGED` and `headRefOid` equals `<head-sha>`. A queued merge (the PR still `OPEN`), an unreadable outcome or another merged head is reported and stops: no fast-forward, no handoff.

   (An agent merges with a merge commit, never `--squash`, on either forge. An agent's commits are already logical steps, unlike a human's trial and error, and squashing them throws that history away and breaks `git merge-base --is-ancestor` and bisect. The forges still allow squash, because the person may squash their own PRs.)

5. **If any check failed or is still running when asked to report status:** don't merge. Report which check(s) are red/pending and stop — let the user decide whether to wait, fix, or override.

6. **After a merge, bring the live checkout up to date, but only by fast-forward.** This applies on GitHub and Forgejo alike. The live checkout is the repo's primary checkout (the first line of `git worktree list`), not a task worktree. The person works there, so touch it only when it is safe, and never with anything but a fast-forward. Run it as its own command:
   ```bash
   LIVE=$(git -C <any-worktree-of-the-repo> worktree list --porcelain | awk '/^worktree /{print $2; exit}')
   git -C "$LIVE" fetch origin -q
   DEF=$(git -C "$LIVE" symbolic-ref --short refs/remotes/origin/HEAD | sed 's#^origin/##')
   GD=$(git -C "$LIVE" rev-parse --absolute-git-dir)
   if [ "$(git -C "$LIVE" branch --show-current)" != "$DEF" ]; then echo "live: on $(git -C "$LIVE" branch --show-current), not $DEF; left alone"
   elif [ -n "$(git -C "$LIVE" status --porcelain --untracked-files=no)" ]; then echo "live: uncommitted changes; left alone"
   elif [ -e "$GD/MERGE_HEAD" ] || [ -d "$GD/rebase-merge" ] || [ -d "$GD/rebase-apply" ]; then echo "live: merge/rebase in progress; left alone"
   else git -C "$LIVE" merge --ff-only -q "origin/$DEF" && echo "live: fast-forwarded to $(git -C "$LIVE" rev-parse --short HEAD)" || echo "live: cannot fast-forward (local commits?); left alone"
   fi
   ```
   - Each "left alone" outcome is one line in your report. Never resolve it yourself: no stash, no reset, no rebase, no checkout of another branch.
   - `--ff-only` refuses rather than overwriting an untracked file, so untracked files are not checked first.
   - One exception to "never resolve it yourself": when the refusal names an untracked `AGENTS.md` or `CLAUDE.md`, it is a stale local copy of generated guidance that the merge now tracks. Delete that file without asking, then fast-forward again. Any other untracked file stays: say so in one line.
   - Use `git -C`, never `cd` into the live checkout: the session's cwd persists.

7. **Hand off when this merge ends the work.** A merge whose worktree is
   torn down is a boundary, also when the worktree was made by hand and no
   finish step ran. Skip this step when the `worktree-task` finish called
   this skill (its F10 runs the Handoff), and after any merge but the last
   one of a batch. Otherwise, when the `worktree-task` skill is installed,
   run its Handoff section: it checks that nothing of this session is in
   flight and ends the answer with ``safe to /clear; next: `<prompt>` ``.
   Without it, write what comes next into the plan or programme map, and
   first `TaskStop` each task of this session whose result is no longer
   needed: a `/clear` leaves them running. Then, only when nothing of this
   session is in flight (uncommitted or unpushed work, an open PR, a
   background task or run, an unanswered question),
   end with that line, last. The backticks around the prompt are part of
   the line: the clear-relay plugin arms on nothing else, and a bare prompt
   fails silently. The prompt itself is one line with no backtick inside it.
   In a programme the role decides the line. A ticket session that a driver
   started reports to it and ends with no clear line (see `worktree-task`
   Handoff, step 4). A driver runs `relais programme next --from <repo>:<programme>`
   and ends with the whole line, wrapper included, from the slug and ids it printed:

   ```
   safe to /clear; next: `resume <repo> <slug> drive: <ids>`
   ```

   On exit 22 `next` printed a
   `parked: …` line: end with `safe to /clear; ` followed by that line
   instead. On any other exit, report relais's stderr line and print no clear
   line. Without relais, name the map's own next ticket or park; a next step
   that is the person's parks too.

## R&D branch (`rnd` PRs only)

An `rnd` PR whose CI posts `greensummit/push-gate` (1a) runs no build or test in CI. One job verifies the push gate's signed note on the head and posts the commit status `greensummit/push-gate`; main runs the full suite after the merge and posts `greensummit/main-tests` (`ci.red-rnd-main-is-fixed-forward`).

- **Green** is the `greensummit/push-gate` status `success` on the head sha. Other checks on the PR do not decide. On GitHub read the newest one with `gh api repos/<owner>/<repo>/commits/<sha>/statuses --jq '[.[] | select(.context=="greensummit/push-gate")][0].state'`; on another forge, its statuses API, where a terminal state wins over `pending`. An agent's word, a local run or a missing status is never green.
- **Missing**: wait with `greengate ci wait --sha <head-sha> --wait 540`, rerunning its `rerun:` line until 30 minutes have passed; after any exit but 75, read the push-gate status again as its own step, because only that status decides. Print `waiting for greensummit/push-gate on <short sha>` once, and again only when the state changes. Stop after 30 minutes with `TIMEOUT: greensummit/push-gate never posted on <short sha>` and the command to re-check; never merge on a timeout.
- **`failure`**: red, as in step 5. Its description says what to do (usually `greengate land` again, which signs the note).
- **Before the merge, read main.** Take main's latest `greensummit/main-tests` status (on `git rev-parse origin/<base>`). On `failure`, append its description as posted (normally `red main since <sha>: <test ids>`) to the repository's inbox as one line, and still merge: a red `rnd` main blocks nothing and nothing reverts it. Turn control characters into spaces, write once, and skip the write when the inbox already holds that same text (a new failure in the same red streak keeps the `since` sha but names new ids, so it is filed):
  ```bash
  d=$(git -C <worktree> rev-parse --path-format=absolute --git-common-dir) &&
    inbox="$d/greenharness/inbox.md" && mkdir -p "${inbox%/*}" &&
    s8=$(printf %s "${CLAUDE_CODE_SESSION_ID:-nosession}" | cut -c1-8) &&
    line=$(<read-description> | tr '\000-\037\177' ' ') &&
    if [ -z "${line// /}" ]; then echo "no main-tests description read: nothing filed, read it again"
    elif cut -d' ' -f3- "$inbox" 2>/dev/null | grep -qxF -- "$line"; then echo "already filed: $line"
    else printf '%s %s %s\n' "$(date +%F)" "$s8" "$line" >> "$inbox" && echo "filed red main in inbox: $line"; fi
  ```
  `<read-description>` is the command that prints the status's description straight from the API, never the text pasted in: it is CI output holding test ids, and a `$(…)` or backtick in it would run. On GitHub: `gh api repos/<owner>/<repo>/commits/<main-sha>/statuses --jq '[.[] | select(.context=="greensummit/main-tests")][0].description'`. The worktree-task handoff files that line as a follow-up ticket. No `greensummit/main-tests` yet (main's run still going) is not red: merge.
- **Install check** (only when the PR's diff against its base touches a manifest or a lockfile). Record `<head-sha>` from step 1, never recaptured, as the head whose `greensummit/push-gate` read `success`; the worktree must be at it. Run the install at the root only, bare, with lifecycle scripts off, chosen by the lockfile at the root: `pnpm install --frozen-lockfile --ignore-scripts`, `npm ci --ignore-scripts`, `yarn install --immutable --mode=skip-build` (Yarn Berry only, a `yarn.lock` with a `__metadata:` header; classic Yarn reads `skipped: unsupported`), `uv sync --locked`, `go mod verify` then `go list -mod=readonly ./...`, `cargo fetch --locked`. Wrap it in `timeout 600` (`gtimeout 600` on macOS). Exit 0 and `git status --short --untracked-files=no` empty: go on. Any other non-zero exit: do not merge, and report the install's last error line. A message that names a lockfile mismatch hands the PR back to the person. A timeout, a registry or network error, a missing manager or a dirty tree reads `install not verified`, does not merge, and is not reported as a lockfile fault. A repository with no lockfile at the root prints `skipped: no lockfile`. The step always prints one line, `lockfile check: <manager> rc=<n>` or `skipped: <reason>`.

  The diff test runs `git -C <worktree> fetch origin <base>`, then `git -C <worktree> diff --name-only origin/<base>...<head-sha>`, matched on the basename of each path against `package.json`, `*.lock`, `*-lock.*` (which also matches `foo-lock.txt`: harmless), `go.mod`, `go.sum`, `Cargo.toml`, `pyproject.toml`, `pnpm-workspace.yaml`, `go.work` and `bun.lockb`. A nested manifest that a root marker makes a member (`workspaces` in the root `package.json`, `pnpm-workspace.yaml`, `[tool.uv.workspace]`, `go.work`, or `[workspace]` in the root `Cargo.toml`) triggers the root install. An independent nested project is reported on the diff line and not installed.
- **Merge** as in step 4, once the status read as its own step is `success`, the install check (when it applies) has passed, the turn is taken (`take` exits 0) and step 1d, read again as its own step, says `rc=0`; on `rc=1` go **In turn** (1d) and keep the place; `leave` after the merge, or on any other end. Then read `headRefOid` again: it must equal `<head-sha>`, or restart at step 1. Merge in one command with the head pinned: on GitHub `gh pr merge <n> --repo <owner>/<repo> --merge --match-head-commit <head-sha>`, or the forge's atomic equivalent. If that condition is unavailable or rejected, do not merge; after a rejection, and for the outcome read, follow step 4.

## Another forge

On a forge without `gh` (Forgejo, Gitea, GitLab), the rules are the same: `greengate ci wait --pr <n>`
(or `--sha`) waits for every check of the head commit, read the result as its own step,
never use the forge's own "merge when checks succeed" switch, then merge. Keep
the forge's API recipe (host, credentials) in a local skill or note of your
own: it is machine-specific and does not belong here.

## Notes

- A self-hosted runner is often the slow part (image-build smoke tests can queue for many minutes) — the fast gating signal is usually the lint/typecheck/test job; don't mistake "one job green" for "all required checks green."
- This applies to your own repositories. For PRs into someone else's repo (upstream OSS, forks contributing back), merge timing/strategy is up to that repo's maintainers, not this workflow.
