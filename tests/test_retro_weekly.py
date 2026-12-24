"""The weekly retro: its sections against each query's output, the report's
assembly, the gap lines, the transcript read and the launchd job's text.

Each tool is a stub on a PATH of its own, so a machine's real greenbelay,
relais or claude never answers. `claude -p` and launchd are stubbed, not run.
"""
import json
import os
import re
import select
import shlex
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools/retro-weekly/retro-weekly"
CORE = [
    "sh", "awk", "sed", "tr", "head", "tail", "wc", "cat", "date", "mktemp",
    "mkdir", "rm", "mv", "dirname", "basename", "id", "uname", "sort", "uniq",
    "jq", "grep", "printf", "env", "true", "false", "test", "cut", "sleep",
    "pkill", "kill",
]
GOOD_VERSION = '{"type":"attachment","version":"2.1.337","sessionId":"s1"}\n'
STATS = {
    "schema": 1,
    "plans": [{
        "repo": "r", "branch": "b", "reviewed": True, "elapsed_h": 2,
        "blocked_h": 1, "person_h": 0.5, "stops": 1,
        "words": {"round1": 100, "final": 150},
        "sessions": [{"id": "s1", "from": "2026-12-01T00:00:00Z", "to": "2026-12-02T00:00:00Z"}],
    }],
    "summary": {"finished": 1, "median_blocked_h": 1},
}
RUNS = {"schema": 1, "runs": [{"root_session": "s1", "started_at": "2026-12-01T10:00:00Z", "hours": 0.5}]}
LEARN = (
    "names.reveal-intent: violation 1, fine 9\n"
    "proposal: narrow names.reveal-intent\n"
    "retire candidate: old.rule\n"
)


def stub(path, body):
    path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    path.chmod(0o755)


def js(payload):
    return "cat <<'EOF_JSON'\n" + json.dumps(payload) + "\nEOF_JSON\n"


class Retro(unittest.TestCase):
    def setUp(self):
        self.sandbox = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.sandbox, True)
        self.home = self.sandbox / "home"
        self.claude_dir = self.home / ".claude"
        self.out = self.sandbox / "out"
        self.stubs = self.sandbox / "stubs"
        self.core = self.sandbox / "core"
        for directory in (self.home, self.claude_dir, self.stubs, self.core):
            directory.mkdir(parents=True, exist_ok=True)
        for name in CORE:
            found = shutil.which(name)
            if found:
                (self.core / name).symlink_to(found)
        skill = self.claude_dir / "skills/retro"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: retro\n---\nRETRO BODY\n")
        self.claude_calls = self.sandbox / "claude-calls"

    def transcript(self, name="aaaa1111", first=GOOD_VERSION):
        proj = self.claude_dir / "projects/proj"
        proj.mkdir(parents=True, exist_ok=True)
        session_file = proj / f"{name}.jsonl"
        session_file.write_text(first + '{"type":"user"}\n')
        return session_file

    def tools(self, flagged=None, harness_check=1, reviewed=None, stats=STATS,
              runs=RUNS, learn=LEARN, claude=True, ruling=True):
        """Install the stubs a test asks for; an absent one is simply missing."""
        if flagged is not None:
            body = flagged if isinstance(flagged, str) else js(flagged)
            stub(self.stubs / "greenbelay", self.greenbelay(body, harness_check, reviewed, stats))
        if runs is not None:
            stub(self.stubs / "relais", "case \"$1\" in report) " + js(runs) + ";; esac\n")
        if learn is not None:
            stub(self.stubs / "greenspotter", f"printf '%s' '{learn}'\n")
        if ruling:
            (self.claude_dir / "greenbelay/rulings").mkdir(parents=True, exist_ok=True)
            (self.claude_dir / "greenbelay/rulings/a.jsonl").write_text("{}\n")
        if claude:
            stub(self.stubs / "claude", (
                f"echo called >> '{self.claude_calls}'\n"
                + js({"is_error": False, "result": "candidates: 2\nfindings", "total_cost_usd": 0.5})
            ))

    @staticmethod
    def greenbelay(flagged, harness_check, reviewed, stats):
        rev = js(reviewed) if reviewed is not None else "exit 2\n"
        return (
            'case "$1" in\n'
            f"flagged-sessions) {flagged};;\n"
            f"harness-review) case \"$2\" in --check) echo 'newest model unreviewed'; exit {harness_check};; --reviewed) {rev};; esac;;\n"
            f"plan-review) {js(stats)};;\n"
            "esac\n"
        )

    def env(self, **extra):
        env = {
            "HOME": str(self.home),
            "PATH": f"{self.stubs}:{self.core}",
            "RETRO_DIR": str(self.out),
            "RETRO_AGENT_DIR": str(self.sandbox / "agents"),
            "RETRO_NO_LAUNCHCTL": "1",
            # A test is about macOS unless it says otherwise: the host OS decides nothing.
            "RETRO_OS": "Darwin",
        }
        env.update(extra)
        return env

    def run_script(self, *args, **extra):
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), *args], env=self.env(**extra),
            capture_output=True, text=True, encoding="utf-8", timeout=60,
        )

    def report(self, **extra):
        done = self.run_script(**extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        files = list(self.out.glob("*.md"))
        self.assertEqual(len(files), 1)
        return files[0].read_text()

    def flagged_doc(self, session_file, **over):
        doc = {
            "schema": 1, "days": 7, "covered_since": "2026-12-01", "complete": True,
            "sessions": [{"session": "aaaa1111", "deny": 2, "advise": 1, "total": 3,
                          "transcript": str(session_file) if session_file else None}],
        }
        doc.update(over)
        return doc

    def kill_group(self, proc):
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()

    def wait_fifo(self, fifo, timeout=10):
        # Opened non-blocking and polled: a stub that never starts fails the test, it does not hang it.
        fd = None
        end = time.monotonic() + timeout
        while fd is None:
            try:
                fd = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
            except OSError:
                fd = None
            if fd is None:
                time.sleep(0.05)
        try:
            while time.monotonic() < end:
                ready, _, _ = select.select([fd], [], [], 0.2)
                if ready and os.read(fd, 64):
                    return
        finally:
            os.close(fd)
        self.fail("the claude stub never started")

    def kill_pidfile(self, pidfile):
        def kill():
            try:
                os.kill(int(pidfile.read_text().strip()), signal.SIGKILL)
            except (OSError, ValueError):
                pass
        self.addCleanup(kill)

    def assert_gone(self, pid, tries=30):
        for _ in range(tries):
            try:
                os.kill(int(pid), 0)
            except ProcessLookupError:
                return
            except PermissionError:
                return  # the pid was reused by another user's process: ours is gone
            time.sleep(0.1)
        self.fail(f"process {pid} outlived the run")


class Sections(Retro):
    def test_every_section_in_order_with_content(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file), reviewed={"schema": 1, "models": ["a", "b"]})
        text = self.report()
        self.assertTrue(text.startswith("candidates: 2\n"))
        heads = re.findall(r"^## .*$", text, re.M)
        self.assertEqual(heads, ["## Time to done", "## Candidate rulings", "## Session aaaa1111"])
        self.assertIn("Harness: newest model unreviewed", text)
        self.assertIn("Harness reviewed on 2 models", text)
        self.assertIn("| r/b | 2 | 1 | 0.5 | 0.5 | 1 | 1.5 |", text)
        self.assertIn("- `names.reveal-intent: violation 1, fine 9`: narrow", text)
        self.assertIn("- retire candidate: old.rule", text)
        self.assertIn("total_cost_usd: 0.5", text)

    def test_a_session_has_the_flagged_query_not_the_journal(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        (self.claude_dir / "greenbelay").mkdir(exist_ok=True)
        (self.claude_dir / "greenbelay/journal.log").write_text("F 1 x deny y bbbb2222\n")
        self.assertNotIn("bbbb2222", self.report())

    def test_partial_counts_are_printed_not_hidden(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file, complete=False, covered_since="2026-12-11"))
        self.assertIn("Session counts are partial: they start 2026-12-11.", self.report())

    def test_no_tool_gives_each_section_its_gap_line(self):
        self.tools(flagged=None, runs=None, learn=None, claude=False, ruling=False)
        text = self.report()
        self.assertTrue(text.startswith("candidates: 0\n"))
        self.assertIn("## Time to done", text)
        self.assertIn("greenbelay is not installed: no time-to-done measure.", text)
        self.assertIn("## Candidate rulings", text)
        self.assertIn("greenspotter is not installed: no ruling counts.", text)
        self.assertIn("greenbelay is not installed: no flagged sessions.", text)

    def test_a_query_with_an_unknown_schema_is_a_gap(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file, schema=2), stats={"schema": 7, "plans": []})
        text = self.report()
        self.assertIn("greenbelay flagged-sessions gave no schema 1", text)
        self.assertIn("greenbelay gave no plan-review stats --time schema 1", text)
        self.assertFalse(self.claude_calls.exists())

    def test_an_older_greenbelay_exit_2_is_a_gap(self):
        self.tools(flagged="exit 2")
        self.assertIn("greenbelay has no flagged-sessions query", self.report())

    def test_a_failing_query_names_its_last_stderr_line(self):
        self.tools(flagged="echo 'journal unreadable' >&2; exit 1")
        text = self.report()
        self.assertIn("greenbelay flagged-sessions failed (exit 1): `journal unreadable`", text)

    def test_relais_absent_or_older_blanks_only_its_column(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file), runs=None)
        self.assertIn("relais is not installed: relais h is blank.", self.report())

    def test_greenlift_is_read_when_relais_is_absent(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file), runs=None)
        stub(self.stubs / "greenlift", "case \"$1\" in report) " + js(RUNS) + ";; esac\n")
        text = self.report()
        self.assertNotIn("relais is not installed", text)
        self.assertNotIn("relais report runs failed", text)

    def test_greenspotter_failure_names_exit_and_stderr(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file), learn="")
        stub(self.stubs / "greenspotter", "echo boom >&2; exit 3\n")
        self.assertIn("greenspotter learn failed (exit 3): `boom`", self.report())

    def test_no_ruling_file(self):
        self.tools(flagged=self.flagged_doc(None), ruling=False)
        self.assertIn("No ruling file under greenbelay/rulings: no ruling counts.", self.report())

    def test_no_flagged_session_says_so(self):
        self.tools(flagged=self.flagged_doc(None) | {"sessions": []})
        self.assertIn("No session flagged by greenbelay in the last 7 days.", self.report())


class Transcript(Retro):
    def test_no_version_field_yields_no_fact(self):
        session_file = self.transcript(first='{"type":"user","sessionId":"s1"}\n')
        self.tools(flagged=self.flagged_doc(session_file))
        text = self.report()
        self.assertIn("carries no `version` field this reads, so it yields no fact", text)
        self.assertFalse(self.claude_calls.exists())

    def test_an_unreadable_transcript_yields_no_fact(self):
        session_file = self.transcript(first="not json at all\n")
        self.tools(flagged=self.flagged_doc(session_file))
        self.assertIn("yields no fact", self.report())
        self.assertFalse(self.claude_calls.exists())

    def test_a_version_that_is_not_a_release_number_is_unknown(self):
        session_file = self.transcript(first='{"version":"next"}\n')
        self.tools(flagged=self.flagged_doc(session_file))
        self.assertIn("yields no fact", self.report())

    def test_a_readable_transcript_is_reviewed(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        self.report()
        self.assertTrue(self.claude_calls.exists())

    def test_a_missing_transcript_path_is_skipped(self):
        self.tools(flagged=self.flagged_doc(self.claude_dir / "projects/none.jsonl"))
        self.assertIn("No session flagged", self.report())

    def test_a_failed_claude_run_is_a_failed_line_not_a_dropped_section(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        stub(self.stubs / "claude", "echo oops >&2; exit 4\n")
        text = self.report()
        self.assertIn("## Session aaaa1111", text)
        self.assertIn("Failed: exit 4", text)


class Edges(Retro):
    def test_claude_exit_0_with_is_error_is_a_failed_line(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        stub(self.stubs / "claude", js({"is_error": True, "subtype": "error_max_budget_usd", "result": "spent"}))
        text = self.report()
        self.assertIn("Failed: exit 0", text)
        self.assertIn("error_max_budget_usd", text)

    def test_one_reviewed_model_adds_no_revisit_line(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file), reviewed={"schema": 1, "models": ["a"]})
        self.assertNotIn("Harness reviewed on", self.report())

    def test_an_older_greenbelay_has_no_reviewed_query(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file), reviewed=None)
        text = self.report()
        self.assertNotIn("Harness reviewed on", text)
        self.assertIn("## Time to done", text)

    def test_relais_exit_2_blanks_its_column_only(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        stub(self.stubs / "relais", "exit 2\n")
        self.assertIn("relais is older than 0.62.0", self.report())

    def test_a_missing_skill_is_a_skipped_line(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        (self.claude_dir / "skills/retro/SKILL.md").unlink()
        text = self.report()
        self.assertIn("Skipped: the retro skill is not installed", text)
        self.assertFalse(self.claude_calls.exists())

    def test_run_prints_the_report_path(self):
        self.tools(flagged=self.flagged_doc(None))
        done = self.run_script()
        self.assertEqual(done.stdout.strip(), str(next(self.out.glob("*.md"))))

    def test_an_unwritable_report_dir_exits_1(self):
        self.tools(flagged=self.flagged_doc(None))
        self.out.mkdir()
        self.out.chmod(0o500)
        self.addCleanup(self.out.chmod, 0o700)
        if os.access(self.out, os.W_OK):
            self.skipTest("running as a user who can write anywhere")
        self.assertEqual(self.run_script().returncode, 1)


class Limits(Retro):
    def many(self, count):
        rows = []
        for n in range(count):
            session_file = self.transcript(name=f"sess{n}000")
            rows.append({"session": f"sess{n}000", "deny": 1, "advise": 0, "total": 1, "transcript": str(session_file)})
        return rows

    def test_at_most_three_sessions_are_reviewed(self):
        self.tools(flagged=self.flagged_doc(None) | {"sessions": self.many(4)})
        self.report()
        self.assertEqual(self.claude_calls.read_text().count("called"), 3)

    def test_an_oversize_transcript_is_skipped_unread(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        done = self.run_script(RETRO_MAX_BYTES="10")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Skipped: over the 10-byte limit.", next(self.out.glob("*.md")).read_text())
        self.assertFalse(self.claude_calls.exists())

    def test_the_retro_dirs_own_runs_are_not_reviewed(self):
        own = self.claude_dir / "projects" / str(self.out).replace("/", "-").replace(".", "-")
        own.mkdir(parents=True)
        session_file = own / "aaaa1111.jsonl"
        session_file.write_text(GOOD_VERSION)
        self.tools(flagged=self.flagged_doc(session_file))
        self.report()
        self.assertFalse(self.claude_calls.exists())

    def test_a_huge_first_record_does_not_hide_a_later_version(self):
        session_file = self.transcript(first='{"pad":"' + "x" * 200000 + '"}\n' + GOOD_VERSION)
        self.tools(flagged=self.flagged_doc(session_file))
        self.report()
        self.assertTrue(self.claude_calls.exists())

    def test_a_failed_write_leaves_no_temp_file(self):
        self.tools(flagged=self.flagged_doc(None))
        # The temp file is written, then the rename fails.
        stub(self.stubs / "mv", "exit 1\n")
        done = self.run_script()
        self.assertEqual(done.returncode, 1)
        self.assertIn("cannot write", done.stderr)
        self.assertEqual([entry.name for entry in self.out.iterdir()], [])

    def test_term_while_claude_runs_exits_143_and_leaves_nothing(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        # The stub says it is running through a FIFO: the test blocks on it, no timed wait.
        started = self.sandbox / "started"
        os.mkfifo(started)
        stub(self.stubs / "claude", f"echo up > '{started}'\nexec sleep 30\n")
        proc = subprocess.Popen(
            ["/bin/sh", str(SCRIPT)], env=self.env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.addCleanup(self.kill_group, proc)
        self.wait_fifo(started)
        proc.send_signal(signal.SIGTERM)
        self.assertEqual(proc.wait(timeout=10), 143)
        self.assertEqual(list(self.out.iterdir()), [])



    def test_term_with_a_claude_that_ignores_term_still_exits(self):
        session_file = self.transcript()
        self.tools(flagged=self.flagged_doc(session_file))
        started = self.sandbox / "started"
        os.mkfifo(started)
        pidfile = self.sandbox / "claude-pid"
        self.kill_pidfile(pidfile)
        real = shutil.which("sleep")
        self.assertIsNotNone(real)
        stub(self.stubs / "claude", (f"echo $$ > {shlex.quote(str(pidfile))}\ntrap '' TERM\n"
                                     f"echo up > '{started}'\nwhile :; do {shlex.quote(real)} 1; done\n"))
        proc = subprocess.Popen(
            ["/bin/sh", str(SCRIPT)], env=self.env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.addCleanup(self.kill_group, proc)
        self.wait_fifo(started)
        proc.send_signal(signal.SIGTERM)
        self.assertEqual(proc.wait(timeout=20), 143)
        self.assertEqual(list(self.out.iterdir()), [])
        self.assert_gone(pidfile.read_text().strip())


class Arguments(Retro):
    def test_a_stray_argument_is_a_usage_error(self):
        for args in (["run", "--bogus"], ["install", "extra"]):
            done = self.run_script(*args, RETRO_OS="Darwin")
            self.assertEqual(done.returncode, 2, args)
        self.assertFalse((self.sandbox / "agents").exists())

    def test_help_after_a_subcommand_runs_nothing(self):
        done = self.run_script("install", "--help", RETRO_OS="Darwin")
        self.assertEqual(done.returncode, 0)
        self.assertIn("usage: retro-weekly", done.stdout)
        self.assertFalse((self.sandbox / "agents").exists())


class Launchctl(Retro):
    def launchctl(self, code):
        stub(self.stubs / "launchctl", f"exit {code}\n")

    def test_status_is_partial_when_the_job_is_not_loaded(self):
        self.run_script("install", RETRO_OS="Darwin")
        self.launchctl(1)
        done = self.run_script("status", RETRO_NO_LAUNCHCTL="")
        self.assertEqual(json.loads(done.stdout), {"state": "partial"})

    def test_status_is_present_when_loaded(self):
        self.run_script("install", RETRO_OS="Darwin")
        self.launchctl(0)
        done = self.run_script("status", RETRO_NO_LAUNCHCTL="")
        self.assertEqual(json.loads(done.stdout), {"state": "present"})

    def test_a_failed_bootstrap_exits_1(self):
        self.launchctl(1)
        done = self.run_script("install", RETRO_OS="Darwin", RETRO_NO_LAUNCHCTL="")
        self.assertEqual(done.returncode, 1)
        self.assertIn("launchctl could not load it", done.stderr)

    def test_status_is_partial_when_the_program_is_gone(self):
        self.run_script("install", RETRO_OS="Darwin")
        plist = self.sandbox / "agents/com.greenharness.retro-weekly.plist"
        plist.write_text(plist.read_text().replace(str(SCRIPT), "/nonexistent/retro-weekly"))
        self.assertEqual(json.loads(self.run_script("status").stdout), {"state": "partial"})


class Job(Retro):
    def test_the_plist_text(self):
        done = self.run_script("install", RETRO_OS="Darwin")
        self.assertEqual(done.returncode, 0, done.stderr)
        plist = (self.sandbox / "agents/com.greenharness.retro-weekly.plist").read_text()
        self.assertIn("<string>com.greenharness.retro-weekly</string>", plist)
        self.assertIn(f"<string>{SCRIPT}</string>", plist)
        self.assertIn("<string>run</string>", plist)
        self.assertRegex(plist, r"<key>Weekday</key>\s*<integer>1</integer>")
        self.assertRegex(plist, r"<key>Hour</key>\s*<integer>8</integer>")
        self.assertRegex(plist, r"<key>Minute</key>\s*<integer>57</integer>")
        self.assertNotIn("/Users/", plist.replace(str(ROOT), ""))

    def test_status_follows_install_and_uninstall(self):
        self.assertEqual(json.loads(self.run_script("status").stdout), {"state": "absent"})
        self.run_script("install", RETRO_OS="Darwin")
        self.assertEqual(json.loads(self.run_script("status").stdout), {"state": "present"})
        self.run_script("uninstall", RETRO_OS="Darwin")
        self.assertEqual(json.loads(self.run_script("status").stdout), {"state": "absent"})

    def test_install_on_linux_exits_0_and_writes_nothing(self):
        done = self.run_script("install", RETRO_OS="Linux")
        self.assertEqual(done.returncode, 0)
        self.assertIn("no scheduler on this OS", done.stderr)
        self.assertFalse((self.sandbox / "agents").exists())

    def test_the_real_uname_decides_when_no_override_is_set(self):
        stub(self.stubs / "uname", "echo Linux\n")
        # An empty RETRO_OS counts as unset: the stubbed uname is what the script asks.
        done = self.run_script("install", RETRO_OS="")
        self.assertEqual(done.returncode, 0)
        self.assertIn("no scheduler on this OS", done.stderr)
        self.assertFalse((self.sandbox / "agents").exists())

    def test_uninstall_on_linux_is_a_no_op(self):
        agents = self.sandbox / "agents"
        agents.mkdir()
        kept = agents / "com.greenharness.retro-weekly.plist"
        kept.write_text("<plist/>", encoding="utf-8")
        self.assertEqual(self.run_script("uninstall", RETRO_OS="Linux").returncode, 0)
        self.assertTrue(kept.exists())

    def test_status_on_linux_is_present_and_unscheduled(self):
        done = self.run_script("status", RETRO_OS="Linux")
        self.assertEqual(json.loads(done.stdout), {"state": "present", "scheduled": False})

    def test_an_unknown_subcommand_is_usage(self):
        done = self.run_script("nope")
        self.assertEqual(done.returncode, 2)
        self.assertIn("unknown command 'nope'", done.stderr)


class Leftovers(Retro):
    def osascript(self):
        log = self.sandbox / "osascript-calls"
        stub(self.stubs / "osascript", f'echo "$@" >> \'{log}\'\n')
        return log

    def setup_one(self, claude_body):
        self.tools(flagged=self.flagged_doc(self.transcript()))
        stub(self.stubs / "claude", claude_body)

    def test_the_allowlist_names_neither_sort_nor_uniq(self):
        args = self.sandbox / "claude-args"
        self.setup_one(f'for a in "$@"; do echo "$a"; done > \'{args}\'\n'
                       + js({"is_error": False, "result": "candidates: 0"}))
        self.report()
        lines = args.read_text().splitlines()
        allowed = lines[lines.index("--allowedTools") + 1]
        self.assertIn("Bash(jq:*)", allowed)
        self.assertNotRegex(allowed, r"\b(sort|uniq)\b")

    def record_sleeps(self):
        # A `sleep` stub on PATH that records its pid, and a cleanup that kills
        # whatever it recorded, so a failing test leaves no process behind.
        pids = self.sandbox / "sleep-pids"
        real = shutil.which("sleep")
        self.assertIsNotNone(real)
        stub(self.stubs / "sleep", f'echo $$ >> {shlex.quote(str(pids))}\nexec {shlex.quote(real)} "$@"\n')

        def kill_recorded():
            for pid in (pids.read_text().split() if pids.exists() else []):
                try:
                    os.kill(int(pid), 0)
                    os.kill(int(pid), signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
        self.addCleanup(kill_recorded)
        return pids, real


    def test_a_hung_session_is_killed(self):
        # Its sleep ends by itself after 1 s, so the check that it is gone proves
        # little; the fast-exit test below is the one that proves the reaping.
        pids, real = self.record_sleeps()
        # The real sleep, so claude's own pid is not recorded as the watchdog's.
        self.setup_one(f"exec {shlex.quote(real)} 31\n")
        started = time.monotonic()
        text = self.report(RETRO_SESSION_TIMEOUT="1")
        self.assertLess(time.monotonic() - started, 15)
        self.assertIn("Failed: timed out after 1 s", text)
        found = pids.read_text().split() if pids.exists() else []
        self.assertTrue(found, "the watchdog's sleep was never recorded")
        for pid in found:
            self.assert_gone(pid)

    def test_a_fast_claude_exit_reaps_the_watchdogs_long_sleep(self):
        pids, real = self.record_sleeps()
        # claude exits only once the watchdog's sleep has recorded its pid, so a
        # missing pid file means a missing watchdog, not a race with the stub.
        # It waits with the real sleep: the stubbed one would record claude's pid.
        q = shlex.quote(str(pids))
        self.setup_one(f'i=0\nwhile [ ! -s {q} ] && [ "$i" -lt 50 ]; do {shlex.quote(real)} 0.1; i=$((i+1)); done\n'
                       + js({"is_error": False, "result": "candidates: 0"}))
        started = time.monotonic()
        self.report(RETRO_SESSION_TIMEOUT="60")
        self.assertLess(time.monotonic() - started, 10)
        found = pids.read_text().split() if pids.exists() else []
        self.assertTrue(found, "the watchdog's sleep was never recorded")
        for pid in found:
            self.assert_gone(pid)

    def test_a_claude_that_ignores_term_is_killed(self):
        real = shutil.which("sleep")
        self.assertIsNotNone(real)
        pidfile = self.sandbox / "claude-pid"
        self.kill_pidfile(pidfile)
        self.setup_one(f"echo $$ > {shlex.quote(str(pidfile))}\ntrap '' TERM\nwhile :; do {shlex.quote(real)} 1; done\n")
        started = time.monotonic()
        text = self.report(RETRO_SESSION_TIMEOUT="1")
        self.assertLess(time.monotonic() - started, 20)
        self.assertIn("Failed: timed out after 1 s", text)
        self.assert_gone(pidfile.read_text().strip())


    def hung_run_alive_after(self, timeout_setting, seconds=2):
        # A hung claude would be killed at 1200 s if the value were taken as is:
        # still running after `seconds` shows the fallback, not the bad value.
        self.setup_one("exec sleep 31\n")
        proc = subprocess.Popen(["/bin/sh", str(SCRIPT)], env=self.env(RETRO_SESSION_TIMEOUT=timeout_setting),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
        try:
            time.sleep(seconds)
            return proc.poll() is None
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass  # the script already exited: the failure the caller reports
            proc.wait()

    def test_the_timeout_defaults_when_invalid(self):
        for invalid_timeout in ("abc", "0", "-3", ""):
            with self.subTest(timeout=invalid_timeout):
                self.assertTrue(self.hung_run_alive_after(invalid_timeout))

    def test_the_timeout_fallback_is_not_1_5_seconds(self):
        self.assertTrue(self.hung_run_alive_after("1.5"))

    def test_a_forked_child_of_a_hung_session_is_reaped(self):
        child = self.sandbox / "child-pid"
        self.setup_one(f"sleep 33 &\necho $! > '{child}'\nwait\n")
        self.kill_pidfile(child)
        started = time.monotonic()
        done = self.run_script(RETRO_SESSION_TIMEOUT="1")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertLess(time.monotonic() - started, 15)
        self.assertTrue(child.exists())
        self.assert_gone(child.read_text().strip())

    def test_the_notification_counts_failed_sessions(self):
        log = self.osascript()
        self.setup_one("exit 4\n")
        self.report()
        self.assertIn("1 session(s) failed", log.read_text())

    def test_the_notification_has_no_failure_count_when_none_failed(self):
        log = self.osascript()
        self.tools(flagged=self.flagged_doc(self.transcript()))
        self.report()
        self.assertIn("2 candidates in", log.read_text())
        self.assertNotIn("failed", log.read_text())

    def test_is_error_and_timeout_both_count(self):
        log = self.osascript()
        rows = [{"session": f"sess{n}000", "deny": 1, "advise": 0, "total": 1,
                 "transcript": str(self.transcript(name=f"sess{n}000"))} for n in range(2)]
        self.tools(flagged=self.flagged_doc(None) | {"sessions": rows})
        state = self.sandbox / "n"
        real = shutil.which("sleep")
        self.assertIsNotNone(real)
        stub(self.stubs / "claude", (
            f'if [ -e {shlex.quote(str(state))} ]; then exec {shlex.quote(real)} 31; fi\n: > {shlex.quote(str(state))}\n'
            + js({"is_error": True, "subtype": "error_max_turns", "result": "x"})))
        started = time.monotonic()
        text = self.report(RETRO_SESSION_TIMEOUT="1")
        self.assertLess(time.monotonic() - started, 15)
        self.assertIn("Failed: timed out after 1 s", text)
        self.assertIn("2 session(s) failed", log.read_text())

    def test_help_and_readme_name_the_two_variables(self):
        helped = self.run_script("--help").stdout
        readme = (ROOT / "README.md").read_text()
        for text in (helped, readme):
            self.assertIn("RETRO_MAX_BYTES", text)
            self.assertIn("RETRO_SESSION_TIMEOUT", text)

    def skill_blocks(self):
        text = (ROOT / "parts/workflow/skills/retro/SKILL.md").read_text()
        return re.findall(r"```sh\n(.*?)```", text, re.S)

    def test_the_skill_blocks_use_no_sort_or_uniq(self):
        blocks = self.skill_blocks()
        self.assertTrue(blocks)
        for block in blocks:
            self.assertIsNone(re.search(r"\b(sort|uniq)\b", block.replace("sort_by", "")), block)

    def test_each_skill_command_is_in_the_scripts_allowlist(self):
        script = SCRIPT.read_text()
        match = re.search(r"^tools='([^']*)'", script, re.M)
        self.assertIsNotNone(match)
        tools = match.group(1)
        firsts = set(re.findall(r"Bash\(([a-z]+)[: ]", tools))
        for block in self.skill_blocks():
            for line in block.splitlines():
                if not line.strip() or line.startswith("#") or re.match(r"^[A-Za-z_]+=", line):
                    continue
                self.assertIn(line.split()[0], firsts, line)

    def test_the_skill_count_filter_counts_tool_names(self):
        block = next(b for b in self.skill_blocks() if "group_by" in b)
        line = next(l for l in block.splitlines() if "group_by" in l)
        records = "".join(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": n}]}}) + "\n" for n in ("Read", "Bash", "Bash", "Bash", "Read", "Grep"))
        records += '{"type": "assistant", "message": {"con\n'  # a half-written line
        path = self.sandbox / "t.jsonl"
        path.write_text(records)
        done = subprocess.run(["sh", "-c", line], env=dict(os.environ, T=str(path)), capture_output=True,
                              text=True, encoding="utf-8", timeout=30)
        self.assertEqual(done.stdout.split("\n")[:3], ["3 Bash", "2 Read", "1 Grep"], done.stderr)

    def test_the_other_skill_filters_skip_a_truncated_last_line(self):
        block = next(b for b in self.skill_blocks() if "group_by" in b)
        good = [
            {"type": "user", "message": {"content": "hello"}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "is_error": True, "content": "boom"}]}},
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "retro"}}]}},
        ]
        path = self.sandbox / "t2.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in good) + '{"type": "user", "mess\n')
        wanted = {"what the person typed": "hello", "tool calls that failed": "boom", "skills that ran": "retro"}
        lines = [l for l in block.splitlines() if l.startswith("jq") and "group_by" not in l]
        self.assertEqual(len(lines), 3, lines)
        for line, want in zip(lines, wanted.values()):
            done = subprocess.run(["sh", "-c", line], env=dict(os.environ, T=str(path)), capture_output=True,
                                  text=True, encoding="utf-8", timeout=30)
            self.assertEqual(done.returncode, 0, (line, done.stderr))
            self.assertIn(want, done.stdout, line)


if __name__ == "__main__":
    unittest.main()
