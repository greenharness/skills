+++
type = "task"
mode = "afk"
status = "ready"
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
