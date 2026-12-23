+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# Bound the retro-weekly TERM-ignoring stub loops

## Question

The two tests in `tests/test_retro_weekly.py` that use a `claude` stub
which ignores TERM (`test_term_with_a_claude_that_ignores_term_still_exits`
and `test_a_claude_that_ignores_term_is_killed`) run stub loops over
`sleep 1` with no bound. If the test runner, the `retro-weekly` script and
its watchdog subshell are all killed, no cleanup runs and the stub keeps
looping forever. Pid 84358 leaked in a similar way on 2026-12-18, from a mutation run before the `kill_pidfile` cleanups existed
(see deft-cairn's Resolution); it was stopped on 2026-12-23. Bound both stub
loops so they exit by themselves.

## Look at

- `tools/retro-weekly/retro-weekly`: the `kill -0 ... && kill -9` cleanup
  path near lines 234-237 and 364-367.
- `tests/test_retro_weekly.py` near lines 421 and 609: the two TERM-ignoring
  tests and their `kill_pidfile` cleanups (added by commit 2599473).

## Answer looks like

- Each stub loop has an upper bound of at least 60 s (an iteration count or
  a deadline), well above the tests' 20 s allowance, so the stub exits on its
  own and does not satisfy the test by itself.
- Both tests still pass: run `python3 -m unittest tests.test_retro_weekly -v`
  (the repository's configured runner is `python3 -m unittest discover -s tests -v`).
- Both tests still fail when `kill -9` is removed from the path each one
  covers (`tools/retro-weekly/retro-weekly` near lines 237 and 367), so the
  tests keep guarding the KILL cleanup.
- With the stub alive, KILL both the test runner and the `retro-weekly`
  script (including its watchdog subshell). Wait for the bound to expire,
  then list processes and find no stub left with its command line. A runner
  killed alone is not enough: the script's own watchdog can kill the stub
  (the stub is killed about 5 s after its 1 s timeout in the second test,
  and after its 1200 s default in the first).
