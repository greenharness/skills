---
name: tag-release
description: Cut a version tag that drives a CI build/publish (npm, ghcr image, etc.) safely — commit, verify HEAD actually advanced, only then tag, then verify the published artifact. Use when the person asks for a release, AND without asking when an approved plan needs one — a later phase deploys the released artifact, or the release is the plan's outcome. Also use when a tag push was refused with "push refused: … have not run on".
---

# tag-release

Standing rule (see `~/.claude/CLAUDE.md` § Git hygiene): in repos where a `v*` tag drives CI build/publish, **never chain `git commit && git tag vX && git push origin vX` in one shot.** A commit-msg hook can reject the commit; the shell still proceeds to `git tag`, which then tags the OLD HEAD — CI builds/publishes the new version number from stale code. This has actually shipped a stale npm version once (unrecoverable — npm versions are immutable).

## Args

`args` = the target version (e.g. `1.18.1`) or a bump type (`patch`/`minor`/`major`). If omitted, ask, or infer the next patch version from the latest tag (`git describe --tags --abbrev=0`).

## Steps

0. **Check that no other session releases this version.** Two sessions
   that prepare the same release race to the tag.
   ```bash
   greenbelay board --repo <repo> --fetch
   git ls-remote --tags origin "v<version>"
   ```
   For each branch the board lists with a session on it, run
   `git diff --stat origin/<default>...<branch> -- <version file>`. Stop,
   and message that session or ask the person, when the tag already exists
   on origin, or when a branch a live session holds changes the version
   file. When `greenbelay board --help` fails, run the `git ls-remote`
   alone and say the board is a gap. Done when the tag is absent and no
   live session's branch bumps the version, or the person said to go on.

0b. **Collect the release notes, when the repository keeps fragments** (a
   `changes/` directory at its root with a `*.md` file other than `README.md`). Run it in the release
   worktree, before the release commit, so the fragments fold into
   `CHANGELOG.md` and leave `changes/` in the same commit as the version bump:
   ```bash
   amont --version                       # 6.3.1 or later (6.3.0 was never published); else stop and name the upgrade
   amont changelog collect <version>     # add --dry-run first to read the plan
   git add CHANGELOG.md changes
   ```
   It writes `## v<version>` below `## Unreleased` in merge order and deletes
   the fragments; it stages and commits nothing. A refusal (an empty
   fragment, the version already in `CHANGELOG.md`) names the file: fix it and
   run it again. A repository with no `changes/` keeps writing its `## v<version>`
   section by hand.

1. **Land the code change as its own commit, if not already committed.**
   ```bash
   git status
   git add <explicit files>          # not -A/-u, per git-hygiene rule — check what's actually staged
   git commit -m "..."
   ```
   **Bump every version file the release guard compares with the tag.** List
   them from the guard, never from memory: `grep -n 'does not match\|version' .github/workflows/release*.yaml`.
   greengate's guard reads three: `Cargo.toml` (`[workspace.package] version`
   and the `version =` beside each `path =` dependency), `greenharness.toml`
   (`[extension] version`) and a `## v<version>` heading in `CHANGELOG.md`.
   v6.3.0 was tagged with `greenharness.toml` still at 6.2.0, the guard
   refused, and the fix was the next version, 6.3.1.

2. **Verify HEAD actually advanced before doing anything else.**
   ```bash
   git log --oneline -1 HEAD
   ```
   Compare against the pre-commit SHA. If the commit-msg hook rejected the commit (common failure modes in this user's repos: subject >50 chars, gitmoji-prefix eating the character budget, `--no-verify` needed for a Helm-template false-positive), HEAD will NOT have moved. **STOP here if it didn't** — surface the hook's rejection reason, fix the commit message/content, and retry step 1. Do not proceed to tagging on an unchanged HEAD.

   **Lint at the version CI will use, before the tag.** A one-shot `uvx ruff`
   keeps the version it cached, while the release workflow installs the latest:
   a new rule (a `PLC*` under `select = ["PL"]`) passes locally, fails the
   release and burns a tag. Run the repository's pinned copy (`.venv/bin/ruff`
   or `uv run ruff`); with no pin, `uvx --refresh ruff check` and
   `uvx --refresh ruff format --check`.

   **Dependency checks gate this tag, not the commit.** Vulnerabilities and
   licences matter for what ships; never propose a pre-commit dependency gate.
   Only malware is checked earlier, before the install.

3. **Only once HEAD has confirmed-advanced, tag, then push — as two separate commands.**
   From amont 2.0 (`amont --version`), push the tag with `amont land`: it runs
   the push gates and the release audits on a snapshot of the tagged commit
   before git connects, pushes the tag, and reads it back. A bare tag push
   whose gates have not run is refused there (`push refused: … have not run on`).

   **Which `<sha>`: the commit main's CI tested.** When the release lands
   through a pull request merged with a merge commit, that is the PR's
   **merge commit on the default branch** (`gh pr view <n> --json mergeCommit -q .mergeCommit.oid`),
   never the release commit on the branch: no push-to-main run ever has the
   branch commit as its head, so a release that checks main's CI for the
   tagged commit waits and fails, and the tag is burned (relais v0.117.0,
   2026-12-23). Check it is on the default branch's first-parent line before
   tagging: `git rev-list --first-parent origin/<default> | grep -qx <sha>`.
   A repository that releases by tagging a commit pushed straight to the
   default branch tags that commit.

   ```bash
   git tag v<version> <sha>        # one command
   ```
   ```bash
   amont land --tag v<version>     # the next command (amont 2.0 or later)
   ```
   Exit 0 is the proof the tag is on the remote. 1 is refused, with nothing
   pushed: a gate or audit refused the release (fix it, then land again — a
   failed tag was never pushed, so it is not moved), or the tag already
   exists on the remote (a tag is never moved: release the next version).
   3 is unreachable (nothing pushed) or unverified (the push was accepted but
   could not be read back), and 4 means the remote shows another sha: in
   both cases run the `git ls-remote` that land prints before anything else.
   On amont 2.0 a `v*` tag always goes through `amont land --tag`: only it
   runs the release audits on the tagged commit, so a bare tag push is
   refused whatever was stamped before. Unlike a branch, a tag has no bare
   fallback there. With no greenbelay there is no guard, and the land runs
   as written.

   **Below amont 2.0, or without amont**, push the tag instead with:
   ```bash
   git tag v<version> <sha>        # one command
   ```
   ```bash
   git push origin v<version>      # the next command, after the tag exists
   ```
   Never `git tag … && git push …` in one command: the greenbelay push
   guards judge the whole command before any of it runs, so the tag does
   not exist yet, the push "cannot be read", and under deny it is held
   A push of an existing tag needs no preview
   and no implementation review — never hand it to the person.
   Push from a clean task worktree whose builds are current (the pre-push
   gate tests the working tree), not from the live checkout.
   (If the repo also needs the commit itself pushed to `main` first, per the repo-ownership rule, push the branch before or together with the tag — check the repo's actual release workflow trigger.)

4. **Wait for the release workflow with `greengate ci wait`, verifying its exit** (never `gh run watch --exit-status`, never a hand loop — see `~/.claude/CLAUDE.md` § Before pushing). Alone in its command, Bash `timeout` 600000 ms:
   ```bash
   gh run list --repo <owner>/<repo> --commit <tagged commit sha> --json databaseId,workflowName,event --limit 10   # its own step: find the release run
   greengate ci wait --run <run-id> --wait 540
   ```
   When no release run is listed yet, list again; never fall back to `--sha` on a commit already green from its push CI. Wait on the release run's id, not `--sha`: a commit already green from its push CI would read green before the release run is listed. Use `--sha <sha>` only where the release checks are the only ones on that commit. Exit 0 green; 10 red (the `failed:` line names the job); 11 blocked or unreadable; 75 pending at the cap, run the `rerun:` line on stderr again; 3 unknown target (the run id is wrong; list again). Only exit 0 lets step 5 start.

5. **Verify the published artifact itself — not just "workflow: success."** A green workflow can still ship a stale/broken artifact (e.g. a chart-publish PR merging a stale `Chart.yaml`, or Flux sitting on the prior OCI revision for its reconcile interval). Check the actual thing:
   - npm: `npm view <pkg>@<version>` or `npm pack <pkg>@<version>` and inspect.
   - container image: check the digest/sha that was actually pushed (`gh api` on the release, or `docker manifest inspect`), not just that the job exited 0.
   - GH release: confirm the expected assets are attached.

6. **Once the artifact is verified, clean up.** A worktree only becomes sweepable when its PR is merged AND contained in a release tag, so this is the moment the release makes worktrees removable:
   - Remove the worktree(s) this release used (the bump, the tag push), from the primary checkout.
   - Fast-forward the live checkout: `merge-when-green` step 6, the same guarded command, never anything but `--ff-only`.
   - Sweep the repo: `python3 ~/.claude/skills/worktree-sweep/sweep.py --repo <repo> --apply`. It removes only worktrees that are clean, pushed, merged and released, and keeps the rest.
   - Put what it removed and kept in the report, one line each. A release is not done until this step has run.
7. **Hand off.** A verified, swept release is a boundary: when the
   `worktree-task` skill is installed, run its Handoff section, which ends
   the answer with ``safe to /clear; next: `<prompt>` ``. Without it, write
   what comes next into the plan or programme map, and first `TaskStop` each
   task of this session whose result is no longer needed: a `/clear` leaves
   them running. Then, only when nothing of this session is in flight
   (uncommitted or unpushed work, an open PR, a background task or run,
   an unanswered question), end with that line,
   last. The backticks around the prompt are part of the line: the
   clear-relay plugin arms on nothing else, and a bare prompt fails
   silently. The prompt itself is one line with no backtick inside it.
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

## Recovery if the tag ended up on the wrong commit

- **Mutable registries (container images via ghcr, etc.):** delete the remote+local tag, re-tag the correct commit, cancel the bad in-flight release run, let the correct one rebuild. Recoverable.
- **Immutable registries (npm):** a stale publish cannot be overwritten. Bump to the next version instead (e.g. `0.35.2` → `0.35.3`) — don't attempt to force-republish the same version.
