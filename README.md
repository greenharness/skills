# Green Harness skills

The skills and agents that Green Harness parts add to Claude Code. You do not
copy them by hand: `grh install <part>` places the files of the parts you pick
in `~/.claude/skills` and `~/.claude/agents`, and `grh uninstall` takes them
back out.

| Part | Skills | Agents |
|---|---|---|
| decisions | relais-architecture-conflict | — |
| gate | relais-verified-push, merge-when-green, tag-release | — |
| workflow | plan-review, plan-picture, worktree-task, create-verify-skill, agent-model-fallback, worktree-sweep, diagnosing-bugs, retro, interface-review, interface, accessibility, layout, writing, motion-design | implementation-review, interface-review, browser-check, 9 plan-review panel agents |

The router part (relais) places its own skill and agents, so it can install
without grh.

Several skills drive harness commands: `plan-review` and `worktree-task` call
guardrails (`greenbelay`) and gate (`greengate`), which is why `workflow` needs
both parts.

The review agents say `model: inherit`, so any root model can run them, and
declare a `preferred-model:`: `sonnet` for the `plan-review-*` and
`code-review-*` seats, `opus` for `implementation-review` and
`interface-review`. The skills that launch them pass that model,
and fall back once to the root model when it is unavailable
(`agent-model-fallback`); a guard can read the key to hold other launches to
it.

## Layout

`parts/<part>/skills/<name>/` and `parts/<part>/agents/<name>.md`. A release
is a tarball asset with its `SHA256SUMS`, which grh pins.

## Rules for content

`scripts/check.sh` runs in CI. It fails on anything that belongs to one
machine (private hosts, home paths, private decision ids) and on a forked
skill without its `NOTICE.md`. Keep machine-specific recipes in a local skill
of your own.

The workflow part also ships the weekly retro as its tool: `tools/retro-weekly/retro-weekly`,
released as `retro-weekly-<version>-<target>.tar.gz` beside the skills tarball. Its `install`
writes a Monday 08:57 launchd job (macOS only; elsewhere it writes nothing and exits 0, so `grh install` of the part still passes) with the paths it was run from, so run it again
after the binary moves or `CLAUDE_CONFIG_DIR` changes (`status` says `partial` when the program
is gone). It reads other tools only through their published queries, and a missing tool gives
its section a one-line gap. `RETRO_MAX_BYTES` (default 104857600, 100 MB) skips a larger transcript, and `RETRO_SESSION_TIMEOUT` (default 1200 seconds) kills a session that runs longer and reports it as failed. `RETRO_NO_LAUNCHCTL` and `RETRO_OS` are test hooks.

## Licence

MIT, see `LICENSE`. Forked skills keep their upstream notice in their own
`NOTICE.md`: jakubkrehel/skills (interface, interface-review, accessibility,
layout, writing), mattpocock/skills (diagnosing-bugs) and LottieFiles
(motion-design); `retro/NOTICE.md` names its own source.
