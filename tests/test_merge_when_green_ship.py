"""merge-when-green hands GitHub PRs to `greengate ship` and pins each exit code."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "parts/gate/skills/merge-when-green/SKILL.md"
TEXT = SKILL.read_text(encoding="utf-8")


def section(start, end):
    i = TEXT.index(start)
    return TEXT[i:TEXT.index(end, i)]


class MergeWhenGreenShip(unittest.TestCase):
    def test_calls_ship(self):
        self.assertIn("greengate ship <n>", TEXT)

    def test_each_exit_code_has_a_row(self):
        table = section("| Exit |", "**Manual path** (steps")
        for code in ("0", "1", "2", "10", "11", "12", "13", "75", "130, 143"):
            self.assertRegex(table, rf"(?m)^\| {re.escape(code)} \|", code)

    def test_never_merges_by_hand_on_red_or_pending(self):
        table = section("| Exit |", "**Manual path** (steps")
        self.assertEqual(table.count("Never merge by hand"), 3)

    def test_row_actions(self):
        table = section("| Exit |", "**Manual path** (steps")
        rows = {r.split("|")[1].strip(): r for r in table.splitlines()[2:] if r.startswith("|")}
        want = {
            "0": "step 7 (handoff)",
            "1": "Manual path",
            "2": "greengate ship --help",
            "10": "Never merge by hand",
            "11": "Never merge by hand",
            "75": "`rerun:` line",
            "12": "why:",
            "13": "gh pr view",
            "130, 143": "nothing merged",
        }
        self.assertNotIn("pending", rows["11"])
        self.assertIn("at most 6 times", rows["75"])
        self.assertIn("TIMEOUT: checks still pending", rows["75"])
        self.assertEqual(set(rows), set(want))
        for code, phrase in want.items():
            self.assertIn(phrase, rows[code], code)

    def test_ship_call_alone_and_foreground(self):
        self.assertIn("alone in its command:", TEXT)
        self.assertIn("--wait 540", TEXT)
        self.assertIn("600000 ms", TEXT)
        self.assertNotIn("default 3600", TEXT)

    def test_exit_13_reads_before_rerun(self):
        row = section("| 13 |", "| 1 |")
        self.assertIn("gh pr view", row)
        self.assertIn("Never run `ship` blindly twice", row)

    def test_forgejo_rnd_docs_only_stay_manual(self):
        path = section("1c. **Choose the path.**", "**One call: ")
        for word in ("Forgejo", "forgejo-merge", "`rnd`", "docs-only"):
            self.assertIn(word, path)

    def test_auto_merge_still_banned(self):
        self.assertRegex(TEXT, r"(?m)^Standing rule: \*\*never use `gh pr merge --auto`")
        self.assertIn("Never run `gh pr merge` or `--auto`", TEXT)

    def test_manual_steps_kept(self):
        for step in ("2. **Wait for the checks", "4. **If all required checks", "6. **After a merge"):
            self.assertIn(step, TEXT)

    def test_manual_path_waits_with_the_verb_not_a_loop(self):
        step = section("2. **Wait for the checks", "2b. ")
        self.assertIn("greengate ci wait --pr <n> --wait 540", step)
        self.assertNotIn("sleep", step)
        tag = (ROOT / "parts/gate/skills/tag-release/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("greengate ci wait --run <run-id>", tag)
        self.assertNotIn("gh run view <run-id>", tag)


if __name__ == "__main__":
    unittest.main()
