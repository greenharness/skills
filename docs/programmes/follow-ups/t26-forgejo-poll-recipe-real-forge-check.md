+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["homelab"]
+++
# Check the Forgejo poll recipe against a real homelab PR

## Question

Filed 2026-12-22 from t24's leftovers (skills PR #137, dotfiles PR #83). The
`forgejo-recipes` poll reads every page of the combined `/status` endpoint and
was tested only against a throwaway Forgejo 15.0.11. The real forge's client
certificate expired on 2026-12-22 at 16:22 GMT, so it has not run there. Once
homelab t182 renews the certificate, run the installed poll recipe unchanged
against a real homelab PR and compare its count of contexts with that PR's
checks. Does it print one verdict per check, with no row lost or doubled?

If the certificate is still expired when this runs, do not renew it: report
`HELD wait: certificate expired, homelab t182 not done`.

## Look at

- The installed recipe `~/.claude/skills/forgejo-recipes/SKILL.md`, and its
  source `dot_claude/skills/forgejo-recipes/SKILL.md.tmpl` in the dotfiles
  checkout (`~/.local/share/chezmoi`).
- A recent homelab PR with checks, for example homelab PR #2426.

## Answer looks like

The poll's printed verdict and its context count for one real homelab PR,
set beside that PR's check list from the forge, with both counts equal and
the verdict matching the checks' states. Recorded in the Resolution with the
command output, the PR number and the date.

## Resolution

gist: on the real homelab forge the installed poll recipe prints one verdict per check, with no context lost or doubled: 47/47 on PR #2426 (GREEN), 56/56 across two pages on PR #2434 (RED, both failures named).

Yes. Run 2026-12-23 at about 18:30 UTC, after homelab t182 renewed the client
certificate (`notAfter=Mar 23 12:23:20 2027 GMT`). The "Poll the checks"
block of `~/.claude/skills/forgejo-recipes/SKILL.md` was pasted unchanged,
with only `<owner>/<repo>` = `fredericrous/homelab`, `<n>` and `<sha>`
filled in. The forge's check list was read independently from
`/commits/<sha>/statuses` (plural), every page, keeping the latest row of each
context by `id`.

| PR | head sha | recipe output | `/status` rows per page | `/statuses` transitions → contexts | same context set |
|---|---|---|---|---|---|
| #2426 (merged) | `1408de22` | `GREEN 47 contexts` | 47, 0, 0, 0, 0, 0 | 177 → 47, all `success` | yes |
| #2434 | `57004707` | `RED 56 contexts` | 50, 6, 0, 0, 0, 0 | 454 → 56, 54 `success`, 2 `failure` | yes |

Recipe output on #2434, verbatim:

```
failure PR Validation / CI green (pull_request)
failure PR Validation / docker-build (services/forgejo-runner, forgejo-runner) (pull_request)
RED 56 contexts
```

The two `failure` lines are exactly the two contexts whose latest row on the
forge is `failure`. #2434 spills onto a second page, so the real forge
exercises the paging the throwaway Forgejo 15.0.11 tested: page 1 holds 50
rows, page 2 the remaining 6, and no context appears twice
(`len(rows) == len(checks)`). On #2426, the earlier symptom (a check
read `pending` for good from `/statuses`) does not recur: all 47 contexts read
`success`. Nothing in the recipe changes.
