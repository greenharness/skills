"""merge-when-green merges by hand, pinned to the head recorded in step 1."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "parts/gate/skills/merge-when-green/SKILL.md"
TEXT = SKILL.read_text(encoding="utf-8")


def section(start, end):
    i = TEXT.index(start)
    return TEXT[i:TEXT.index(end, i)]


class MergeWhenGreenShip(unittest.TestCase):
    def test_no_ship_call(self):
        self.assertNotIn("greengate ship", TEXT)

    def test_step_4_is_the_pinned_merge(self):
        step = section("4. **If all required checks", "5. **If any check")
        self.assertIn("gh pr merge <n> --repo <owner>/<repo> --merge --match-head-commit <head-sha>", step)
        self.assertIn("within step 1's count of 3", step)
        self.assertIn("any other rejection is reported and stops", step)

    def test_merge_outcome_read_before_post_merge_steps(self):
        step = section("4. **If all required checks", "5. **If any check")
        self.assertIn("--json state,headRefOid,mergeCommit", step)
        self.assertIn("`state` is `MERGED` and `headRefOid` equals `<head-sha>`", step)
        self.assertIn("an unreadable outcome or another merged head is reported and stops", step)
        self.assertIn("A queued merge (the PR still `OPEN`)", step)
        self.assertIn("no fast-forward, no handoff", step)

    def test_head_recorded_before_the_decisions(self):
        step = section("1. **Identify the PR.**", "1a. **Read the project mode**")
        self.assertIn("--json number,url,headRefName,headRefOid", step)
        self.assertIn("Record `headRefOid` as `<head-sha>` here, once, before mode selection (1a) and the docs-only exemption (1b)", step)

    def test_decisions_use_the_recorded_head(self):
        mode = section("1a. **Read the project mode**", "1b. **Docs-only exemption")
        self.assertIn("gg_mode <head-sha>", mode)
        self.assertIn("'greensummit/push-gate' <head-sha> --", mode)
        docs = section("1b. **Docs-only exemption", "1d. **Merge only a head")
        self.assertIn("git diff --name-only <base>...<head-sha>", docs)
        wait = section("2. **Wait for the checks", "2b. ")
        self.assertIn("Keep step 1's `<head-sha>`; do not record it again", wait)

    def test_a_moved_head_is_never_merged(self):
        step = section("1. **Identify the PR.**", "1a. **Read the project mode**")
        self.assertIn("never replaces it: one that differs goes back to step 1 without merging", step)
        self.assertIn("restarts at most 3 times in the whole run", step)
        base = section("1d. **Merge only a head", "2. **Wait for the checks")
        self.assertIn("`headRefOid` must equal step 1's `<head-sha>`", base)

    def test_auto_merge_still_banned(self):
        self.assertRegex(TEXT, r"(?m)^Standing rule: \*\*never use `gh pr merge --auto`")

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
