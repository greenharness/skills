"""merge_turn.py keeps green PRs in line, on a real bare repository."""
import contextlib
import importlib.util
import io
import json
import os
import shlex
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "parts/gate/skills/merge-when-green/merge_turn.py"
spec = importlib.util.spec_from_file_location("merge_turn", SCRIPT)
merge_turn = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = merge_turn  # dataclasses looks its module up
with mock.patch.object(sys, "dont_write_bytecode", True):
    spec.loader.exec_module(merge_turn)

REF = "refs/merge-turn/main"
MINUTE = 60


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True,
                          text=True, timeout=30).stdout.strip()


class Clock:
    """Time that moves only when the test or a sleep moves it."""

    def __init__(self):
        self.now = 1_000_000.0
        self.on_sleep = None

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds
        if self.on_sleep:
            self.on_sleep()


class Remote(unittest.TestCase):
    def setUp(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
                   # No background maintenance after each fetch and push: it
                   # is most of the processes a loaded gate would pay for.
                   GIT_CONFIG_COUNT="3", GIT_CONFIG_KEY_0="maintenance.auto", GIT_CONFIG_VALUE_0="false",
                   GIT_CONFIG_KEY_1="gc.auto", GIT_CONFIG_VALUE_1="0",
                   GIT_CONFIG_KEY_2="receive.autogc", GIT_CONFIG_VALUE_2="false")
        patch = mock.patch.dict(os.environ, env, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)
        self.bare = self.dir / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.bare)], check=True, timeout=30)
        self.seed = self.clone("seed")
        git(self.seed, "commit", "-q", "--allow-empty", "-m", "start")
        git(self.seed, "push", "-q", "origin", "HEAD:main")
        self.clock = Clock()

    def clone(self, name):
        path = self.dir / name
        subprocess.run(["git", "clone", "-q", str(self.bare), str(path)], check=True, capture_output=True, timeout=30)
        return path

    def run_turn(self, command, worktree, pr=None, *extra):
        argv = [command, "--repo", str(worktree), "--base", "main", *extra]
        if pr is not None:
            argv += ["--pr", str(pr)]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = merge_turn.main(argv, clock=self.clock, sleep=self.clock.sleep, monotonic=self.clock)
        return rc, out.getvalue(), err.getvalue()

    def take(self, worktree, pr, *extra):
        return self.run_turn("take", worktree, pr, *extra)

    def leave(self, worktree, pr):
        return self.run_turn("leave", worktree, pr)

    def ref_sha(self):
        return git(self.bare, "for-each-ref", "--format=%(objectname)", REF)

    def line(self):
        return json.loads(git(self.bare, "log", "-1", "--format=%B", REF))

    def write_line(self, message):
        """Put `message` in the ref, as another writer would."""
        commit = git(self.seed, "commit-tree", git(self.seed, "rev-parse", "HEAD^{tree}"), "-m", message)
        git(self.seed, "push", "-q", "-f", "origin", f"{commit}:{REF}")

    def prs(self):
        return [entry["pr"] for entry in self.line()]


class Line(Remote):
    def test_two_processes_at_once(self):
        trees = [self.clone("a"), self.clone("b")]
        running = [subprocess.Popen(
            [sys.executable, "-B", str(SCRIPT), "take", "--repo", str(tree), "--base", "main", "--pr", str(pr)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for pr, tree in enumerate(trees, 1)]
        outputs = [process.communicate(timeout=60) for process in running]
        self.assertEqual(sorted(process.returncode for process in running), [0, 75], outputs)
        self.assertEqual(sorted(self.prs()), [1, 2])

    def test_first_come_first_served_and_leave_passes_the_turn(self):
        first_tree, second_tree, third_tree = self.clone("a"), self.clone("b"), self.clone("c")
        self.assertEqual(self.take(first_tree, 1)[0], 0)
        rc, out, _ = self.take(second_tree, 2)
        self.assertEqual((rc, out), (75, "waiting: #1 holds the turn on main, 1 ahead of #2\n"))
        self.assertIn("2 ahead of #3", self.take(third_tree, 3)[1])
        self.assertEqual(self.take(first_tree, 1)[0], 0)
        self.assertEqual(self.prs(), [1, 2, 3])
        self.assertEqual(self.leave(first_tree, 1)[0], 0)
        self.assertEqual(self.leave(first_tree, 1)[0], 0)  # absent is success
        self.assertEqual(self.take(third_tree, 3)[0], 75)
        self.assertEqual(self.take(second_tree, 2)[0], 0)
        self.assertEqual(self.leave(second_tree, 2)[0], 0)
        self.assertEqual(self.take(third_tree, 3)[0], 0)

    def test_an_entry_without_a_beat_for_30_minutes_is_dropped(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.take(first_tree, 1)
        self.clock.now += 10 * MINUTE
        self.take(second_tree, 2)
        self.clock.now += 20 * MINUTE  # exactly 30 minutes: still live
        self.assertEqual(self.take(second_tree, 2)[0], 75)
        self.clock.now += 1
        self.assertEqual(self.take(second_tree, 2)[0], 0)
        self.assertEqual(self.prs(), [2])
        rc, out, _ = self.take(first_tree, 1)
        self.assertEqual(rc, 75)
        self.assertTrue(out.startswith("waiting:"), out)

    def test_an_entry_held_for_2_hours_is_dropped_and_told_so(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.take(first_tree, 1)
        self.take(second_tree, 2)
        line = self.line()
        # Both just renewed, and #1 has held the turn for exactly 2 hours.
        self.clock.now += 2 * 60 * MINUTE
        for entry in line:
            entry["beat"] = int(self.clock.now)
        self.write_line(json.dumps(line))
        self.assertEqual(self.take(second_tree, 2)[0], 75)
        self.clock.now += 1
        rc, out, _ = self.take(first_tree, 1)
        self.assertEqual(rc, 75)
        self.assertTrue(out.startswith("place expired; rejoined at position 2; "), out)
        self.assertEqual(self.prs(), [2, 1])

    def test_a_long_land_keeps_the_turn_through_renewals(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.take(first_tree, 1)
        self.take(second_tree, 2)
        held = self.line()[0]["held"]
        start = self.clock.now
        while self.clock.now < start + 45 * MINUTE:
            self.clock.now += 9 * MINUTE  # one bounded receipt wait
            self.assertEqual(self.take(first_tree, 1)[0], 0)
            self.assertEqual(self.take(second_tree, 2)[0], 75)
        self.assertEqual(self.prs(), [1, 2])
        self.assertEqual(self.line()[0]["held"], held)

    def test_a_lost_lease_retries_and_keeps_both_entries(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        hook = first_tree / ".git/hooks/pre-push"
        other = [sys.executable, "-B", str(SCRIPT), "take", "--repo", str(second_tree), "--base", "main", "--pr", "2"]
        marker = self.dir / "raced"
        hook.write_text("#!/bin/sh\n"
                        f"[ -e '{marker}' ] && exit 0\n"
                        f": > '{marker}'\n"
                        + shlex.join(other) + "\nexit 0\n")
        hook.chmod(0o755)
        # The hook's take uses the real clock, so this one must agree with it.
        self.clock.now = time.time()
        rc, out, err = self.take(first_tree, 1)
        self.assertTrue(marker.exists())
        self.assertEqual(rc, 75, out + err)
        self.assertEqual(self.prs(), [2, 1])

    def test_the_pushed_commit_has_no_parent_and_no_file(self):
        # greengate lets the ref through its push gates only in this shape.
        first_tree = self.clone("a")
        for _ in range(2):  # the first write, and one over an existing ref
            self.assertEqual(self.take(first_tree, 1)[0], 0)
            self.assertEqual(git(self.bare, "rev-list", "--parents", REF), self.ref_sha())
            self.assertEqual(git(self.bare, "ls-tree", REF), "")
            self.clock.now += 1

    def test_missing_remote_exits_1_and_writes_nothing(self):
        first_tree = self.clone("a")
        git(first_tree, "remote", "set-url", "origin", str(self.dir / "missing"))
        rc, out, err = self.take(first_tree, 1)
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("next: git -C", err)
        self.assertEqual(self.ref_sha(), "")

    def test_unparsable_ref_exits_1_and_writes_nothing(self):
        first_tree = self.clone("a")
        for message in ("not json", '{"pr":1}', '[{"pr":true,"owner":"0","since":1,"beat":1,"held":null}]'):
            with self.subTest(message=message):
                self.write_line(message)
                before = self.ref_sha()
                for command, pr in (("take", 1), ("leave", 1), ("status", None)):
                    rc, _, err = self.run_turn(command, first_tree, pr)
                    self.assertEqual(rc, 1)
                    self.assertIn(f"push origin --delete {REF}", err)
                self.assertEqual(self.ref_sha(), before)

    def test_another_worktree_on_the_same_pr_gets_10(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.take(first_tree, 1)
        before = self.ref_sha()
        rc, out, _ = self.take(second_tree, 1)
        self.assertEqual(rc, 10)
        self.assertRegex(out, r"owner [0-9a-f]{8}, expires \d\d:\d\d UTC")
        self.assertEqual(self.leave(second_tree, 1)[0], 10)
        self.assertEqual(self.ref_sha(), before)

    def test_status_prints_the_line_and_writes_nothing(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.assertEqual(self.run_turn("status", first_tree)[1], "no one in line\n")
        self.take(first_tree, 1)
        self.take(second_tree, 2)
        self.clock.now += 3 * MINUTE
        before = self.ref_sha()
        rc, out, _ = self.run_turn("status", first_tree)
        rows = out.splitlines()
        self.assertEqual(rc, 0)
        self.assertRegex(rows[0], r"1  #1 .* beat  3m ago  holding$")
        self.assertRegex(rows[1], r"2  #2 .* beat  3m ago  waiting$")
        self.assertTrue(all(len(row) < 80 for row in rows))
        self.assertEqual(self.ref_sha(), before)

    def test_a_pre_receive_refusal_exits_1(self):
        first_tree = self.clone("a")
        hook = self.bare / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\necho no turns here >&2\nexit 1\n")
        hook.chmod(0o755)
        rc, out, err = self.take(first_tree, 1)
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("no turns here", err)
        self.assertEqual(self.ref_sha(), "")

    def test_a_resumed_worktree_keeps_its_place_when_the_host_name_changes(self):
        tree = self.clone("a")
        self.take(tree, 1)
        owner = self.line()[0]["owner"]
        with mock.patch("socket.gethostname", return_value="elsewhere"):
            self.assertEqual(self.take(tree, 1)[0], 0)
        self.assertEqual(self.line()[0]["owner"], owner)

    def test_retries_that_all_lose_exit_75(self):
        tree = self.clone("a")
        with mock.patch.object(merge_turn.Ref, "write", return_value=False) as write:
            rc, out, _ = self.take(tree, 1)
        self.assertEqual((rc, out.startswith("ref busy")), (75, True))
        self.assertEqual(write.call_count, merge_turn.LOST_RACE_RETRIES + 1)

    def test_a_ref_that_stays_locked_exits_1(self):
        tree = self.clone("a")
        lock = self.bare / f"{REF}.lock"
        lock.parent.mkdir(parents=True)
        lock.touch()
        rc, out, err = self.take(tree, 1)
        self.assertEqual((rc, out), (1, ""), err)
        self.assertIn("stayed locked", err)

    def test_a_write_of_the_worktree_id_that_fails_leaves_nothing_behind(self):
        tree = self.clone("a")
        with mock.patch.object(merge_turn.os, "link", side_effect=OSError("disk full")):
            rc, _, err = self.take(tree, 1)
        self.assertEqual(rc, 1)
        self.assertIn("disk full", err)
        self.assertEqual(list((tree / ".git").glob("merge-turn-owner*")), [])
        self.assertEqual(self.take(tree, 1)[0], 0)

    def slow_hook(self, tree, first=""):
        """A pre-push hook that writes its pid, then sleeps."""
        pid_file = self.dir / "hook.pid"
        hook = tree / ".git/hooks/pre-push"
        hook.write_text(f"#!/bin/sh\n{first}\necho $$ > '{pid_file}.new'\nmv '{pid_file}.new' '{pid_file}'\nexec sleep 50\n")
        hook.chmod(0o755)
        return pid_file

    def assert_gone(self, pid):
        for _ in range(100):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.05)
        self.fail(f"the hook {pid} outlived the script")

    def test_a_git_call_that_hangs_is_stopped_with_its_hook(self):
        tree = self.clone("a")
        pid_file = self.slow_hook(tree)
        with mock.patch.object(merge_turn, "GIT_TIMEOUT", 3):
            rc, _, err = self.take(tree, 1)
        self.assertEqual(rc, 1)
        self.assertIn("timed out", err)
        self.assert_gone(int(pid_file.read_text()))
        self.assertEqual(self.ref_sha(), "")

    def interrupt(self, signals, first=""):
        """Send signals to a `take` whose hook runs; the script and hook both end."""
        tree = self.clone("a")
        pid_file = self.slow_hook(tree, first)
        running = subprocess.Popen(
            [sys.executable, "-B", str(SCRIPT), "take", "--repo", str(tree), "--base", "main", "--pr", "1"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(running.kill)
        for _ in range(400):
            if pid_file.exists():
                break
            time.sleep(0.05)
        for number in signals:
            running.send_signal(number)
            time.sleep(0.3)  # let the handler run: equal pending signals merge
        self.assertEqual(running.wait(timeout=20), 128 + signals[0])
        self.assert_gone(int(pid_file.read_text()))
        self.assertEqual(self.ref_sha(), "")

    def test_sigterm_stops_the_hook_too(self):
        self.interrupt([signal.SIGTERM])

    def test_a_second_signal_does_not_spare_a_hook_that_ignores_the_first(self):
        self.interrupt([signal.SIGTERM, signal.SIGINT], first="trap '' TERM")

    def test_a_waiting_poll_that_finds_itself_first_stamps_held(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.take(first_tree, 1)

        def pass_the_turn():
            self.clock.on_sleep = None
            self.assertEqual(self.leave(first_tree, 1)[0], 0)

        self.clock.on_sleep = pass_the_turn
        rc, out, _ = self.take(second_tree, 2, "--wait", "540")
        self.assertEqual((rc, out.splitlines()[-1]), (0, "held: #2 has the turn on main"))
        self.assertEqual(self.line()[0]["held"], int(self.clock.now))

    def test_waiting_ends_inside_the_budget_and_only_reads(self):
        first_tree, second_tree = self.clone("a"), self.clone("b")
        self.take(first_tree, 1)
        start = self.clock.now
        shas = []
        self.clock.on_sleep = lambda: shas.append(self.ref_sha())
        self.assertEqual(self.take(second_tree, 2, "--wait", "60")[0], 75)
        self.assertEqual(self.clock.now - start, 60)
        self.assertEqual(set(shas), {self.ref_sha()})

    def test_usage_exits_2(self):
        first_tree = self.clone("a")
        self.assertEqual(self.take(first_tree, 1, "--wait", "541")[0], 2)
        self.assertEqual(self.take(first_tree, 0)[0], 2)
        self.assertEqual(self.run_turn("status", first_tree, None, "--base", "a..b")[0], 2)


class StarvedPr(Remote):
    """Five PRs green at once on one base; the small one is last to merge."""

    PRS = (1, 2, 3, 4, 5)  # 5 is the small PR

    def setUp(self):
        super().setUp()
        hub = self.clone("hub")
        self.trees = {}
        for pr in self.PRS:
            tree = self.dir / f"pr{pr}"
            git(hub, "worktree", "add", "-q", "-b", f"pr{pr}", str(tree), "origin/main")
            (tree / f"file{pr}").write_text(f"{pr}\n")
            git(tree, "add", f"file{pr}")
            git(tree, "commit", "-q", "-m", f"pr{pr}")
            self.trees[pr] = tree
        self.rebases = dict.fromkeys(self.PRS, 0)

    def has_base_tip(self, pr):
        git(self.trees[pr], "fetch", "-q", "origin", "main")
        return subprocess.run(["git", "-C", str(self.trees[pr]), "merge-base", "--is-ancestor", "origin/main",
                               "HEAD"], timeout=30).returncode == 0

    def rebase_and_run_ci(self, pr):
        git(self.trees[pr], "rebase", "-q", "origin/main")
        self.rebases[pr] += 1
        self.clock.now += 8 * MINUTE

    def merge(self, pr):
        tree = self.trees[pr]
        base = git(self.bare, "rev-parse", "main")
        self.assertEqual(git(tree, "merge-base", base, "HEAD"), base, f"#{pr} merged without the base tip")
        commit = git(tree, "commit-tree", "HEAD^{tree}", "-p", base, "-p", "HEAD", "-m", f"merge #{pr}")
        git(tree, "push", "-q", "origin", f"{commit}:main")

    def test_without_turns_the_small_pr_rebases_once_per_merge(self):
        waiting = list(self.PRS)
        while waiting:
            # One CI lap: every head was green; the first still current merges,
            # which leaves every other one behind.
            merged = next(pr for pr in waiting if self.has_base_tip(pr))
            self.merge(merged)
            waiting.remove(merged)
            for pr in waiting:
                if not self.has_base_tip(pr):
                    self.rebase_and_run_ci(pr)
        self.assertEqual(self.rebases[5], 4)

    def test_with_turns_every_pr_rebases_at_most_once(self):
        for pr in self.PRS:
            self.take(self.trees[pr], pr)
        waiting = list(self.PRS)
        while waiting:
            pr = waiting[0]
            self.assertEqual(self.take(self.trees[pr], pr)[0], 0)
            for behind in waiting[1:2]:
                self.assertEqual(self.take(self.trees[behind], behind)[0], 75)
            if not self.has_base_tip(pr):
                self.rebase_and_run_ci(pr)
                self.assertEqual(self.take(self.trees[pr], pr)[0], 0)
            self.merge(pr)
            self.assertEqual(self.leave(self.trees[pr], pr)[0], 0)
            waiting.remove(pr)
        self.assertEqual(self.rebases, {1: 0, 2: 1, 3: 1, 4: 1, 5: 1})


if __name__ == "__main__":
    unittest.main()
