"""A removal killed mid-delete is finished by a later sweep."""
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from test_sweep_content_on_base import sh, write
from test_sweep_loads import load_sweep

sweep = load_sweep()


class PastTheDirtGate(Exception):
    pass


class InterruptedRemove(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name).resolve()
        self.repo = root / "r"
        self.repo.mkdir()
        sh(self.repo, "init", "-q", "-b", "main")
        write(self.repo, "a.txt", "one\n")
        write(self.repo, "b.txt", "two\n")
        sh(self.repo, "commit", "-qm", "base")
        self.path = root / "r-wt-x"
        sh(self.repo, "worktree", "add", "-q", "-b", "feat/x", str(self.path))
        self.removed = root / "removed.jsonl"
        self.wt = sweep.Worktree(path=self.path, primary=self.repo, branch="feat/x",
                                 head=sh(self.path, "rev-parse", "HEAD"))
        self.repo_model = sweep.Repo(path=self.repo, base="main")

    def tearDown(self):
        self.tmp.cleanup()

    def record(self):
        self.removed.write_text(json.dumps(
            {"path": str(self.path), "time": time.time(), "primary": str(self.repo)}) + "\n")

    def classify(self):
        def stop(*_a, **_k):
            raise PastTheDirtGate
        with mock.patch.object(sweep, "REMOVED_FILE", self.removed), \
                mock.patch.object(sweep, "START_CWD", None), \
                mock.patch.object(sweep, "audit_snapshot", return_value=None), \
                mock.patch.object(sweep, "session_verdict", return_value=({}, "")), \
                mock.patch.object(sweep, "ensure_fetched", side_effect=stop):
            try:
                sweep.local_gates(self.wt, self.repo_model)
            except PastTheDirtGate:
                return True
            return False

    def test_pure_deletions_of_a_recorded_worktree_are_not_held(self):
        self.record()
        (self.path / "a.txt").unlink()
        (self.path / "b.txt").unlink()
        self.assertTrue(self.classify(), self.wt.reason)
        self.assertEqual(sorted(self.wt.drop), ["a.txt", "b.txt"])

    def test_remove_restores_then_removes_without_force(self):
        self.record()
        (self.path / "a.txt").unlink()
        self.assertTrue(self.classify())
        calls = []
        real_run = subprocess.run

        def spy(args, **kwargs):
            calls.append((args, kwargs))
            return real_run(args, **kwargs)
        with mock.patch.object(sweep, "REMOVED_FILE", self.removed), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                mock.patch.object(sweep, "record_removed", return_value=True), \
                mock.patch.object(sweep, "rooted", return_value=[]), \
                mock.patch.object(sweep.subprocess, "run", side_effect=spy):
            ok, _ = sweep.remove(self.wt)
        self.assertTrue(ok)
        self.assertFalse(self.path.exists())
        removal = [(a, k) for a, k in calls if "remove" in a and "worktree" in a]
        self.assertEqual(len(removal), 1)
        self.assertNotIn("--force", removal[0][0])
        self.assertIsNone(removal[0][1].get("timeout"))

    def test_a_real_edit_still_holds(self):
        self.record()
        (self.path / "a.txt").unlink()
        (self.path / "b.txt").write_text("edited\n")
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_untracked_file_still_holds(self):
        self.record()
        (self.path / "a.txt").unlink()
        (self.path / "new.txt").write_text("x\n")
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_not_in_removed_jsonl_still_holds(self):
        (self.path / "a.txt").unlink()
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_remove_failure_logs_stderr(self):
        (self.path / "new.txt").write_text("x\n")
        logged = []
        with mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                mock.patch.object(sweep, "record_removed", return_value=True), \
                mock.patch.object(sweep, "rooted", return_value=[]), \
                mock.patch.object(sweep, "log", side_effect=logged.append):
            ok, _ = sweep.remove(self.wt)
        self.assertFalse(ok)
        self.assertTrue(any(m.startswith("REMOVE-FAILED") and "untracked" in m for m in logged), logged)


if __name__ == "__main__":
    unittest.main()
