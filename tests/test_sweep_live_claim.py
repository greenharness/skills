"""A worktree whose ticket claim is live is kept, by classify and by remove."""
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
        with self.board(({self.path: None}, ""), ({self.path: owner("live")}, "")):
            self.assertTrue(self.classify())
            ok, why = sweep.remove(self.wt)
        self.assertFalse(ok)
        self.assertIn("ticket claim live", why)
        self.assertTrue(self.path.exists())


if __name__ == "__main__":
    unittest.main()
