---
name: worktree-sweep
description: Audit every git worktree of the repos under ~/Developer (wherever the worktree lives, /tmp included) and remove the ones whose work is merged and released; --scratch also sweeps idle Claude Code scratch session dirs. Use when worktrees have accumulated, when disk is tight, or after finishing a task in a worktree.
---

# worktree-sweep

The counterpart to `worktree-task`. That skill creates one worktree and tears down
the one you are standing in; this one sweeps every worktree on the machine that no
longer has a reason to exist.

```bash
python3 ~/.claude/skills/worktree-sweep/sweep.py            # audit, change nothing
python3 ~/.claude/skills/worktree-sweep/sweep.py --apply    # audit, then remove SWEEP-verdict worktrees
python3 ~/.claude/skills/worktree-sweep/sweep.py --repo my-app --apply
python3 ~/.claude/skills/worktree-sweep/sweep.py --json     # machine-readable
python3 ~/.claude/skills/worktree-sweep/sweep.py --procs --apply  # only stop what still runs from deleted checkouts
```

**What still runs goes with its checkout.** Nothing stops a process when its
worktree goes away: language servers (fleet-lsp starts one per worktree it is
asked about), test browsers, dev servers and shells all outlive it, and enough
of them exhaust memory. A removal now stops what runs in the worktree it
removes, and every run prints `ORPHAN-PROC <kind> pid <pid> <comm> <cwd>` for
what runs from a deleted worktree this sweep owns (`PROC-STOPPED` in the log,
with `--apply`). Kinds: `lsp` (a direct child of `fleet-lsp`), `browser` (a
Chrome or Chromium started with an automation flag), `mcp` (a
`chrome-devtools-mcp` server) and `process` (anything else). Orphaned
`chrome-devtools-mcp` servers (the session that started them is gone and
nothing but the init process holds them) are listed and stopped too, from
their npm wrapper.

Never touched: the sweep itself and everything above it, a live Claude session
and everything above it, and the MCP servers of a live session with their
wrapper and Chrome. A test runner under a session is not protected, and
neither is `fleet-lsp`.

A worktree is *owned*, and so its leftovers may be stopped, when git still
registers it, when the sweep removed it (recorded in `removed.jsonl` beside
`state.json`, kept 14 days), or when it is a sibling `<repo>-wt-*` of a scanned
repository. A deleted subdirectory inside a checkout that exists is never an
orphan. A process whose directory is gone but whose ownership is unknown is
printed as `ORPHAN-UNOWNED pid <pid> <comm> <cwd>` and left running.

A worktree whose ticket holds a live relais claim is HOLD (`ticket claim live:
<ticket> / <session>`), read from `greenbelay board --repo <name> --json`'s
`owner` (state `live`) and looked at again, uncached, right before the
removal. A board that gives no usable answer (greenbelay not on PATH, a failed
or timed-out command, unparsable or malformed output, or no row for the
repository) keeps the worktree as UNKNOWN (`claim check unavailable: <repo>:
<cause>`), at classify and at that second look, and is logged. So a repository
the board cannot resolve by name is held. An owner whose state the board cannot
tell (`unknown`, missing, or a state the sweep does not know) is UNKNOWN too;
a `cleared`, `gone` or `stale` owner holds nothing.

A second gate asks relais itself, for a worktree on a `prog/<slug>/<id>`
branch: a ticket that `relais programme holders --json` lists as held is HOLD
(`ticket claim live: <slug>/<id> / <session>`), whether or not any session wrote
in the worktree. When relais cannot answer (not on PATH, failed or timed-out
call, no `holds` list, a skipped claim of this ticket or its programme, an
unexpected partial view) the worktree is UNKNOWN and stays. It is read once per
audit and again right before the removal, after rereading the branch: a changed
branch is HOLD.

Right before each removal the sweep looks again: if a Claude session has its
working directory inside the worktree the verdict becomes HOLD (`a live
session works here`), and a removal whose check cannot be evaluated is
refused. A process rooted there that is not a leftover (not a language
server, not an idle interactive shell) also holds it (`a live job runs here:
pid <n> <name> age <h>h`), so a detached `nohup bash overnight.sh` keeps its
worktree for `JOB_HOLD_HOURS` (24); an older one is a leftover and is stopped
with the removal; a job that must outlive that restarts, or `JOB_HOLD_HOURS`
is raised. A one-off type-checker run (`node …/pyright src`) is stopped like a
server, not held: the language-server test matches any process whose name or
argument basename starts with a server's name.
A stopped test browser's throwaway profile (`playwright_*` or
`puppeteer_*` directly under the temporary directory) is deleted once the
process is gone (`PROFILE-REMOVED` in the log). A stopped process comes back
if its tool is asked again. `--procs` does only this, without forge lookups,
for right after a one-off removal; `--lsp` is an alias. A task's own
worktree is removed by `greenbelay worktree finish`, not by this sweep.

Removals are automatic under `--apply` — no per-worktree confirmation. That is
deliberate: every gate below must pass first, and a swept worktree is one
`git worktree add` from being recreated. Every removal is appended to
`~/.claude/worktree-sweep/sweep.log`.

The **local branch ref is kept** unless you pass `--prune-branches`. GitHub deletes
the remote branch on merge, while Forgejo keeps it by default
(`default_delete_branch_after_merge: false`), so on
GitHub repos the local ref can be the last *named* handle on the pre-squash commits.
They stay reachable either way — in the object store and permanently as
`refs/pull/<n>/head` — but a branch ref is free and a 1 GB worktree is not.

## Content gate — SWEEP without a PR (added 2026-10-14)

The person's rule: *if the changes are on origin main, it's safe to delete.*
A worktree, detached or on a branch, earns SWEEP by content alone when:

- its HEAD is an ancestor of `origin/<base>` (after the per-repo fetch), so
  removing it loses no commit, **or** its content is already there:
  `git merge-tree --write-tree origin/<base> HEAD` gives exactly
  `origin/<base>^{tree}`, so merging it would change nothing. That is how a
  squash-merged branch is recognised offline, since its commits are never
  ancestors of base. A conflict (base later rewrote the same lines), a
  revert on base or a failed git reads as not contained, and the branch
  goes on to the PR gates;
- the tree is clean, except for uncommitted edits to `CLAUDE.md` /
  `AGENTS.md`, which are generated guidance and are restored (`git restore`)
  just before removal, logged as `DROPPED`;
- its HEAD has not moved for 30 min (`MIN_IDLE_MINUTES`, read from the
  worktree's reflog, never the index). A task that just ran `worktree add -b
  feat/x origin/main` has a HEAD on base and no edits yet; this guards it.

No forge call, no release gate: nothing in the worktree is unmerged. A
branch that fails the content gate goes on to the PR gates below; a detached
HEAD that fails it is held ("not on origin/<base>").

## PR gates — for work that is not on base yet; all must pass

1. Not the primary checkout, not the current working directory, not `locked`,
   no `.no-sweep` marker file inside it.
2. On a real branch that is not the base branch (a detached HEAD is decided
   by the content gate only).
3. No modified and no untracked files, save `CLAUDE.md` / `AGENTS.md` edits.
4. Has an upstream, and zero commits ahead of it (nothing unpushed).
5. A pull request for that branch exists and is **merged**.
6. A `v*` tag contains the merge commit — *unless the repo has no `v*` tags at
   all*, in which case merge is the release (see Release gate).

## The one thing not to break

A forge that cannot be reached yields **UNKNOWN**, and UNKNOWN never removes
anything. This is not paranoia, it is the observed failure mode of both forges:

- `gh` on an API timeout prints nothing and the naive read is "no PR exists".
  Measured: one repository reported no PR on one run and `#14 MERGED` on the
  next; another reported an empty merge commit while it sat on `main`.
- Forgejo's `/pulls` endpoint returns the **repo object** — a dict, not a list —
  when given the unsupported `state=all`. Parsed loosely, that is an empty PR
  list. `pr_forgejo` therefore requires an integer `number` *and* a `head` key
  before it believes it has a PR.

For a *keep* decision a false negative is harmless; for a *delete* decision it is
data loss. Never "optimise" an UNKNOWN into a HOLD-equivalent that proceeds.

## Forge specifics

- **GitHub**: `gh pr list --head <branch> --state all`.
- **Forgejo**, opt-in: set `SWEEP_FORGEJO_HOST`; the token comes from the
  netrc file, and a client certificate, when the host needs one, from
  `SSL_CLIENT_CERT` (the standard PEM holding the certificate and its key). Use `GET /pulls/{base}/{head}` —
  one request per branch, ~14s. Do **not** page `/pulls?state=closed`; against
  a slow forge that times out, which is how three PRs were once mis-read as
  absent. That endpoint is keyed on the base branch, so a
  **stacked PR** (base = another feature branch, e.g. #688 → #687's
  branch) 404s; on a 404 the tool consults `/pulls?state=open` (fast, cached
  once per repo) by head before believing "no PR". A PR merged into a feature
  branch is a HOLD, not a SWEEP — nothing reached `main`.
- **Refs are fetched first.** One `git fetch --prune` per repo runs before any
  ahead-count. GitHub deletes the branch on merge, so without the prune the
  stale `origin/<branch>` sits at the pre-squash commit and finished work reads
  "1 unpushed commit". A branch with no surviving remote ref is proven pushed
  either by being an ancestor of `origin/<base>` or by the merged PR's head sha
  equalling the worktree HEAD; otherwise it holds as "never pushed".
- `--lookup <repo> <branch>` prints the raw forge answer for one branch — use
  it to interrogate a verdict you don't believe.
- `default_delete_branch_after_merge` is **false** by default on Forgejo, so a
  surviving remote branch says nothing about merge state.
- Both forges squash-merge, so `git merge-base --is-ancestor HEAD origin/main`
  is useless here — a merged branch's commits never appear on `main`. The PR API
  is the only reliable signal, and `git branch -d` will always refuse (which is why
  `--prune-branches` uses `-D`, gated on a confirmed merge).

## Release gate

Repos ship on `v*` tags, so a merged PR is not yet deployed and the tool holds
until a tag contains the merge commit. A repo with zero `v*` tags ships on merge
(Flux, say), so for any repo with no `v*` tags the gate is skipped and
merge counts as released. Without that carve-out its worktrees would never
be sweepable.

A repo whose old `v*` tags are history rather than its release channel (a
corpus consumers vendor at HEAD, such as `decisions`) opts out of the gate
with `git -C <primary> config sweep.shipsOnMerge true`: a merged PR then
counts as released, whatever its tags.

## amont push rehearsal leftovers

amont checks the pushed tip out at `$TMPDIR/amont-push-<pid>-<16 hex>`, and
greengate, which now runs the push gate, at `$TMPDIR/greengate-push-<pid>-<16 hex>`
(`worktree add --detach`) and removes it when the push ends. A registered one
is detached, so gate 2 would hold it forever; instead it is SWEEP when its pid
is dead, it is over an hour old, its tree is clean, and its HEAD is still on a
ref of the repo. A live pid means a rehearsal in flight: two seen on 2026-10-07
had vanished minutes later.

## `--repo` amends the snapshot

`--repo X` replaces only X's entries in `state.json` and keeps the previous
timestamp. It used to overwrite the whole snapshot with X alone, leaving
`--nudge` blind to every other repo.

## Where worktrees live

Primaries are found under `~/Developer`; their linked worktrees are found
**wherever they live** (`/tmp`, `$TMPDIR`, a Claude scratchpad), because
`git worktree list` knows them all. The SessionStart `--nudge` counts the same
set offline, by reading each primary's `.git/worktrees/*/gitdir` registrations.

## Claude scratch session dirs (`--scratch`)

```bash
python3 ~/.claude/skills/worktree-sweep/sweep.py --scratch            # audit
python3 ~/.claude/skills/worktree-sweep/sweep.py --scratch --apply    # remove SWEEP dirs
python3 ~/.claude/skills/worktree-sweep/sweep.py --scratch --scratch-days 3
```

Claude Code keeps per-session temp state at `<root>/<project slug>/<session uuid>/`
(`scratchpad/`, `tasks/`). `<root>` is `$CLAUDE_CODE_TMPDIR/claude-<uid>`,
defaulting to `/tmp/claude-<uid>` — not `$TMPDIR`. `--scratch-root` overrides it.
Only UUID-named session dirs are judged: the root also holds Claude Code's own
state (`bash-edit-diff/`, `node-compile-cache/`, `bundled-skills/`), never touched.

A session dir is SWEEP only when all hold:

1. Not the running session (`$CLAUDE_CODE_SESSION_ID`).
2. Idle ≥ N days (default 7), by the transcript
   `~/.claude/projects/<slug>/<uuid>.jsonl` and the newest *file* inside.
   **Directory mtimes are ignored**: something prunes these dirs nightly and
   every deletion stamps the parent at 00:00, making 3-day-idle sessions look
   active today.
3. No linked worktree inside (that is the worktree sweep's job), and no repo
   inside that is the primary of a live worktree elsewhere.
4. Every repo inside that **has a remote** is clean with no commit absent from
   its remotes. A remote-less repo was born in the scratchpad — scratch by
   construction — and so is a `.git` gutted by the pruner (no `HEAD`, no `config`).

A git command that fails yields UNKNOWN, which is never removed. Removals are
logged as `SCRATCH-REMOVED` in `sweep.log`.

`git worktree remove` runs with no timeout (a hung git blocks the sweep; a
killed git half-deletes the tree) and a failure logs `REMOVE-FAILED` with git's
stderr. Before it runs, an attempt line (path, primary, head, time) is appended
to `removing.jsonl`; when git exits non-zero on its own or never starts, a
`cleared` line follows (a partial delete git reported is then held, not
recovered). Only a git killed by a signal leaves the attempt open. A
worktree whose latest line is an uncleared attempt at its current HEAD, newer
than the worktree's creation, is an interrupted removal: tracked files missing
from disk whose index entry still matches HEAD are restored from HEAD and the
normal non-force removal finishes it. Edits, staged changes and untracked files
still HOLD. `removed.jsonl` stays what stops processes of a removed worktree.

watchman's `.watchman-cookie-*` files at a worktree's root are not work: the
audit ignores them, and before the removal the sweep runs `watchman watch-del`
on the worktree and deletes them (a watched tree keeps writing new cookies,
which `git worktree remove` refuses on).
Only empty regular files named `.watchman-cookie-<host>-<pid>-<n>` count; any
other file of that name still HOLDs. A failed `watch-del` or cookie delete is
logged as `WATCHMAN-RELEASE-FAILED`.

A worktree whose `.git` file is missing, or whose `git rev-parse --show-toplevel`
is not the worktree itself (an interrupted removal), is UNKNOWN and is never
restored or removed: git would act on the primary checkout. A missing `.git`
can have other causes, so finish it by hand: check what is in the directory,
run `git worktree prune` from the primary, and delete the directory only once
nothing in it is yours.
Log lines and reasons name a count and the first few paths.

## Never

- Never pass `--force` to `git worktree remove`. If it refuses because of an
  untracked file, that file is the point — inspect it.
- Never sweep on the strength of a local heuristic (branch merged into main,
  remote branch deleted, commit subject matching a squash commit). Ask the forge.
