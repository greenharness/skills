+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Test the merge-cut windows the forge did not cover

## Question

main-condor's Resolution left two windows untested on the throwaway Forgejo
15.0.11 setup (podman, Envoy v1.35 with a 120 s route timeout, a `sleep 150`
hook): a cut after the base ref moved but before Forgejo's own `post-receive`
marked the pull request merged (the added hook ran after that step), and
t24's 405 after an aborted merge, which was not retested cleanly. Run both on
the same throwaway setup and say what the client sees and what the pull
request reads 90 s later. Do not touch the homelab forge.

## Look at

- main-condor's Resolution: the setup, the table, and the "Not covered" line.
- t24's Resolution: the aborted merge and its 405.

## Answer looks like

A Resolution with, for each window, the client's result (status or exit code),
the pull request state and the base ref 90 s after the cut, and the Forgejo
log line for the request.
