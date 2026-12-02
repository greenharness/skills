# Plans

An approved plan is the first commit of its task branch. This directory is history, read on demand,
and never loaded into every session. What is
true now lives in the rest of `docs/`; what was decided lives in
`docs/adr/`.

**File name.** `YYYY-MM-DD-<slug>.md`. The date is the approval date. The
slug is the plan's H1 in kebab-case, five words at most.

## Template

```markdown
---
status: active            # active | done | abandoned | imported
plan-id: p-…              # copied from the plan-mode file; greenbelay plan-panel writes it
branch: feat/<name>
repos: [<this-repo>]      # every repository the plan touches
adrs: []                  # records this plan adds or relies on
ticket: <map-repo>:<programme>/<id>  # only when it resolves a programme ticket you claimed
---
# <Title>

## Goal
What changes for whom, in two or three sentences.

## Non-goals
What this deliberately leaves alone.

## Code review
The expert profiles that review the code at the close, beside
implementation-review: one line per repository, from
`greenbelay plan-panel --code-review`.
- <repo>: backend, lang:<language>, unix (tui left out: <reason>)
- <other-repo>: none — <reason>

## Behaviour
The observable behaviour after the change. This is the spec. Link a picked
artboard here when one exists (handoff.prove-fidelity).

## Preview
evidence: <why the person will have nothing left to judge: the visible change
is one this plan decides, and the screenshot comparison will show nothing else>

Optional, for an interface change; delete the section to have the
person preview the commit as usual. The `evidence:` line must stay the first
line under the heading.

## Phases
Each phase names, in backticks, every file it touches: the review panel is
seated from those files' types. A release or docs phase names its files too
(`CHANGELOG.md`; where the repository has a `changes/` directory, the
fragment `changes/<slug>.md` that `amont changelog new` writes, never an edit
under `## Unreleased`). A phase that names no file brings back the panel of every
area the repositories have.
- [ ] Phase 1 — <one line>: `src/<file>.rs`, `docs/<file>.md`; becomes one
  or more commits
- [ ] 🧑 decision: <question the person answers, with 2–4 options>
- [ ] Phase 2 — … `CHANGELOG.md`

### 🧑 Your steps
- `<the exact command or action>` — because <why the agent cannot run it>

Only what the agent cannot run goes here: a plugin reinstall, a restart of
Claude Code or a coordinator, a one-time password, a secret, a browser
click, a trust grant at a real terminal, `sudo`. One plain `- ` bullet per
step, never a `- [ ]` checkbox, the command alone in backticks so a copy
takes only it. Leave the heading out when there are none. The block is
neither a phase nor a decision; `plan-panel` counts it as `steps:`. A
`Phase N` item written after it still counts as a phase.

What no file shows goes in the machine comment the `plan-review` skill
adds: `adds=contract` when the plan adds a module, crate or repository, or
changes a contract another repository consumes (architect and product
owner); `adds=screen` when the Behaviour adds a screen or a flow (UX
research and game UX).

## Decision log
- YYYY-MM-DD — <decision>, because <reason>. (A scope change is recorded
  here, never as a silent rewrite of the sections above. A lasting decision
  becomes an ADR and is linked from here.)

## Verification
Per phase: what is driven → what should be observed → what was observed.
- Phase 1: open `/settings`, toggle "Compact" → list density changes and
  survives a reload → <result, screenshot path>
- "Tests pass" is not a check.

## Outcome
Filled when the plan closes: what shipped, what did not, and what surprised.
```

## Status

| status | meaning | editable |
|---|---|---|
| `active` | phases open | tick phases; append Decision log, Verification, Outcome |
| `done` | every phase implemented and verified | frozen; a follow-up is a new plan |
| `abandoned` | stopped, with the reason in Outcome | frozen |
| `imported` | a legacy plan moved here, completion not established | frozen |

Merge state is never written here; git records it.

## Pointer files

A plan that spans repositories lives in the one that owns its decision.
Each other repository carries a pointer with the same file name:

```markdown
---
canonical: decisions:docs/plans/2026-09-28-plans-and-preview.md
phases: [2]               # the phases this repository carries
ticket: <map-repo>:<programme>/<id>  # a ticket plan only: the canonical plan's key
canonical-plan-id: p-…    # a ticket plan only: the canonical plan's plan-id
status: active            # this repository's slice only
---
Part of [<title>](<link to the canonical plan>).

## Code review

- <this repository>: <its line from the canonical plan, verbatim>
```

The `## Code review` section holds only this repository's line, copied
verbatim from the canonical plan's section. The push gate reads it from the
branch, so the declaration is versioned with the commit
and an approval from the session carries. The section must declare this
repository, either profiles or `none — <reason>`; an empty one, one that
names only other repositories, or one that does not parse holds the push. A pointer without the section
falls back to its canonical plan, read from the checkout, and gets no session
carry.
