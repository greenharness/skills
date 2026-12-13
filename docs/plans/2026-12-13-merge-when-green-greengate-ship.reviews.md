# Full reviews: merge-when-green calls greengate ship

Round 1: backend approve-with-changes (7 findings, all accepted); lang:python approve-with-changes (4, 3 accepted, 1 duplicate).

Round 2: both approve-with-changes, medium and low only, carried into implementation:
- pin every exit row's own action phrase (done in the test);
- record the observed `ship` run in the ticket Resolution after the merge, not the PR body;
- drop "timeout set above --wait" and keep `run_in_background` or `--wait 540`;
- every `ship` rerun counts toward the cap of 3;
- the docs/ship.md comparison is manual and later drift shows in the 14-day exit 2 and 13 rates.
