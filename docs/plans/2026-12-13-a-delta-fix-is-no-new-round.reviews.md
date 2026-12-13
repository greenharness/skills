# Full reviews: A Delta's fix is no new review round

## Round 1

- backend (sonnet, 16k, 25 s): approve-with-changes. 1 [medium] the confirming Delta's real code defect had no path, accepted. 2 [medium] add a three-plan measure and pin exact phrases: phrases accepted, measure rejected (F3 records only what was observed before the push). 3 [low] a lone wording fix against "one commit", accepted. 4, 5 [low] observations, rejected.
- lang:python (sonnet, 18k, 27 s): approve-with-changes. 1 [high] "ends the review" contradicted "one more Delta", accepted. 2 [medium] the test unspecified, accepted. 3 [low] "one commit" uncheckable, rejected as a duplicate of backend#3. 4 [low] a method for "fails on origin/main", accepted.

## Round 2

- backend (sonnet, 16k, 10 s): approve-with-changes. 1 [medium] say the confirming Delta is the interdiff one, and a fix after it gets no further pass: carried into implementation. 2 [low] pin "land as one commit": carried. 3 [low] observations.
- lang:python (sonnet, 12k, 8 s): approve. 1 [low] name the restore command: carried.

## Final review: Codex

- codex (high effort): approve-with-changes. 1 [high] a comment or Markdown fix can be a correctness defect (a doctest, a directive, an instruction): applied, the correctness case goes to the person.
- backend re-run (sonnet, 15k, 10 s): approve-with-changes. 1 [medium] the second and third Behaviour bullets must agree on a false comment found by the confirming Delta: carried into implementation. 2 [low] "fixed only in docs/plans/" reads ambiguously: carried. 3 [low] pin the correctness-defect sentence: carried.
- lang:python re-run (sonnet, 12k, 7 s): approve.
