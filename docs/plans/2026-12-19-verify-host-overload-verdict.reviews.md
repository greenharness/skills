# Full reviews: verify reports host overload as its own blocker

## backend (sonnet-5-5), round 1: approve-with-changes (16k, 15 s)

1. medium: the threshold of 30 rests on few samples; state the arithmetic and call it provisional. Accepted.
2. medium: overload could excuse a real bug; bound repeats, a third goes to the person. Accepted (the second load reading at Launch start dropped; the cap bounds the risk).
3. medium: name how F2 detects the verdict (exit 75, `fail: overloaded:`), and `load unknown` without `getloadavg`. Accepted.
4. low: a stub launcher as an observable check. Rejected: no launcher ships here; a stub would test only itself. The red-then-green text test is the check.
5. low: say the text is guidance for generated skills. Accepted.

## backend, round 2: approve-with-changes (18k, 8 s)

All five resolved. Carried into implementation: Verification should name what the test pins; the Picture lacks the third-in-a-row escalation; one long line.

## codex (high effort): approve-with-changes

1. high: the bullet conflicted with Launch's exit contract (1 on a stall, `128 + signum` on a signal, stdout the pidfile path). Accepted: 75 only after a clean teardown, on stderr, the rest kept.
2. medium: only timing failures qualify; an assertion, a startup exception or a missing prerequisite keeps its verdict. Carried into implementation (done in the text).
3. medium: record the load on passes too, so the threshold can be recalibrated. Carried into implementation (a ready Launch prints its load on stderr).

## backend, re-run after codex: approve-with-changes (22k, 9 s)

Codex's high resolved. Carried: Verification should name the precedence the test pins; the Picture omits the teardown step.
