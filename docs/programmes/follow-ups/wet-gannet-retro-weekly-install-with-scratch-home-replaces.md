+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# retro-weekly install with scratch HOME replaces the login job

## Question

Running `retro-weekly install` with a scratch `HOME` replaces the launchd job
of the real login session. The install should refuse, or use a different
label, when `HOME` is not the user's own home.

## Look at

- The `retro-weekly` install path in skills: the launchd label and the plist
  it writes under `HOME`.
- The Resolution of [hasty-alder](https://github.com/fredericrous/relais/blob/main/docs/programmes/relais-modularise/hasty-alder-grh-releases-the-catalog-marker.md)
  (relais): the released grh was run in a scratch home, which is how this
  came up.

## Answer looks like

- `retro-weekly install` with a `HOME` other than the user's own refuses, or
  writes a job under a different label, and leaves the login session's job
  unchanged.
- A test runs the install under a scratch `HOME` and checks that the existing
  job's label and plist are untouched.
