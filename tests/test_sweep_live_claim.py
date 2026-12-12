"""A worktree whose ticket claim is live is kept, by classify and by remove."""
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_sweep_content_on_base import sh, write
from test_sweep_loads import load_sweep

sweep = load_sweep()


class PastTheClaimGate(Exception):
    pass


def owner(state):
    return {"session": "s-1", "name": "prog/t42", "state": state}


class LiveClaim(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name).resolve()
        self.repo = root / "r"
        self.repo.mkdir()
        sh(self.repo, "init", "-q", "-b", "main")
        write(self.repo, "a.txt", "one\n")
        sh(self.repo, "commit", "-qm", "base")
        self.path = root / "r-wt-x"
        sh(self.repo, "worktree", "add", "-q", "-b", "prog/p/t42", str(self.path))
        self.wt = sweep.Worktree(path=self.path, primary=self.repo, branch="prog/p/t42",
                                 head=sh(self.path, "rev-parse", "HEAD"))
        self.model = sweep.Repo(path=self.repo, base="main")
        sweep._board_cache.clear()
        real_which = sweep.shutil.which
        p = mock.patch.object(sweep.shutil, "which", side_effect=lambda n, *a, **k: None if n == "watchman" else real_which(n, *a, **k))
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)
        for name in ("STATE_DIR", "LOG_FILE"):
            q = mock.patch.object(sweep, name, root / ("state" if name == "STATE_DIR" else "state/sweep.log"))
            q.start()
            self.addCleanup(q.stop)

    def board(self, *answers):
        """read_board answers in turn: (owners | None, cause)."""
        return mock.patch.object(sweep, "read_board", side_effect=list(answers))

    def classify(self):
        def stop(*_a, **_k):
            raise PastTheClaimGate
        with mock.patch.object(sweep, "START_CWD", None), \
                mock.patch.object(sweep, "audit_snapshot", return_value=None), \
                mock.patch.object(sweep, "session_verdict", return_value=({}, "")), \
                mock.patch.object(sweep, "owns_toplevel", side_effect=stop):
            try:
                sweep.local_gates(self.wt, self.model)
            except PastTheClaimGate:
                return True
            return False

    def test_live_owner_holds_with_the_claim_as_reason(self):
        with self.board(({self.path: owner("live")}, "")):
            self.assertFalse(self.classify())
        self.assertEqual(self.wt.verdict, sweep.HOLD)
        self.assertIn("ticket claim live: prog/t42 / s-1", self.wt.reason)

    def test_stale_no_owner_and_unreadable_board_pass_the_gate(self):
        for answer in [({self.path: owner("stale")}, ""), ({self.path: None}, ""), (None, "boom")]:
            sweep._board_cache.clear()
            with self.board(answer):
                self.assertTrue(self.classify(), self.wt.reason)

    def test_remove_rechecks_without_the_cache(self):
        # classify saw no owner; a claim went live before the removal.
        with self.board(({self.path: None}, ""), ({self.path: owner("live")}, "")), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")):
            self.assertTrue(self.classify())
            ok, why = sweep.remove(self.wt)
        self.assertFalse(ok)
        self.assertIn("ticket claim live", why)
        self.assertTrue(self.path.exists())


class ReadBoard(unittest.TestCase):
    """read_board against real `board --json` shapes, with run() stubbed."""

    def setUp(self):
        self.primary = Path(tempfile.mkdtemp()).resolve() / "r"
        self.primary.mkdir()
        self.addCleanup(lambda: shutil.rmtree(self.primary.parent, ignore_errors=True))
        self.wt = self.primary.parent / "r-wt"
        self.wt.mkdir()

    def board(self, repo_path, owner_obj):
        return json.dumps([{"repo": "r", "path": str(repo_path), "worktrees": [
            {"path": str(self.wt), "branch": "b", "owner": owner_obj}]}])

    def read(self, out, ok=True, which="/bin/greenbelay"):
        with mock.patch.object(sweep.shutil, "which", return_value=which), \
                mock.patch.object(sweep, "run", return_value=(ok, out)):
            return sweep.read_board(self.primary)

    def test_live_owner_is_read_by_path(self):
        owners, cause = self.read(self.board(self.primary, owner("live")))
        self.assertEqual(cause, "")
        self.assertEqual(owners[self.wt]["state"], "live")

    def test_a_row_without_a_path_does_not_hide_the_others(self):
        out = json.dumps([{"repo": "r", "path": str(self.primary), "worktrees": [
            {"path": None, "branch": "kb-vision:feat/x", "owner": None},
            {"path": str(self.wt), "branch": "b", "owner": owner("live")}]}])
        owners, cause = self.read(out)
        self.assertEqual(cause, "")
        self.assertEqual(owners[self.wt]["state"], "live")

    def test_push_snapshots_of_amont_and_greengate_are_recognised(self):
        for name in ("amont-push-62685-5e8e0026e30ef6e7", "greengate-push-62685-5e8e0026e30ef6e7"):
            m = sweep.AMONT_PUSH_RE.match(name)
            self.assertIsNotNone(m, name)
            self.assertEqual(m.group(1), "62685")
        self.assertIsNone(sweep.AMONT_PUSH_RE.match("other-push-62685-5e8e0026e30ef6e7"))

    def test_another_repo_path_is_ignored(self):
        owners, _ = self.read(self.board(self.primary.parent / "other", owner("live")))
        self.assertEqual(owners, {})

    def test_unreadable_boards_name_a_cause(self):
        self.assertEqual(self.read("not json")[0], None)
        self.assertEqual(self.read("", ok=False)[0], None)
        owners, cause = self.read("", which=None)
        self.assertEqual((owners, cause), (None, "greenbelay not on PATH"))

    def test_unavailable_is_reported_once_per_repo(self):
        sweep._board_cache.clear()
        wt = sweep.Worktree(path=self.wt, primary=self.primary, branch="b", head="h")
        with mock.patch.object(sweep, "read_board", return_value=(None, "boom")) as rb, \
                mock.patch.object(sweep, "log"), \
                mock.patch.object(sys, "stderr", new_callable=io.StringIO) as err:
            self.assertEqual(sweep.live_claim(wt), "")
            self.assertEqual(sweep.live_claim(wt), "")
        self.assertEqual(rb.call_count, 1)
        self.assertEqual(err.getvalue().count("claim check unavailable: r: boom"), 1)


if __name__ == "__main__":
    unittest.main()
