"""merge-when-green's R&D branch checks the lockfile on the head it merges.

f206: two green rnd PRs that each touched package.json merged cleanly with git
and broke main's frozen install. The R&D Install check runs the frozen install
on the recorded head before the merge, and the merge pins that head.
Wording is pinned, and the extracted commands run on fixtures.
"""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = (ROOT / "parts/gate/skills/merge-when-green/SKILL.md").read_text(encoding="utf-8")
INSTALL = TEXT[TEXT.index("- **Install check**"):TEXT.index("- **Merge** as in step 4")]
MERGE = TEXT[TEXT.index("- **Merge** as in step 4"):]

ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV["GIT_CONFIG_GLOBAL"] = "/dev/null"


def git(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True,
                          text=True, env=ENV, timeout=30).stdout.strip()


class Wording(unittest.TestCase):
    def test_install_check_pins_the_order_and_the_head(self):
        for s in ("Record `<head-sha>`", "lifecycle scripts off", "pnpm install --frozen-lockfile --ignore-scripts",
                  "npm ci --ignore-scripts", "uv sync --locked", "cargo fetch --locked",
                  "go list -mod=readonly ./...", "timeout 600", "install not verified",
                  "is not reported as a lockfile fault", "skipped: no lockfile",
                  "lockfile check: <manager> rc=<n>", "git status --short --untracked-files=no"):
            self.assertIn(s, INSTALL, s)

    def test_yarn_berry_only(self):
        self.assertIn("Yarn Berry only", INSTALL)
        self.assertIn("skipped: unsupported", INSTALL)

    def test_workspace_markers_named(self):
        for m in ("`workspaces` in the root `package.json`", "`pnpm-workspace.yaml`",
                  "`[tool.uv.workspace]`", "`go.work`", "`[workspace]` in the root `Cargo.toml`"):
            self.assertIn(m, INSTALL, m)

    def test_merge_is_pinned_and_follows_the_install(self):
        first = MERGE.splitlines()[0]
        # the existing base-current test pins this prefix
        self.assertIn("step 1d, read again", first)
        self.assertIn("the install check (when it applies) has passed", first)
        self.assertIn("`headRefOid` again: it must equal `<head-sha>`", MERGE)
        self.assertIn("--match-head-commit <head-sha>", MERGE)
        self.assertIn("do not merge", MERGE)

    def test_order_install_before_merge(self):
        self.assertLess(TEXT.index("- **Install check**"), TEXT.index("- **Merge** as in step 4"))


def make_repo(d):
    up, wt = d / "up", d / "wt"
    up.mkdir()
    git(up, "init", "-q", "-b", "main")
    for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false"),
                 ("core.hooksPath", "/dev/null")):
        git(up, "config", k, v)
    for path, body in {"package.json": "{}\n", "pnpm-lock.yaml": "lock 1\n",
                       "docs/a.md": "a\n", "packages/app/package.json": "{}\n"}.items():
        (up / path).parent.mkdir(parents=True, exist_ok=True)
        (up / path).write_text(body)
    git(up, "add", "-A")
    git(up, "commit", "-q", "-m", "base")
    subprocess.run(["git", "clone", "-q", str(up), str(wt)], check=True, env=ENV, timeout=30)
    git(wt, "checkout", "-q", "-b", "pr")
    return up, wt


class DiffCommandOnFixtures(unittest.TestCase):
    """The extracted diff command, run on each kind of change."""

    def diff_names(self, change):
        with tempfile.TemporaryDirectory() as d:
            up, wt = make_repo(Path(d))
            change(wt)
            git(wt, "add", "-A")
            git(wt, "commit", "-q", "-m", "change")
            head = git(wt, "rev-parse", "HEAD")
            cmd = "git -C {wt} diff --name-only origin/main...{head}".format(wt=wt, head=head)
            # the fetch the step runs first, against the fixture origin
            git(wt, "fetch", "-q", "origin", "main")
            return subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                  env=ENV, timeout=30).stdout.split()

    def test_manifest_change_is_a_trigger(self):
        names = self.diff_names(lambda wt: (wt / "package.json").write_text('{"a":1}\n'))
        self.assertEqual(names, ["package.json"])

    def test_docs_only_is_not_a_trigger(self):
        names = self.diff_names(lambda wt: (wt / "docs/a.md").write_text("b\n"))
        self.assertEqual(names, ["docs/a.md"])

    def test_nested_manifest_is_listed_for_the_marker_check(self):
        names = self.diff_names(lambda wt: (wt / "packages/app/package.json").write_text('{"b":1}\n'))
        self.assertEqual(names, ["packages/app/package.json"])


class MergeCommandPinsTheHead(unittest.TestCase):
    """The extracted merge command against a fake gh that reads --match-head-commit."""

    FAKE_GH = """#!/bin/sh
# fake gh: merge refuses when --match-head-commit differs from the current head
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
        m = re.search(r"`gh pr merge [^`]*--match-head-commit <head-sha>`", MERGE)
        self.assertIsNotNone(m, "merge command is extracted from the text")
        return m.group(0).strip("`").replace("<head-sha>", head).replace("<n>", "7").replace("<owner>/<repo>", "o/r")

    def run_with(self, head, current):
        with tempfile.TemporaryDirectory() as d:
            bindir = Path(d) / "bin"
            bindir.mkdir()
            gh = bindir / "gh"
            gh.write_text(self.FAKE_GH)
            gh.chmod(0o755)
            env = dict(ENV, PATH=f"{bindir}:{ENV['PATH']}", FAKE_HEAD=current)
            return subprocess.run(self.merge_cmd(head), shell=True, capture_output=True,
                                  text=True, env=env, timeout=30).returncode

    def test_unchanged_head_merges(self):
        self.assertEqual(self.run_with("a" * 40, "a" * 40), 0)

    def test_moved_head_is_refused(self):
        self.assertEqual(self.run_with("a" * 40, "b" * 40), 1)

    def test_flag_is_present_with_the_recorded_sha(self):
        self.assertIn("--match-head-commit " + "c" * 40, self.merge_cmd("c" * 40))


if __name__ == "__main__":
    unittest.main()
