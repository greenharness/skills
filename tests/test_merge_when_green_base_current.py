"""merge-when-green merges only a head that contains its base (step 1d)."""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = (ROOT / "parts/gate/skills/merge-when-green/SKILL.md").read_text(encoding="utf-8")
STEP = TEXT[TEXT.index("1d. **Merge only a head"):TEXT.index("2. **Wait for the checks")]


ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV["GIT_CONFIG_GLOBAL"] = "/dev/null"


def git(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True, env=ENV, timeout=30).stdout.strip()


class BaseCurrent(unittest.TestCase):
    def test_text_pins(self):
        for s in ("merge-base --is-ancestor origin/<base> <head-sha>", "baseRefName,headRefOid",
                  "Never `gh pr update-branch`", "greengate land --detach",
                  "re-check the review on the new head", "Any other rc", "never merge", "fetch-failed", "Do not merge", "Rebase the branch onto `origin/<base>`"):
            self.assertIn(s, STEP, s)

    def test_the_turn_is_pinned(self):
        for s in ("merge_turn.py take --repo <worktree> --base <base> --pr <n> --wait 540",
                  "While the checks have not finished, wait for them on the present head (step 2) and do not rebase",
                  "merge-tree --write-tree origin/<base> <head-sha>` exits 1) is rebased at once",
                  "Right before the merge, after the checks are green and the review holds",
                  "alone in its command, in the foreground, with a Bash `timeout` of 600000 ms",
                  "for as long as it exits 75",
                  "After 3 hours of 75, stop without `leave`",
                  "`WAIT: #<n> is green, #<m> holds the turn on <base>; rerun within 30 min to keep the place`",
                  "`HELD wait: <that line>`",
                  "Exit 0: the turn is yours. Read 1d again",
                  "`rc=0`: merge, then `leave`",
                  "follow its receipt with bounded waits of at most 9 minutes",
                  "keeping heartbeat gaps below 20 minutes throughout gates, CI and the review re-check",
                  "outside the line: as in **In turn** below, but with no `take`",
                  "`leave` itself exits non-zero: run it again, at most 3 times",
                  "on exit 10 the place is another worktree's: report it, do not retry",
                  "renew and resume the same receipt, never start another land",
                  "Require a successful land receipt and green checks, then `take` and read 1d again",
                  "A 75 from `take` while you held the turn means ownership is not confirmed: do not merge",
                  "`leave` on every other end: a red gate or check, a conflict, a review finding, a stop",
                  "Exit 10: another worktree is merging this PR; report it and stop",
                  "try `leave` once, and go on with today's rounds",
                  "a merger that ignores the line can advance the base"):
            with self.subTest(pin=s):
                self.assertIn(s, STEP)

    def test_only_a_round_with_a_problem_counts(self):
        for s in ("Otherwise a round **counts** when its rebase conflicted, a push gate or a check on the new head went red, or the review re-check found a problem",
                  "the third counted round hands the PR to the person",
                  "**clean** when the rebase had no conflict, the push landed, every check on the new head is green and the review still holds, yet step 1d reads `rc=1` again",
                  "It does not count",
                  "all green, with the review still holding, and reads `rc=0` goes on to the merge, whatever the counts say",
                  "one that decides green in the PR's mode",
                  "`/merge-when-green <n>`",
                  "never retried as a clean round",
                  "going back to step 1 never resets them",
                  "After 10 clean rounds",
                  "`WAIT: <base> keeps moving, #<n> is green on <short sha>`",
                  "`HELD wait: <that line>`",
                  "never a hand-over"):
            with self.subTest(pin=s):
                self.assertIn(s, STEP)
        self.assertNotIn("At most 3 rounds", STEP)

    def test_rechecked_before_the_merge(self):
        step3 = TEXT[TEXT.index("3. **Read the result BEFORE"):TEXT.index("4. **If all required")]
        self.assertIn("step 1d again", step3)
        self.assertIn("Take the turn (step 1d)", step3)
        rnd = TEXT[TEXT.index("- **Merge** as in step 4"):]
        self.assertIn("step 1d, read again", rnd.splitlines()[0])
        self.assertIn("`take` exits 0", rnd.splitlines()[0])
        self.assertIn("on `rc=1` go **In turn** (1d) and keep the place", rnd.splitlines()[0])

    def test_extracted_command_rc_0_1_128(self):
        cmd = re.search(r"git -C <worktree> fetch[^\n]*", STEP).group(0)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            up, wt = d / "up", d / "wt"
            up.mkdir()
            git(up, "init", "-q", "-b", "main")
            for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false"), ("core.hooksPath", "/dev/null")):
                git(up, "config", k, v)
            git(up, "commit", "-q", "--allow-empty", "-m", "a")
            subprocess.run(["git", "clone", "-q", str(up), str(wt)], check=True, env=ENV, timeout=30)
            head = git(wt, "rev-parse", "HEAD")
            git(up, "commit", "-q", "--allow-empty", "-m", "b")

            def run(base, sha):
                c = cmd.replace("<worktree>", str(wt)).replace("<base>", base).replace("<head-sha>", sha)
                out = subprocess.run(c, shell=True, capture_output=True, text=True, env=ENV, timeout=30).stdout
                return re.search(r"base-current rc=(\d+)", out).group(1)

            self.assertEqual(run("main", head), "1")  # head behind the new tip
            self.assertEqual(run("main", git(up, "rev-parse", "HEAD")), "0")
            self.assertEqual(run("main", "0" * 40), "128")
            git(wt, "remote", "set-url", "origin", str(d / "missing"))
            c = cmd.replace("<worktree>", str(wt)).replace("<base>", "main").replace("<head-sha>", head)
            out = subprocess.run(c, shell=True, capture_output=True, text=True, env=ENV, timeout=30).stdout
            self.assertIn("base-current fetch-failed", out)


if __name__ == "__main__":
    unittest.main()
