+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["skills"]
+++
# `merge-when-green` step 1d accepts a head behind its base when no path overlaps

## Question

greengate f96 measured 1550 merged pull requests over two weeks: 478 rebase rounds, 274 of them (57%) with no path overlap with the new base commits. Its Resolution keeps option (a): a branch behind its base goes on when the trial merge (`git merge-tree`) is clean and no path changed on the base since the fork point is a path of the branch. Any overlap, conflict or unreadable answer refuses as today.

Apply that to step 1d of `merge-when-green`, which refuses to merge a head that does not contain its base. Does step 1d accept a clean, no-overlap head behind its base, and keep refusing the other cases?

## Look at

- `parts/gate/skills/merge-when-green/SKILL.md`, step 1d, and its tests.
- greengate `docs/programmes/follow-ups/f96-behind-base-refusal-restarts-the-gate-for-no-overlap.md`, Resolution "Option kept: (a)", for the rule and its risk: a semantic conflict between different files is caught only by CI on `main`.
- greengate `docs/programmes/follow-ups/f98-land-accepts-behind-base-without-overlap.md`: the `land` half of the same option, filed there. `greengate ship` needs no change.
- `t23` in this map, closed: its question was the round cap of step 1d, not the refusal, so it does not cover this.

## Answer looks like

A merged change to step 1d with a test for each case: a clean no-overlap behind head is accepted; one with an overlap, a conflict or an unreadable trial merge is refused as today.

## Done when

Step 1d accepts a clean no-overlap behind head in a test, refuses the other three cases in tests, and the change is merged on green.
