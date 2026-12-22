# Clean rebase rounds are not counted: full reviews

- backend (sonnet), round 1 approve-with-changes, 30k, 42 s: "clean" defined
  positively and review findings counted (high, accepted); both counts survive
  the return to step 1 (medium, accepted); verification cases for the 10 bound
  and a red check (low, accepted). Round 2 approve-with-changes, 25k, 23 s:
  all resolved; name the green `rc=0` round, which goes on to merge, so "any
  other outcome stops" does not catch it (medium, carried into implementation,
  with a verification case (e)).
- lang:python (sonnet), round 1 approve-with-changes, 42k, 457 s: `HELD wait:`
  instead of `HELD base-moving:`, which relais classes as the person's (high,
  accepted, confirmed in relais `hold_class`); positive "clean" (medium,
  accepted, same as backend's); pin both definitions and the old sentence's
  absence (medium, accepted). Round 2 approve-with-changes, 15k, 13 s: all
  resolved; the same `rc=0` finding (low, carried).
