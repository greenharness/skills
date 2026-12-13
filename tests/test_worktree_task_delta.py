"""worktree-task F4b step 6: a fix of a Delta's findings starts no new round."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "parts/workflow/skills/worktree-task/SKILL.md"
TEXT = SKILL.read_text(encoding="utf-8")


def step_six():
    """F4b step 6, from its first words to the next bullet, one space per gap."""
    i = TEXT.index("`approve`, or `approve-with-changes` with every finding fixed or")
    j = TEXT.index("\n  - Never write under", i)
    return re.sub(r"\s+", " ", TEXT[i:j])


class DeltaEndsTheRounds(unittest.TestCase):
    def setUp(self):
        self.step = step_six()

    def test_delta_findings_never_start_round_one(self):
        self.assertIn("A Delta's `approve-with-changes` ends the rounds**, for each seat", self.step)
        self.assertIn("its findings never start a round 1", self.step)

    def test_one_commit_per_round(self):
        self.assertIn("Each round's fixes land as one commit", self.step)

    def test_wording_finding_disposition(self):
        self.assertIn("`deliberate: wording, after the Delta`", self.step)

    def test_confirming_delta_on_the_interdiff(self):
        self.assertIn(
            "Every fix of a Delta's findings gets the **confirming Delta**: "
            "one more Delta on `review-brief --interdiff <head>`, "
            "never a fresh round 1",
            self.step,
        )

    def test_correctness_defect_goes_to_the_person(self):
        self.assertIn("Nothing fixed after it is reviewed again", self.step)
        self.assertIn("any finding it raises beyond cosmetic style or placement", self.step)
        self.assertIn("a doctest, a directive, a false claim) goes to the person", self.step)

    def test_plan_only_fix_needs_no_pass(self):
        self.assertIn("A fix confined to `docs/plans/` needs no pass at all", self.step)

    def test_confirming_delta_is_the_bound_exception(self):
        exception = self.step.index("the one exception to the bound below")
        self.assertLess(exception, self.step.index("There is no third pass"))


if __name__ == "__main__":
    unittest.main()
