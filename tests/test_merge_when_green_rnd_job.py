"""merge-when-green judges an rnd PR by greensummit/push-gate only when a CI
job posts it; otherwise the status never comes and the merge times out."""
import pathlib
import unittest

TEXT = (pathlib.Path(__file__).resolve().parents[1]
        / "parts/gate/skills/merge-when-green/SKILL.md").read_text()


class RndNeedsTheJob(unittest.TestCase):
    def test_checks_the_head_workflows_for_the_status(self):
        self.assertIn(
            "git -C <worktree> grep -l 'greensummit/push-gate' <head-sha> -- .github/workflows .forgejo/workflows",
            TEXT)

    def test_no_job_falls_back_to_every_check(self):
        self.assertIn("No file: judge the PR in `maintenance`", TEXT)
        self.assertIn("rnd declared, but no CI job posts greensummit/push-gate: judged on every check", TEXT)


if __name__ == "__main__":
    unittest.main()
