+++
type = "task"
mode = "afk"
status = "closed"
blocked_by = []
repos = ["skills"]
+++
# Does anything warn when the ubuntu-24.04 CI pin can be lifted

## Question

Filed 2026-12-14 from t13's Resolution (PR #104, merged `30e4c48`). The Linux
CI job is pinned to `ubuntu-24.04` because Playwright 1.60.0 has no headless
shell for ubuntu 26.04, now `ubuntu-latest`. The pin's `holds-until` comment in
`.github/workflows/ci.yaml` is the only record: nothing warns when
`PLAYWRIGHT_VERSION` supports 26.04.

Should a check report that the pin can be lifted, or is the comment enough?

## Look at

- `.github/workflows/ci.yaml`: the matrix `os` line and its `holds-until`.
- `parts/workflow/skills/browser-check-runner/run.mjs`: `PLAYWRIGHT_VERSION`.
- Whether the repository's rules already scan `holds-until` comments.

## Answer looks like

Either a dated check or a test that fails or warns once the pinned Playwright
ships a headless shell for ubuntu 26.04, or a Resolution that says the comment
is enough and why.

## Resolution

gist: The comment is enough: no check is added, because the pin can only be lifted by a deliberate edit its comment already names, and the cost of leaving it is small.

The `holds-until` comment is the repository's standing convention for a
deferral (`change.a-deferral-names-its-ceiling`; `implementation-review`
asks for it, and `sweep.py` and `retro-weekly` carry the same bare comment),
and no rule or test scans those comments. A check for this one would need
either the network (Playwright's browser registry) or a hand-kept table of
shells per ubuntu release: a second record that goes stale as the comment
does. The pin can only become liftable when someone edits
`PLAYWRIGHT_VERSION` in `run.mjs`, and the comment names exactly that
constant, so the person bumping it is pointed at the pin. Leaving it stale
costs only an older runner image; GitHub retiring `ubuntu-24.04` would fail
the job loudly. Nothing changed in code or config; no follow-up filed.
