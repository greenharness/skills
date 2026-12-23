"""The sweep reads the state directory and the binary under both names of the router
(relais, and greenlift after the rename window)."""
import os
import unittest
from pathlib import Path
from unittest import mock

from test_sweep_loads import load_sweep


class ReadsBothNames(unittest.TestCase):
    def sweep_with(self, env, home):
        keys = {"GREENLIFT_STATE_DIR": None, "RELAIS_STATE_DIR": None, **env}
        with mock.patch.dict(os.environ, {k: v for k, v in keys.items() if v}, clear=False):
            for k, v in keys.items():
                if not v:
                    os.environ.pop(k, None)
            with mock.patch.object(Path, "home", return_value=Path(home)):
                return load_sweep()

    def test_default_states_hold_both_directories(self):
        sweep = self.sweep_with({}, "/h")
        names = [p.name for p in sweep.RELAIS_STATES]
        self.assertEqual(names, ["greenlift", "relais"])

    def test_each_env_var_moves_only_its_own_directory(self):
        sweep = self.sweep_with({"GREENLIFT_STATE_DIR": "/x/g"}, "/h")
        self.assertEqual(sweep.RELAIS_STATES, [Path("/x/g"), Path("/h/.local/state/relais")])
        sweep = self.sweep_with({"RELAIS_STATE_DIR": "/x/r"}, "/h")
        self.assertEqual(sweep.RELAIS_STATES, [Path("/h/.local/state/greenlift"), Path("/x/r")])

    def test_a_run_under_either_directory_is_recognised(self):
        sweep = self.sweep_with({}, "/h")
        for name in ("greenlift", "relais"):
            with self.subTest(name=name):
                wt = Path(f"/h/.local/state/{name}/worktrees/run-abc123-def4/task")
                self.assertEqual(sweep.relais_run_of(wt), "run-abc123-def4")
        self.assertIsNone(sweep.relais_run_of(Path("/h/.local/state/other/worktrees/run-a-b/task")))


    def test_holders_ask_greenlift_when_only_it_resolves(self):
        sweep = self.sweep_with({}, "/h")
        asked = []
        def run(cmd, **kw):
            asked.append(cmd[0])
            return True, "{}"
        which = lambda n, *a, **k: f"/bin/{n}" if n == "greenlift" else None
        with mock.patch.object(sweep.shutil, "which", which), mock.patch.object(sweep, "run", run):
            sweep.read_holders()
        self.assertEqual(asked, ["/bin/greenlift"])


if __name__ == "__main__":
    unittest.main()
