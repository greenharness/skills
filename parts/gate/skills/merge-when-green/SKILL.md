---
name: merge-when-green
description: Poll a PR's checks until they pass, then merge it. Use for EVERY PR merge: whenever asked to "merge", "merge when green" or "merge once CI passes", AND without being asked, for every implementation PR an agent opened (worktree-task F9) — never gh pr merge --auto, never a hand-written poll loop or curl to /merge.
---

# merge-when-green

Standing rule: **never use `gh pr merge --auto`** on a repository without branch protection that requires status checks. There `--auto` merges the PR *immediately*, before CI has even started, instead of waiting for checks as it would on a protected repo, so it merges on red or unfinished checks.

## Args

`args` = the PR number, or a branch/repo hint to find it. If omitted, resolve the PR for the current branch: `gh pr view --json number,url -q .number`.

## Steps

1. **Identify the PR.**
   ```bash
   gh pr view <n> --repo <owner>/<repo> --json number,url,headRefName
   ```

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
   `maintenance`: steps 2 to 4 as written. `rnd`: the **R&D branch** below replaces steps 2 and 4.

   **An `rnd` PR needs the job that posts its green.** Only a CI job posts `greensummit/push-gate` (greengate's `mode` job). A repository can declare `rnd` before its CI has that job (on 2026-12-14, 25 of 27 `rnd` repositories had none), and then the status never comes. So before taking the R&D branch, check that the PR head's workflows post it:
   ```bash
   git -C <worktree> grep -l 'greensummit/push-gate' <head-sha> -- .github/workflows .forgejo/workflows
   ```
   No file: judge the PR in `maintenance` (every check green, 1c's path), and say in one line `rnd declared, but no CI job posts greensummit/push-gate: judged on every check`. A file: the R&D branch, as written.

1b. **Docs-only exemption: no checks to wait for.** When the repository has no CI at all and the PR changes only documentation, there is nothing to poll: merge after step 3's read. Both must hold:
   - **No CI on the repository:** no workflow file under `.github/workflows/` or `.forgejo/workflows/`, and no Actions run recorded for any commit (`actions/tasks` is empty, or the forge has no workflows). A repository with a workflow file is not exempt, even if its runs are slow or have not started.
   - **Docs-only PR:** every changed file is under `docs/` or is a root `*.md`. Check with `git diff --name-only <base>...<head>` on the PR head, read as its own step. Any other path (code, tests, config, a workflow file) puts the PR back on the normal poll.

   Say in the report which exemption applied and why, in one line. Exemption is a per-PR judgement: the next PR in the same repository is checked again.

1c. **Choose the path.** A GitHub PR in `maintenance` mode on a repository with CI takes the **One call** below (`greengate ship`). These take the **Manual path** (steps 2 to 6) instead: a Forgejo, Gitea or GitLab remote (`greengate ship` merges on Forgejo only once `greengate.ship.forgejo-merge` has had one real merge), an `rnd` PR (R&D branch), a docs-only PR the 1b exemption covers, and a `ship` run that exited 1.

1d. **Merge only a head that contains its base.** Green checks on a head built on an older base prove nothing about the merged result, and the forge's merge-state field does not say so (a PR behind its base read `CLEAN` on a repository with no branch protection; Forgejo has no such field). Ask git, the same on every forge. Take `<base>` and `<head-sha>` from the PR, read as its own step, then:
   ```bash
   gh pr view <n> --repo <owner>/<repo> --json baseRefName,headRefOid
   git -C <worktree> fetch -q origin <base> || echo "base-current fetch-failed"; git -C <worktree> merge-base --is-ancestor origin/<base> <head-sha>; echo "base-current rc=$?"
   ```
   - `rc=0`: the head contains the base's tip; go on.
   - `rc=1` with no `fetch-failed` line: behind. Do not merge. Rebase the branch onto `origin/<base>` in the worktree, push again through `amont land`, wait for the new head's checks, re-check the review on the new head, then start again at step 1. At most 3 rounds, then hand it to the person. Never `gh pr update-branch`: it makes a merge commit no local gate saw.
   - Any other rc (128: a missing ref, or the head not in the worktree) or a `base-current fetch-failed` line: stop and report; never merge, whatever rc follows.

   Every path passes 1d: the One call, the Manual path, R&D and docs-only. On the One call it is a pre-check only: `greengate ship` polls and merges by itself, so a base that moves during its poll is not caught. The Manual path's step 3 and the R&D `Merge` bullet read 1d again as its own step, right before the merge.

**One call: `greengate ship`.** Read step 2b first (it stays prose). Then run, alone in its command:

```bash
greengate ship <n> --wait 540
```

It polls the head sha's checks to a deadline (`--wait SECONDS`, default 540, above 570 refused; the Bash tool ends a foreground call at 600 s, so run it with `--wait 540` and a Bash `timeout` of 600000 ms, and run it again on exit 75 with the exact command on the last `rerun:` line of stderr; under `run_in_background` it behaves the same and ends with that line), judges them, merges with a merge commit pinned to the judged sha, verifies the merge and fast-forwards the live checkout. Never run `gh pr merge` or `--auto` beside it, and never merge by hand on any exit but a reasoned 1. Standard output is one line on success (`merged #<n> <sha7>; live: <state>`); standard error carries `why:` and `next:` lines. Act on the exit code:

| Exit | Meaning | Do |
| ---- | ------- | -- |
| 0 | Merged and verified (or already merged) | Read `live:`; if the checkout did not fast-forward, run step 6's manual fast-forward. Then step 7 (handoff). |
| 10 | A check is red; nothing merged | Read the failing job's log, fix in the worktree (worktree-task F2 budget, then F1). Never merge by hand. |
| 75 | Checks still pending at the cap; nothing merged | Run the `rerun:` line again, at most 6 times in all (about the old hour); then report `TIMEOUT: checks still pending on <short sha>` with the check names and stop. These reruns do not count toward the 3 of exits 11 and 12. Never merge by hand. |
| 11 | Blocked or unreadable: a check that cannot be judged, the PR needs a review, or reads failed five times in a row; nothing merged | Read `why:`. When it says reads of the checks or the PR failed, run `greengate ship <n> --wait 540` again (every rerun, also after exit 12, counts toward a total of 3). When a check cannot be judged or the PR needs a review, read the PR with `gh pr view <n>`, report why and stop: a rerun would end the same. Never merge by hand. |
| 12 | Not mergeable: closed, conflicting, head moved, merged at another head, or the forge rejected the merge | Read `why:`. A conflict: resolve in the worktree (worktree-task F1), push, ship again. A moved head: ship again. A foreign merge or a rejection: report it. |
| 13 | Outcome unknown: the merge was requested and could not be read back, or the PR does not read as merged | Read the PR with `gh pr view <n> --json state,mergeCommit` before anything else. Never run `ship` blindly twice. |
| 1 | Environment or credential failure, or no PR found | Report the `why:` line, check with `gh pr view <n>` that the PR is not already merged, then follow the **Manual path**. |
| 2 | Usage error | Run `greengate ship --help`: a missing subcommand means greengate is too old, so follow the **Manual path** and report it; otherwise fix the arguments. |
| 130, 143 | Interrupted before the merge request; nothing merged | Report; run the `rerun:` line again if still wanted. |

**Manual path** (steps 2 to 6): for Forgejo and the other cases in 1c, and the fallback when `ship` exits 1. `greengate ship` does steps 2, 3, 4, 5 and 6 itself.

2. **Poll checks to completion — as a loop you can watch, not a single blind wait.** `gh run watch --exit-status` is unreliable (it has returned exit 0 for runs that actually concluded `failure` — see `~/.claude/CLAUDE.md` § Before pushing). Poll the PR's checks directly instead:
   ```bash
   gh pr checks <n> --repo <owner>/<repo>
   ```
   or, for a specific run:
   ```bash
   gh run view <run-id> --json status,conclusion --jq '{status,conclusion}'
   ```
   Loop until `status` is `completed` for all required checks. Use `until`/`sleep` in a single foreground command, or check back periodically — don't spin tightly.

   **Every poll loop gets a deadline.** An `until` loop with no exit runs
   forever on a check that stays `pending` (a 6 h 14 min background loop did
   on 2026-11-06, over eight PRs):
   ```bash
   end=$((SECONDS+3600)); until <all checks completed> || [ $SECONDS -ge $end ]; do sleep 45; done
   [ $SECONDS -ge $end ] && echo TIMEOUT
   ```
   - Print `TIMEOUT` when the deadline fires and report the check that never
     completed. Never merge on a timeout.
   - Iterate over several PRs or runs with an array (`prs=(1 2 3); for p in "${prs[@]}"`):
     zsh does not word-split an unquoted `$var`, so a loop over a string
     visits it once and never finishes. Do not hide the status call with
     `2>/dev/null` inside the loop.
   - When a narrower poll replaces an older one, `TaskStop` the older one in
     the same turn. Before a long wait, check for leftover background shells
     of this session.

   **No checks reported: read `mergeStateStatus` before waiting.** When `gh pr checks <n>` lists zero checks (it prints `no checks reported on the '<branch>' branch` and exits 1, which an `until` loop reads as "not yet"), do not poll for a runner. Run `gh pr view <n> --repo <owner>/<repo> --json mergeStateStatus,mergeable` first. `DIRTY` or `mergeable: CONFLICTING` (a conflict with the base) means GitHub ran no workflow on the PR; name the conflict in the report and resolve it in the worktree (worktree-task F1), then push again. `UNKNOWN` is GitHub still computing after a sibling merge: read again after about 10 s before deciding. `DRAFT` means the repository's workflows skip drafts: waiting does not help. When the plan lands this PR, run `gh pr ready <n> --repo <owner>/<repo>` wait about 15 s, then read the checks again; if there are still zero checks, the workflow does not list `ready_for_review` under `pull_request.types`: report it and stop. Otherwise (the plan does not land this PR) report the PR as a draft and stop. Only `CLEAN`, `BLOCKED` or `UNSTABLE` with still no checks is a question for the runner to wait on.

2b. **Check the plan, warn only.** If the PR adds or changes a file under
   `docs/plans/`, read its front matter from the PR head: a plan still
   `active` whose phases are all ticked, or `done` with phases unticked, is
   worth one line to the person before merging. Never add a commit for it
   here — a commit re-runs CI; the status belongs in the branch's last
   commit (worktree-task F3).

3. **Read the result BEFORE deciding to merge — as its own step, not chained into the merge command.** Never write something like `cat <poll-result>; gh pr merge ...` in one compound command — a background poller's stale/wrong output has previously caused a merge to fire on red checks because the merge ran unconditionally regardless of what the `cat` printed. Inspect the actual conclusion first, THEN issue the merge as a separate tool call. Read step 1d again here, as its own step, right before the merge: a sibling may have moved the base while the checks ran.

4. **If all required checks are `conclusion: success`:**
   ```bash
   gh pr merge <n> --repo <owner>/<repo> --merge
   ```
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
- **Missing**: wait as for a PR with no checks. Print `waiting for greensummit/push-gate on <short sha>` once, and again only when the state changes. Stop after 30 minutes with `TIMEOUT: greensummit/push-gate never posted on <short sha>` and the command to re-check; never merge on a timeout.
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
- **Merge** as in step 4, once the status read as its own step is `success` and step 1d, read again as its own step, says `rc=0`.

## Another forge

On a forge without `gh` (Forgejo, Gitea, GitLab), the rules are the same: poll
every check of the head commit to completion, read the result as its own step,
never use the forge's own "merge when checks succeed" switch, then merge. Keep
the forge's API recipe (host, credentials) in a local skill or note of your
own: it is machine-specific and does not belong here.

## Notes

- A self-hosted runner is often the slow part (image-build smoke tests can queue for many minutes) — the fast gating signal is usually the lint/typecheck/test job; don't mistake "one job green" for "all required checks green."
- This applies to your own repositories. For PRs into someone else's repo (upstream OSS, forks contributing back), merge timing/strategy is up to that repo's maintainers, not this workflow.
