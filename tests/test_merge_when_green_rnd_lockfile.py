"""merge-when-green's R&D branch checks the lockfile on the head it merges.

f206: two green rnd PRs that each touched package.json merged cleanly with git
and broke main's frozen install. The R&D Install check runs the frozen install
on the recorded head before the merge, and the merge pins that head.

The commands are extracted from the skill text, so a drift in the text fails
here. Wording is pinned; the commands run on git and pnpm fixtures.
"""
import fnmatch
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = (ROOT / "parts/gate/skills/merge-when-green/SKILL.md").read_text(encoding="utf-8")


def section(start, end=None):
    if start not in TEXT:
        raise AssertionError(f"anchor missing: {start!r}")
    i = TEXT.index(start)
    if end is None:
        return TEXT[i:]
    if end not in TEXT[i:]:
        raise AssertionError(f"anchor missing: {end!r}")
    return TEXT[i:TEXT.index(end, i)]


INSTALL = section("- **Install check**", "- **Merge** as in step 4")
MERGE = section("- **Merge** as in step 4")

ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV["GIT_CONFIG_GLOBAL"] = "/dev/null"
PNPM_ENV = dict(ENV, CI="true")

# The basename patterns the step names; the matcher below applies the same list.
PATTERNS = ["package.json", "*.lock", "*-lock.*", "go.mod", "go.sum", "Cargo.toml",
            "pyproject.toml", "pnpm-workspace.yaml", "go.work", "bun.lockb"]


def git(cwd, *git_args):
    return subprocess.run(["git", "-C", str(cwd), *git_args], check=True, capture_output=True,
                          text=True, env=ENV, timeout=60).stdout.strip()


def skill_patterns():
    """The patterns the skill lists, parentheticals (which name examples) removed."""
    start, end = "basename of each path against", ". A nested manifest"
    listed = section(start, end)[len(start):]
    return re.findall(r"`([^`]+)`", re.sub(r"\([^()]*\)", "", listed))


def set_identity(repo):
    """A commit identity of the repository's own, as CI has no global one."""
    for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false"),
                 ("core.hooksPath", "/dev/null")):
        git(repo, "config", k, v)


def triggers(names):
    """The step's basename rule: a changed path that matches a pattern triggers."""
    return [n for n in names if any(fnmatch.fnmatchcase(Path(n).name, p) for p in PATTERNS)]


class Wording(unittest.TestCase):
    def test_install_check_pins_commands_and_order(self):
        for s in ("Record `<head-sha>`", "lifecycle scripts off", "pnpm install --frozen-lockfile --ignore-scripts",
                  "npm ci --ignore-scripts", "uv sync --locked", "cargo fetch --locked",
                  "go mod verify` then `go list -mod=readonly ./...`", "timeout 600",
                  "install not verified", "is not reported as a lockfile fault", "skipped: no lockfile",
                  "lockfile check: <manager> rc=<n>", "git status --short --untracked-files=no",
                  "Any other non-zero exit: do not merge, and report the install's last error line",
                  "missing manager"):
            self.assertIn(s, INSTALL, s)

    def test_basename_patterns_are_exactly_those_the_step_lists(self):
        self.assertEqual(set(skill_patterns()), set(PATTERNS))

    def test_yarn_berry_only(self):
        self.assertIn("Yarn Berry only", INSTALL)
        self.assertIn("skipped: unsupported", INSTALL)

    def test_workspace_markers_named(self):
        for m in ("`workspaces` in the root `package.json`", "`pnpm-workspace.yaml`",
                  "`[tool.uv.workspace]`", "`go.work`", "`[workspace]` in the root `Cargo.toml`"):
            self.assertIn(m, INSTALL, m)

    def test_merge_is_pinned_after_the_install(self):
        first = MERGE.splitlines()[0]
        self.assertIn("step 1d, read again", first)  # the base-current test pins this prefix
        self.assertIn("the install check (when it applies) has passed", first)
        self.assertIn("`headRefOid` again: it must equal `<head-sha>`", MERGE)
        self.assertIn("--match-head-commit <head-sha>", MERGE)
        self.assertIn("If that condition is unavailable or rejected, do not merge", MERGE)

    def test_order_install_before_merge(self):
        self.assertLess(TEXT.index("- **Install check**"), TEXT.index("- **Merge** as in step 4"))


def make_repo(scratch_dir):
    up, wt = scratch_dir / "up", scratch_dir / "wt"
    up.mkdir()
    git(up, "init", "-q", "-b", "main")
    set_identity(up)
    files = {"package.json": "{}\n", "pnpm-lock.yaml": "lock 1\n", "docs/a.md": "a\n",
             "packages/app/package.json": "{}\n"}
    for path, body in files.items():
        (up / path).parent.mkdir(parents=True, exist_ok=True)
        (up / path).write_text(body)
    git(up, "add", "-A")
    git(up, "commit", "-q", "-m", "base")
    subprocess.run(["git", "clone", "-q", str(up), str(wt)], check=True, env=ENV, timeout=60)
    set_identity(wt)  # the clone does not inherit the upstream's identity
    git(wt, "checkout", "-q", "-b", "pr")
    return up, wt


def change_and_list(wt, edit):
    """Commit `edit` on the PR branch and return the extracted diff command's paths."""
    edit(wt)
    git(wt, "add", "-A")
    git(wt, "commit", "-q", "-m", "change")
    head = git(wt, "rev-parse", "HEAD")
    git(wt, "fetch", "-q", "origin", "main")  # the step's fetch, first
    m = re.search(r"`(git -C <worktree> diff --name-only origin/<base>\.\.\.<head-sha>)`", INSTALL)
    if m is None:
        raise AssertionError("diff command not found in the Install check")
    cmd = m.group(1).replace("<worktree>", shlex.quote(str(wt))).replace("<base>", "main") \
        .replace("<head-sha>", head)
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=ENV, timeout=60)
    if out.returncode != 0:
        raise AssertionError(f"diff command failed: {out.stderr}")
    return out.stdout.split()


class DiffFixtures(unittest.TestCase):
    def test_manifest_change_triggers(self):
        with tempfile.TemporaryDirectory() as scratch:
            _, wt = make_repo(Path(scratch))
            names = change_and_list(wt, lambda w: (w / "package.json").write_text('{"a":1}\n'))
            self.assertEqual(triggers(names), ["package.json"])

    def test_docs_only_does_not_trigger(self):
        with tempfile.TemporaryDirectory() as scratch:
            _, wt = make_repo(Path(scratch))
            names = change_and_list(wt, lambda w: (w / "docs/a.md").write_text("b\n"))
            self.assertEqual(names, ["docs/a.md"])
            self.assertEqual(triggers(names), [])

    def test_lockfile_change_triggers(self):
        with tempfile.TemporaryDirectory() as scratch:
            _, wt = make_repo(Path(scratch))
            names = change_and_list(wt, lambda w: (w / "pnpm-lock.yaml").write_text("lock 2\n"))
            self.assertEqual(triggers(names), ["pnpm-lock.yaml"])

    def test_nested_manifest_is_matched_by_basename(self):
        with tempfile.TemporaryDirectory() as scratch:
            _, wt = make_repo(Path(scratch))
            names = change_and_list(wt, lambda w: (w / "packages/app/package.json").write_text('{"b":1}\n'))
            self.assertEqual(triggers(names), ["packages/app/package.json"])


class InstallFailsOnStaleLockfile(unittest.TestCase):
    """The extracted install, run for real on a stale pnpm fixture, exits non-zero."""

    @unittest.skipUnless(shutil.which("pnpm") or os.environ.get("PNPM_REQUIRED") == "1",
                         "pnpm not installed")
    def test_pnpm_frozen_install_rejects_a_stale_root_lockfile_after_a_nested_change(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "packages/app").mkdir(parents=True)
            (root / "pnpm-workspace.yaml").write_text("packages:\n  - packages/*\n")
            (root / "package.json").write_text('{"name":"r","version":"1.0.0","private":true}\n')
            (root / "packages/app/package.json").write_text('{"name":"app","version":"1.0.0"}\n')
            subprocess.run(["pnpm", "install", "--lockfile-only", "--ignore-scripts"], cwd=root,
                           capture_output=True, env=PNPM_ENV, timeout=120, check=True)
            # the nested member gains a dependency; the root lockfile is unchanged
            (root / "packages/app/package.json").write_text(
                '{"name":"app","version":"1.0.0","dependencies":{"is-number":"7.0.0"}}\n')
            # the extracted install command for pnpm, run at the root
            m = re.search(r"`(pnpm install --frozen-lockfile --ignore-scripts)`", INSTALL)
            self.assertIsNotNone(m, "pnpm install command not in the Install check")
            out = subprocess.run(m.group(1), shell=True, cwd=root, capture_output=True,
                                 text=True, env=PNPM_ENV, timeout=120)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("ERR_PNPM_OUTDATED_LOCKFILE", out.stdout + out.stderr)


class InstallExitPropagates(unittest.TestCase):
    """The extracted install, in its wrapper, against a fake pnpm that exits 1, returns 1."""

    def test_fake_manager_exit_status_reaches_the_caller(self):
        m = re.search(r"`(pnpm install --frozen-lockfile --ignore-scripts)`", INSTALL)
        self.assertIsNotNone(m, "pnpm install command not in the Install check")
        sentence = re.search(r"Wrap it in (.*?)\. ", INSTALL)
        self.assertIsNotNone(sentence, "wrapper sentence not in the Install check")
        wrappers = re.findall(r"`([^`]+)`", sentence.group(1))
        self.assertEqual(wrappers, ["timeout 600", "gtimeout 600"])
        available = [w for w in wrappers if shutil.which(w.split()[0], path=ENV.get("PATH", os.defpath))]
        self.assertTrue(available, "neither timeout nor gtimeout is installed")
        with tempfile.TemporaryDirectory() as scratch:
            bindir = Path(scratch) / "bin"
            bindir.mkdir()
            fake = bindir / "pnpm"
            fake.write_text("#!/bin/sh\necho 'ERR_PNPM_OUTDATED_LOCKFILE' >&2\nexit 1\n")
            fake.chmod(0o755)
            env = dict(ENV, PATH=f"{bindir}:{ENV.get('PATH', os.defpath)}")
            rc = subprocess.run(f"{available[0]} {m.group(1)}", shell=True, cwd=scratch, env=env,
                                capture_output=True, text=True, timeout=60).returncode
            self.assertEqual(rc, 1)
        self.assertIn("Any other non-zero exit: do not merge", INSTALL)


class MergeCommandPinsTheHead(unittest.TestCase):
    """The extracted merge command against a fake gh that reads --match-head-commit."""

    FAKE_GH = """#!/bin/sh
want=""; prev=""
for a in "$@"; do
  if [ "$prev" = "--match-head-commit" ]; then want="$a"; fi
  prev="$a"
done
[ -n "$want" ] || { echo "no --match-head-commit" >&2; exit 2; }
if [ "$want" = "$FAKE_HEAD" ]; then echo merged; exit 0; fi
echo "head moved" >&2; exit 1
"""

    def merge_cmd(self, head):
        m = re.search(r"`(gh pr merge [^`]*--match-head-commit <head-sha>)`", MERGE)
        self.assertIsNotNone(m, "merge command is extracted from the text")
        return m.group(1).replace("<head-sha>", head).replace("<n>", "7").replace("<owner>/<repo>", "o/r")

    def run_with(self, head, current):
        with tempfile.TemporaryDirectory() as scratch:
            bindir = Path(scratch) / "bin"
            bindir.mkdir()
            gh = bindir / "gh"
            gh.write_text(self.FAKE_GH)
            gh.chmod(0o755)
            env = dict(ENV, PATH=f"{bindir}:{ENV.get('PATH', os.defpath)}", FAKE_HEAD=current)
            return subprocess.run(self.merge_cmd(head), shell=True, capture_output=True,
                                  text=True, env=env, timeout=60).returncode

    def test_unchanged_head_merges(self):
        self.assertEqual(self.run_with("a" * 40, "a" * 40), 0)

    def test_moved_head_is_refused(self):
        self.assertEqual(self.run_with("a" * 40, "b" * 40), 1)

    def test_flag_is_present_with_the_recorded_sha(self):
        self.assertIn("--match-head-commit " + "c" * 40, self.merge_cmd("c" * 40))


if __name__ == "__main__":
    unittest.main()
