"""plan-review and worktree-task F4b: unescape a reviewer's result before a copy (f510)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEP = "`&lt;` to `<`, `&gt;` to `>`, then `&amp;` to `&`, `&amp;` last"


def text(skill):
    p = ROOT / f"parts/workflow/skills/{skill}/SKILL.md"
    return re.sub(r"\s+", " ", p.read_text(encoding="utf-8"))


class UnescapeStep(unittest.TestCase):
    def test_plan_review_names_the_step(self):
        self.assertIn(STEP, text("plan-review"))

    def test_worktree_task_names_the_step(self):
        self.assertIn(STEP, text("worktree-task"))


if __name__ == "__main__":
    unittest.main()
