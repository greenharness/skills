"""A worktree whose ticket claim is live is kept, by classify and by remove."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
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


STUB = "/stub/greenbelay"


def timed_out(argv):
    raise subprocess.TimeoutExpired(argv, 30)


def undecodable(argv):
    raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")


def says(stdout, returncode=0, stderr=""):
    return lambda argv: subprocess.CompletedProcess(argv, returncode, stdout, stderr)


def shaped(primary, **row):
    """A board whose one row is this repo, with the given fields."""
    return says(json.dumps([{"repo": "r", "path": str(primary), **row}]))


def unanswered(primary):
    """(name, board process or None for a missing binary, expected cause)."""
    bad = "unreadable board output"
    absent = "no row for this repository"
    return [
        ("timeout", timed_out, "timed out"),
        ("missing binary", None, "greenbelay not on PATH"),
        ("non-zero exit", says("", 1, "warning: slow\n  kaput\n"), "warning: slow kaput"),
        ("unparsable", says("not json"), bad),
        ("undecodable", undecodable, bad),
        ("top level not a list", says('{"worktrees": []}'), bad),
        ("repo row not a dict", says('["r"]'), bad),
        ("repo path not a string", says('[{"path": 7, "worktrees": []}]'), bad),
        ("no worktrees field", shaped(primary), bad),
        ("worktrees not a list", shaped(primary, worktrees={}), bad),
        ("worktree row not a dict", shaped(primary, worktrees=["x"]), bad),
        ("worktree path not a string", shaped(primary, worktrees=[{"path": 7}]), bad),
        ("owner not a dict", shaped(primary, worktrees=[{"path": "/x", "owner": "me"}]), bad),
        ("empty board", says("[]"), absent),
        ("only another repo", shaped(primary.parent / "other", worktrees=[]), absent),
    ]


class LiveClaim(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name).resolve()
        self.repo = root / "r"
        self.repo.mkdir()
        sh(self.repo, "init", "-q", "-b", "main")
        write(self.repo, "a.txt", "one\n")
        write(self.repo, "CLAUDE.md", "guide\n")
        sh(self.repo, "commit", "-qm", "base")
        self.path = root / "r-wt-x"
        sh(self.repo, "worktree", "add", "-q", "-b", "prog/p/t42", str(self.path))
        self.wt = sweep.Worktree(path=self.path, primary=self.repo, branch="prog/p/t42",
                                 head=sh(self.path, "rev-parse", "HEAD"))
        self.model = sweep.Repo(path=self.repo, base="main")
        sweep._board_cache.clear()
        sweep._holders_cache.clear()
        no_holds = mock.patch.object(sweep, "read_holders", return_value=({"holds": []}, ""))
        no_holds.start()
        self.addCleanup(no_holds.stop)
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

    def test_stale_and_no_owner_pass_the_gate(self):
        answers = [({self.path: owner(s)}, "") for s in ("stale", "cleared", "gone")]
        for answer in answers + [({self.path: None}, ""), ({}, "")]:
            with self.subTest(answer=answer):
                sweep._board_cache.clear()
                with self.board(answer):
                    self.assertTrue(self.classify(), self.wt.reason)

    # (owner the board gives for this worktree, what the reason names)
    UNTOLD = [(owner("unknown"), "owner state unknown"),
              ({"state": "unknown", "record": "unreadable"}, "owner state unknown"),
              ({"session": "s-1"}, "owner state missing"),
              (owner(None), "owner state missing"),
              (owner(7), "owner state missing"),
              (owner([]), "owner state missing"),
              (owner({}), "owner state missing"),
              (owner("  "), "owner state missing"),
              (owner("paused"), "owner state paused")]

    def test_an_owner_the_board_cannot_tell_is_unknown_at_classify(self):
        for given, cause in self.UNTOLD:
            with self.subTest(given=given):
                sweep._board_cache.clear()
                with self.board(({self.path: given}, "")):
                    self.assertFalse(self.classify())
                self.assertEqual(self.wt.verdict, sweep.UNKNOWN)
                self.assertEqual(self.wt.reason, f"claim check unavailable: r: {cause}")

    def test_an_owner_the_board_cannot_tell_at_the_recheck_keeps_the_worktree(self):
        for given, cause in self.UNTOLD:
            with self.subTest(given=given):
                sweep._board_cache.clear()
                with self.board(({self.path: None}, ""), ({self.path: given}, "")), \
                        mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                        mock.patch.object(sweep, "record_removed") as removed:
                    self.assertTrue(self.classify(), self.wt.reason)
                    ok, why = sweep.remove(self.wt)
                self.assertFalse(ok)
                self.assertEqual(self.wt.verdict, sweep.UNKNOWN)
                self.assertEqual(why, f"claim check unavailable: r: {cause}")
                self.assertTrue(self.path.exists())
                removed.assert_not_called()

    def test_remove_rechecks_without_the_cache(self):
        # classify saw no owner; a claim went live before the removal.
        with self.board(({self.path: None}, ""), ({self.path: owner("live")}, "")), \
                mock.patch.object(sweep, "session_gate", return_value=({}, "")):
            self.assertTrue(self.classify())
            ok, why = sweep.remove(self.wt)
        self.assertFalse(ok)
        self.assertIn("ticket claim live", why)
        self.assertTrue(self.path.exists())

    @contextlib.contextmanager
    def greenbelay(self, *processes):
        """The real read_board and run(), with only the greenbelay process
        faked: each call takes the next process, None meaning not on PATH."""
        queue = list(processes)
        real_run, real_which = subprocess.run, sweep.shutil.which

        def which(name, *a, **k):
            if name != "greenbelay":
                return real_which(name, *a, **k)
            if queue[0] is None:
                queue.pop(0)
                return None
            return STUB

        def run(argv, *a, **k):
            return queue.pop(0)(argv) if argv[0] == STUB else real_run(argv, *a, **k)

        with mock.patch.object(sweep.shutil, "which", side_effect=which), \
                mock.patch.object(sweep.subprocess, "run", side_effect=run), \
                mock.patch.object(sys, "stderr", new_callable=io.StringIO):
            yield
        self.assertEqual(queue, [], "board calls not made")

    def test_every_unanswered_board_is_unknown_at_classify(self):
        for name, process, cause in unanswered(self.repo):
            with self.subTest(name):
                sweep._board_cache.clear()
                self.wt.verdict, self.wt.reason = sweep.SWEEP, ""
                with self.greenbelay(process):
                    self.assertFalse(self.classify())
                self.assertEqual(self.wt.verdict, sweep.UNKNOWN)
                self.assertIn("claim check unavailable: r: ", self.wt.reason)
                self.assertIn(cause, self.wt.reason)

    def test_every_unanswered_board_at_the_recheck_keeps_the_worktree(self):
        guidance = self.path / "CLAUDE.md"
        guidance.write_text("edited\n")
        self.wt.drop = ["CLAUDE.md"]
        answered = shaped(self.repo, worktrees=[])
        for name, process, cause in unanswered(self.repo):
            with self.subTest(name):
                sweep._board_cache.clear()
                with self.greenbelay(answered, process), \
                        mock.patch.object(sweep, "session_gate", return_value=({}, "")), \
                        mock.patch.object(sweep, "record_removed") as removed, \
                        mock.patch.object(sweep, "record_attempt") as attempt, \
                        mock.patch.object(sweep, "release_watchman") as released:
                    self.assertTrue(self.classify(), self.wt.reason)
                    ok, why = sweep.remove(self.wt)
                self.assertFalse(ok)
                self.assertEqual(self.wt.verdict, sweep.UNKNOWN)
                self.assertEqual(why, self.wt.reason)
                self.assertIn("claim check unavailable: r: ", why)
                self.assertIn(cause, why)
                self.assertEqual(guidance.read_text(), "edited\n")
                self.assertIn(f"worktree {self.path}\n", sh(self.repo, "worktree", "list", "--porcelain") + "\n")
                for effect in (removed, attempt, released):
                    effect.assert_not_called()


def hold(slug="p", ticket="t42", session="s-9"):
    return {"kind": "ticket", "holder": {"id": session, "kind": "operator"},
            "resource": {"ticket": {"slug": slug, "id": ticket, "repo_key": "elsewhere"}}}


def answer(*holds, **extra):
    return {"holds": list(holds), "complete": False,
            "partial": {"kind": "local_only", "detail": None}, "skipped": [], **extra}, ""


HELD = "ticket claim live: p/t42 / s-9"


class TicketClaim(unittest.TestCase):
    """Full classify() and remove() of an idle fresh worktree on a ticket branch."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        root = Path(self.scratch.name).resolve()
        self.repo = root / "r"
        self.repo.mkdir()
        sh(self.repo, "init", "-q", "-b", "main")
        write(self.repo, "a.txt", "one\n")
        sh(self.repo, "commit", "-qm", "base")
        sh(self.repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.path = root / "r-wt-x"
        sh(self.repo, "worktree", "add", "-q", "-b", "prog/p/t42", str(self.path))
        reflog = Path(sh(self.path, "rev-parse", "--absolute-git-dir")) / "logs" / "HEAD"
        idle_since = time.time() - (sweep.MIN_IDLE_MINUTES + 5) * 60
        os.utime(reflog, (idle_since, idle_since))
        self.wt = self.worktree()
        self.model = sweep.Repo(path=self.repo, base="main")
        sweep._holders_cache.clear()
        real_which = sweep.shutil.which
        stubs = {
            "STATE_DIR": root / "state", "LOG_FILE": root / "state/sweep.log",
            "REMOVED_FILE": root / "state/removed.jsonl", "REMOVING_FILE": root / "state/removing.jsonl",
            "START_CWD": None,
            "audit_snapshot": mock.Mock(return_value={}),
            "session_gate": mock.Mock(return_value=({}, "")),
            "live_claim": mock.Mock(return_value=None),
            "live_claim_now": mock.Mock(return_value=None),
        }
        for name, new in stubs.items():
            self.patch(sweep, name, new)
        # Neither a real relais nor a real watchman is ever run.
        self.patch(sweep.shutil, "which",
                   lambda n, *a, **k: None if n in ("relais", "greenlift", "watchman") else real_which(n, *a, **k))
        self.patch(sys, "stderr", io.StringIO())

    def patch(self, target, name, new):
        patcher = mock.patch.object(target, name, new)
        patcher.start()
        self.addCleanup(patcher.stop)

    def worktree(self, path=None, branch="prog/p/t42"):
        path = path or self.path
        return sweep.Worktree(path=path, primary=self.repo, branch=branch,
                              head=sh(path, "rev-parse", "HEAD"))

    def holders(self, *answers):
        """read_holders answers in turn: (data | None, cause)."""
        return mock.patch.object(sweep, "read_holders", side_effect=list(answers))

    def classify(self):
        sweep.classify(self.wt, self.model)
        return self.wt.verdict, self.wt.reason

    def assert_refused(self, verdict, reason):
        ok, why = sweep.remove(self.wt)
        self.assertFalse(ok)
        self.assertIn(reason, why)
        self.assertEqual(self.wt.verdict, verdict)
        self.assertTrue(self.path.exists())

    def test_a_held_ticket_is_kept_by_classify_and_remove(self):
        with self.holders(answer(hold()), answer(hold())):
            self.assertEqual(self.classify(), (sweep.HOLD, HELD))
            self.assert_refused(sweep.HOLD, HELD)

    def test_no_holders_sweeps_and_removes(self):
        with self.holders(answer(), answer()):
            self.assertEqual(self.classify()[0], sweep.SWEEP, self.wt.reason)
            ok, why = sweep.remove(self.wt)
        self.assertTrue(ok, why)
        self.assertFalse(self.path.exists())

    def test_a_hold_appearing_only_at_remove_is_refused(self):
        with self.holders(answer(), answer(hold())):
            self.assertEqual(self.classify()[0], sweep.SWEEP, self.wt.reason)
            self.assert_refused(sweep.HOLD, HELD)

    def test_holders_unavailable_at_remove_is_refused(self):
        with self.holders(answer(), (None, "boom")):
            self.assertEqual(self.classify()[0], sweep.SWEEP, self.wt.reason)
            self.assert_refused(sweep.UNKNOWN, "claim check unavailable: relais holders: boom")

    def test_a_changed_branch_at_remove_is_refused(self):
        for switch, now in ((("switch", "-qc", "other"), "other"), (("switch", "-q", "--detach"), "None")):
            with self.subTest(now=now):
                with self.holders(answer()):
                    sweep._holders_cache.clear()
                    self.wt = self.worktree()
                    self.assertEqual(self.classify()[0], sweep.SWEEP, self.wt.reason)
                    sh(self.path, *switch)
                    self.assert_refused(sweep.HOLD, f"prog/p/t42 -> {now}")
                sh(self.path, "switch", "-q", "prog/p/t42")
                idle_since = time.time() - (sweep.MIN_IDLE_MINUTES + 5) * 60
                os.utime(Path(sh(self.path, "rev-parse", "--absolute-git-dir")) / "logs" / "HEAD",
                         (idle_since, idle_since))

    def test_an_unreadable_branch_at_remove_is_refused(self):
        with self.holders(answer()):
            self.assertEqual(self.classify()[0], sweep.SWEEP, self.wt.reason)
        with mock.patch.object(sweep, "current_branch", return_value=(False, None)):
            self.assert_refused(sweep.UNKNOWN, "could not reread the branch")

    def test_skipped_and_partial_answers(self):
        cases = [
            (answer(skipped=["k/p/t42"]), sweep.UNKNOWN),
            (answer(skipped=["k/p (permission denied: a/b)"]), sweep.UNKNOWN),
            (answer({"kind": "ticket", "resource": {}}), sweep.UNKNOWN),
            (answer(partial={"kind": "unreachable"}), sweep.UNKNOWN),
            (answer(hold(), partial={"kind": "unreachable"}), sweep.HOLD),
            (answer(skipped=["k/p/t43", "k/q (denied)"]), sweep.SWEEP),
            (answer(partial={"kind": "not_supported"}), sweep.SWEEP),
            (answer(partial=None), sweep.SWEEP),
            (answer(hold(ticket="t43"), hold(slug="q")), sweep.SWEEP),
        ]
        for given, verdict in cases:
            with self.subTest(given=given):
                sweep._holders_cache.clear()
                with self.holders(given):
                    self.assertEqual(self.classify()[0], verdict, (given, self.wt.reason))

    def test_one_failed_call_and_one_log_line_for_two_worktrees(self):
        second = self.path.parent / "r-wt-y"
        sh(self.repo, "worktree", "add", "-q", "-b", "prog/p/t43", str(second))
        other = self.worktree(second, "prog/p/t43")
        with self.holders((None, "boom")) as read:
            self.classify()
            sweep.classify(other, self.model)
        self.assertEqual((self.wt.verdict, other.verdict), (sweep.UNKNOWN, sweep.UNKNOWN))
        self.assertEqual(read.call_count, 1)
        self.assertEqual(sweep.LOG_FILE.read_text().count("claim check unavailable"), 1)

    def test_a_branch_that_is_not_a_tickets_makes_no_call(self):
        for branch in (None, "feat/x", "prog/p", "prog/p/t42/more"):
            with self.subTest(branch=branch):
                self.wt.branch = branch
                with self.holders() as read:
                    self.assertIsNone(sweep.ticket_claim_gate(self.wt))
                read.assert_not_called()

    def test_a_failed_call_logs_its_stderr_on_one_line(self):
        def failing(args, stderr_sink=None, **_kwargs):
            stderr_sink.append("relais: boom\nnext: try again")
            return False, ""
        with mock.patch.object(sweep.shutil, "which", return_value="/bin/relais"), \
                mock.patch.object(sweep, "run", failing):
            _, reason = sweep.ticket_claim_gate(self.wt)
        self.assertEqual(reason, "claim check unavailable: relais holders: relais: boom next: try again")
        self.assertEqual(len(sweep.LOG_FILE.read_text().splitlines()), 1)

    def test_every_unreadable_answer_is_unknown(self):
        cases = [
            ((False, ""), "holders failed or timed out"),
            ((True, "not json"), "unreadable holders output"),
            ((True, "{}"), "no holds list"),
            ((True, "[]"), "no holds list"),
        ]
        with mock.patch.object(sweep.shutil, "which", return_value="/bin/relais"):
            for outcome, cause in cases:
                with self.subTest(outcome=outcome):
                    sweep._holders_cache.clear()
                    with mock.patch.object(sweep, "run", return_value=outcome):
                        verdict, reason = sweep.ticket_claim_gate(self.wt)
                    self.assertEqual(verdict, sweep.UNKNOWN)
                    self.assertIn(cause, reason)
        sweep._holders_cache.clear()
        self.assertEqual(sweep.ticket_claim_gate(self.wt),
                         (sweep.UNKNOWN, "claim check unavailable: relais holders: relais not on PATH"))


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

    def test_answers_with_no_claim_are_not_failures(self):
        for rows in ([], [{"branch": "remote", "owner": None}], [{"path": None, "owner": None}]):
            out = json.dumps([{"repo": "r", "path": str(self.primary), "worktrees": rows}])
            self.assertEqual(self.read(out), ({}, ""), rows)
        owners, cause = self.read(self.board(self.primary, None))
        self.assertEqual((owners, cause), ({self.wt: None}, ""))

    def test_push_snapshots_of_amont_and_greengate_are_recognised(self):
        for name in ("amont-push-62685-5e8e0026e30ef6e7", "greengate-push-62685-5e8e0026e30ef6e7"):
            m = sweep.AMONT_PUSH_RE.match(name)
            self.assertIsNotNone(m, name)
            self.assertEqual(m.group(1), "62685")
        self.assertIsNone(sweep.AMONT_PUSH_RE.match("other-push-62685-5e8e0026e30ef6e7"))

    def test_another_repo_path_is_not_an_answer(self):
        answer = self.read(self.board(self.primary.parent / "other", owner("live")))
        self.assertEqual(answer, (None, "no row for this repository"))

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
            expected = (sweep.UNKNOWN, "claim check unavailable: r: boom")
            self.assertEqual(sweep.live_claim(wt), expected)
            self.assertEqual(sweep.live_claim(wt), expected)
        self.assertEqual(rb.call_count, 1)
        self.assertEqual(err.getvalue().count("claim check unavailable: r: boom"), 1)

    def assert_read_and_reported_twice(self, gate, reader, reason):
        sweep._board_cache.clear()
        sweep._holders_cache.clear()
        wt = sweep.Worktree(path=self.wt, primary=self.primary, branch="prog/p/t42", head="h")
        with mock.patch.object(sweep, reader, return_value=(None, "boom")) as read, \
                mock.patch.object(sweep, "log") as log, \
                mock.patch.object(sys, "stderr", new_callable=io.StringIO) as err:
            self.assertEqual(gate(wt), (sweep.UNKNOWN, reason))
            self.assertEqual(gate(wt), (sweep.UNKNOWN, reason))
        self.assertEqual(read.call_count, 2)
        self.assertEqual(log.call_args_list, [mock.call(reason)] * 2)
        self.assertEqual(err.getvalue(), f"{reason}\n" * 2)
        self.assertEqual((sweep._board_cache, sweep._holders_cache), ({}, []))

    def test_live_claim_now_rereads_and_caches_nothing(self):
        self.assert_read_and_reported_twice(
            sweep.live_claim_now, "read_board", "claim check unavailable: r: boom")

    def test_ticket_claim_gate_now_rereads_and_caches_nothing(self):
        self.assert_read_and_reported_twice(
            sweep.ticket_claim_gate_now, "read_holders", "claim check unavailable: relais holders: boom")


if __name__ == "__main__":
    unittest.main()
