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
        self.removing = root / "removing.jsonl"
        self.wt = sweep.Worktree(path=self.path, primary=self.repo, branch="feat/x",
                                 head=sh(self.path, "rev-parse", "HEAD"))
        self.repo_model = sweep.Repo(path=self.repo, base="main")
        # Never reach the machine's real watchman from a test.
        real_which = sweep.shutil.which
        no_watchman = mock.patch.object(
            sweep.shutil, "which", side_effect=lambda name, *a, **k: None if name == "watchman" else real_which(name, *a, **k))
        no_watchman.start()
        self.addCleanup(no_watchman.stop)
        # No ticket claim: the board is not the subject of these tests.
        no_claim = mock.patch.object(sweep, "live_claim", return_value=None)
        no_claim.start()
        self.addCleanup(no_claim.stop)
        no_claim_now = mock.patch.object(sweep, "live_claim_now", return_value=None)
        no_claim_now.start()
        self.addCleanup(no_claim_now.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def record(self, head=None, offset=0.0, cleared=False):
        """An attempt line for the worktree; offset shifts its time, cleared
        appends the clean-refusal line after it."""
        lines = [{"path": str(self.path), "primary": str(self.repo),
                  "head": head or self.wt.head, "time": time.time() + offset}]
        if cleared:
            lines.append({"path": str(self.path), "cleared": True, "time": time.time() + offset + 1})
        self.removing.write_text("".join(json.dumps(line) + "\n" for line in lines))

    def classify(self):
        def stop(*_a, **_k):
            raise PastTheDirtGate
        with mock.patch.object(sweep, "REMOVING_FILE", self.removing), \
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
        with mock.patch.object(sweep, "REMOVING_FILE", self.removing), \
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

    def test_watchman_cookies_do_not_hold_and_do_not_block_removal(self):
        cookie = self.path / ".watchman-cookie-host.local-868-5742"
        cookie.write_text("")
        self.assertTrue(self.classify(), self.wt.reason)
        with mock.patch.object(sweep, "REMOVING_FILE", self.removing), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                mock.patch.object(sweep, "record_removed", return_value=True), \
                mock.patch.object(sweep, "rooted", return_value=[]), \
                mock.patch.object(sweep.shutil, "which", return_value=None):
            ok, why = sweep.remove(self.wt)
        self.assertTrue(ok, why)
        self.assertFalse(self.path.exists())

    def test_a_cookie_like_file_in_a_subdirectory_still_holds(self):
        (self.path / "d").mkdir()
        (self.path / "d" / ".watchman-cookie-host-1-2").write_text("")
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_staged_edit_then_unlinked_file_holds(self):
        self.record()
        (self.path / "a.txt").write_text("edited\n")
        sh(self.path, "add", "a.txt")
        (self.path / "a.txt").unlink()
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_cleared_attempt_holds(self):
        self.record(cleared=True)
        (self.path / "a.txt").unlink()
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_attempt_at_another_head_holds(self):
        self.record(head="0" * 40)
        (self.path / "a.txt").unlink()
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_attempt_older_than_the_worktree_holds(self):
        self.record(offset=-3600)
        (self.path / "a.txt").unlink()
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_non_ascii_modified_path_holds(self):
        write(self.path, "caf\u00e9 \u00fc.txt", "one\n")
        sh(self.path, "add", "-A")
        sh(self.path, "commit", "-qm", "unicode")
        self.wt.head = sh(self.path, "rev-parse", "HEAD")
        self.record()
        (self.path / "caf\u00e9 \u00fc.txt").write_text("edited\n")
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_remove_writes_attempt_then_cleared_on_refusal(self):
        (self.path / "new.txt").write_text("x\n")
        with mock.patch.object(sweep, "REMOVING_FILE", self.removing), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                mock.patch.object(sweep, "record_removed", return_value=True), \
                mock.patch.object(sweep, "rooted", return_value=[]), \
                mock.patch.object(sweep, "log"):
            ok, _ = sweep.remove(self.wt)
        self.assertFalse(ok)
        lines = [json.loads(line) for line in self.removing.read_text().splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["head"], self.wt.head)
        self.assertTrue(lines[1]["cleared"])

    def test_not_in_removed_jsonl_still_holds(self):
        (self.path / "a.txt").unlink()
        self.assertFalse(self.classify())
        self.assertIn("uncommitted", self.wt.reason)

    def test_remove_failure_logs_stderr(self):
        (self.path / "new.txt").write_text("x\n")
        logged = []
        with mock.patch.object(sweep, "REMOVING_FILE", self.removing), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                mock.patch.object(sweep, "record_removed", return_value=True), \
                mock.patch.object(sweep, "rooted", return_value=[]), \
                mock.patch.object(sweep, "log", side_effect=logged.append):
            ok, _ = sweep.remove(self.wt)
        self.assertFalse(ok)
        self.assertTrue(any(m.startswith("REMOVE-FAILED") and "untracked" in m for m in logged), logged)

    def remove_with(self, **patches):
        with mock.patch.object(sweep, "REMOVING_FILE", self.removing), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                mock.patch.object(sweep, "record_removed", return_value=True), \
                mock.patch.object(sweep, "rooted", return_value=[]), \
                mock.patch.object(sweep, "log"):
            return sweep.remove(self.wt)

    def test_signal_killed_removal_leaves_one_uncleared_attempt(self):
        real_run = sweep.run

        def killed(args, **kwargs):
            if "remove" in args and "worktree" in args:
                kwargs["status_sink"].append(-9)
                return False, ""
            return real_run(args, **kwargs)
        with mock.patch.object(sweep, "run", side_effect=killed):
            ok, _ = self.remove_with()
        self.assertFalse(ok)
        lines = [json.loads(line) for line in self.removing.read_text().splitlines()]
        self.assertEqual(len(lines), 1)
        self.assertNotIn("cleared", lines[0])

    def test_git_that_never_started_clears_the_attempt(self):
        real_run = sweep.run

        def never_started(args, **kwargs):
            if "remove" in args and "worktree" in args:
                return False, ""            # OSError path: no status recorded
            return real_run(args, **kwargs)
        with mock.patch.object(sweep, "run", side_effect=never_started):
            ok, _ = self.remove_with()
        self.assertFalse(ok)
        lines = [json.loads(line) for line in self.removing.read_text().splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[1].get("cleared"))

    def test_watch_del_runs_after_attempt_and_before_remove(self):
        events = []
        real_run = sweep.run
        real_attempt = sweep.record_attempt

        def spy(args, **kwargs):
            if args[:2] == ["watchman", "watch-del"]:
                events.append(("watch-del", args[2]))
                return True, ""
            if "remove" in args and "worktree" in args:
                events.append(("remove", None))
            return real_run(args, **kwargs)

        def attempt(wt):
            events.append(("attempt", None))
            return real_attempt(wt)
        with mock.patch.object(sweep.shutil, "which", return_value="/fake/watchman"), \
                mock.patch.object(sweep, "run", side_effect=spy), \
                mock.patch.object(sweep, "record_attempt", side_effect=attempt):
            ok, why = self.remove_with()
        self.assertTrue(ok, why)
        self.assertEqual(events, [("attempt", None), ("watch-del", str(self.path)), ("remove", None)])

    def test_nested_worktree_without_git_file_is_unknown_and_primary_untouched(self):
        write(self.repo, "AGENTS.md", "one\n")
        sh(self.repo, "add", "AGENTS.md")
        sh(self.repo, "commit", "-qm", "agents")
        nested = self.repo / "nested-wt"
        sh(self.repo, "worktree", "add", "-q", "-b", "feat/n", str(nested))
        (self.repo / "AGENTS.md").write_text("edited\n")
        (nested / ".git").unlink()
        self.wt = sweep.Worktree(path=nested, primary=self.repo, branch="feat/n",
                                 head=sh(self.repo, "rev-parse", "HEAD"))
        self.wt.drop.append("AGENTS.md")
        self.record()
        self.assertFalse(self.classify())
        self.assertEqual(self.wt.verdict, sweep.UNKNOWN)
        self.assertIn("not its own top level", self.wt.reason)
        ok, _ = self.remove_with()
        self.assertFalse(ok)
        self.assertEqual((self.repo / "AGENTS.md").read_text(), "edited\n")
        self.assertTrue(nested.exists())

    def test_non_empty_or_oddly_named_cookie_holds(self):
        for name, body in ((".watchman-cookie-host-1-2", "x"), (".watchman-cookie-host", "")):
            with self.subTest(name=name):
                (self.path / name).write_text(body)
                self.assertFalse(self.classify())
                self.assertIn("uncommitted", self.wt.reason)
                (self.path / name).unlink()


if __name__ == "__main__":
    unittest.main()
