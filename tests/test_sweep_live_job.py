"""A worktree a live, non-leftover job runs in is held, not swept."""
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from test_sweep_loads import load_sweep

sweep = load_sweep()


def stamp(hours_ago=0.0):
    return time.strftime(sweep.LSTART_FORMAT, time.localtime(time.time() - hours_ago * 3600))


def proc(pid, ppid, comm, args=None, cwd="/w/r-wt-x", hours_ago=1.0, start=None):
    return sweep.Proc(pid=pid, ppid=ppid, start=start or stamp(hours_ago), comm=comm,
                      args=args or comm, cwd=Path(cwd) if cwd else None)


def table(*procs):
    base = [proc(1, 0, "/sbin/launchd", cwd=None)]
    return {p.pid: p for p in base + list(procs)}


WT = Path("/w/r-wt-x")


class LiveJob(unittest.TestCase):
    def verdict(self, *procs):
        return sweep.session_verdict(table(*procs), WT)

    def test_bash_cargo_tree_is_held(self):
        t, why = self.verdict(proc(10, 1, "/bin/bash", "bash overnight.sh"),
                              proc(11, 10, "/u/cargo", "cargo build"))
        self.assertIsNone(t)
        self.assertTrue(why.startswith("a live job runs here"), why)
        self.assertIn("pid 10 bash age 1.0h", why)

    def test_orphaned_rust_analyzer_is_not_held(self):
        t, why = self.verdict(proc(20, 1, "/u/rust-analyzer", "rust-analyzer"))
        self.assertEqual(why, "")
        self.assertIsNotNone(t)

    def test_orphaned_node_language_server_is_not_held(self):
        self.assertEqual(self.verdict(proc(21, 1, "/u/node", "node /x/node_modules/typescript/lib/tsserver.js"))[1], "")

    def test_one_off_type_checker_under_node_is_not_held(self):
        # A `pyright src` run matches the language-server test, so it is stopped (SKILL.md says so).
        p = proc(22, 1, "/u/node", "node /x/node_modules/.bin/pyright src")
        self.assertTrue(sweep._is_language_server(p))
        t, why = self.verdict(p)
        self.assertEqual(why, "")
        self.assertIsNotNone(t)

    def test_interactive_shell_with_flags_is_not_held(self):
        self.assertEqual(self.verdict(proc(31, 1, "/bin/bash", "bash -i"))[1], "")

    def test_idle_shell_is_not_held(self):
        self.assertEqual(self.verdict(proc(30, 1, "/bin/zsh", "-zsh"))[1], "")

    def test_job_past_the_cap_is_not_held(self):
        past = sweep.JOB_HOLD_HOURS + 1
        self.assertEqual(self.verdict(proc(40, 1, "/bin/bash", "bash o.sh", hours_ago=past))[1], "")

    def test_job_just_under_the_cap_is_held(self):
        under = sweep.JOB_HOLD_HOURS - 0.5
        self.assertIn("a live job", self.verdict(proc(41, 1, "/bin/bash", "bash o.sh", hours_ago=under))[1])

    def test_unparsable_start_holds(self):
        why = self.verdict(proc(42, 1, "/bin/bash", "bash o.sh", start="garbage"))[1]
        self.assertIn("age unknown", why)

    def test_job_elsewhere_is_ignored(self):
        self.assertEqual(self.verdict(proc(50, 1, "/bin/bash", "bash o.sh", cwd="/w/other"))[1], "")

    def test_real_process_is_held(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            p = subprocess.Popen(["sleep", "30"], cwd=root, start_new_session=True)
            try:
                t = sweep.read_procs()
                if t is None or p.pid not in t or t[p.pid].cwd is None:
                    self.skipTest("process table unreadable")
                why = sweep.session_verdict(t, root)[1]
                self.assertTrue(why.startswith("a live job runs here"), why)
            finally:
                p.kill()
                p.wait()


if __name__ == "__main__":
    unittest.main()
