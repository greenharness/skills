"""worktree-task F2 and F7 step 2: measure before reading an image."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = re.sub(
    r"\s+", " ",
    (ROOT / "parts/workflow/skills/worktree-task/SKILL.md").read_text(encoding="utf-8"),
)


class MeasureFirst(unittest.TestCase):
    def test_f2_never_reads_a_debug_probe_back(self):
        self.assertIn(
            "a debug probe (a shot taken to see what the page does) is never "
            "read back: it is a `browser-check` question",
            TEXT,
        )

    def test_f7_measures_before_reading(self):
        self.assertIn("**Measure before reading:** run `cmp before.jpg after.jpg`", TEXT)

    def test_f7_opens_at_most_one_pair(self):
        self.assertIn(
            "open at most one pair, only for what numbers cannot show on a "
            "picked artboard. Never open a debug probe.",
            TEXT,
        )


if __name__ == "__main__":
    unittest.main()
