+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Fit the relais verify limit of check.sh to the test suite

## Question

From t30 (run `run-66345aca3d0d6-e1b6`). `relais.toml` gives
`./scripts/check.sh` 120 s, but the script also runs the whole test suite,
which took 189 s in that run (host load 375 to 815). The run ended
`blocked (baseline_unrunnable)`, so a loaded host can block every relais run
on this repository. Measure the script's duration and either raise the limit
or stop running the suite twice (the profile already runs `unittest
discover` with 300 s).

## Look at

- `relais.toml`, `scripts/check.sh`, `.github/workflows/`.
- The limit is executable authority, hashed into the relais trust grant: a
  change to it is reviewed.

## Answer looks like

A merged PR after which the verify profile's commands fit their limits on the
base tree, with the measured durations.
