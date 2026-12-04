import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sdd.launcher import split_launcher_flags


KIT_ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = KIT_ROOT / "sdd" / "launcher.py"
VERSION = (KIT_ROOT / "sdd" / "VERSION").read_text(encoding="utf-8").strip()


class LauncherTest(unittest.TestCase):
    def run_launcher(self, cwd: Path, *args: str):
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, str(LAUNCHER), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=60,
        )

    def make_repository(
        self,
        root: Path,
        version: str,
        output: str = "LOCAL-CORE",
    ) -> None:
        package = root / "sdd"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("", encoding="utf-8")
        (package / "__main__.py").write_text(
            f"print({output!r})\n",
            encoding="utf-8",
        )
        (package / "VERSION").write_text(version + "\n", encoding="utf-8")

    def test_no_local_package_runs_installed_cli_without_noise(self):
        with tempfile.TemporaryDirectory() as work:
            result = self.run_launcher(Path(work), "--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), VERSION)
        self.assertEqual(result.stderr.strip(), "")

    def test_old_local_package_is_ignored_and_warned(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_repository(root, "0.11.2")
            result = self.run_launcher(root, "--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), VERSION)
        self.assertNotIn("LOCAL-CORE", result.stdout)
        lines = result.stderr.strip().splitlines()
        self.assertEqual(len(lines), 1, result.stderr)
        self.assertIn(VERSION, lines[0])
        self.assertIn("0.11.2", lines[0])
        self.assertIn("sdd init --force", lines[0])
        self.assertIn("#69", lines[0])

    def test_old_local_package_does_not_hide_new_commands(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_repository(root, "0.11.2", "LOCAL-DOCTOR")
            result = self.run_launcher(root, "doctor", "--json")
        self.assertIn(result.returncode, (0, 1), result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["kind"], "doctor")
        self.assertIn("0.11.2", result.stderr)

    def test_same_version_local_package_does_not_warn(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_repository(root, VERSION)
            result = self.run_launcher(root, "--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), VERSION)
        self.assertEqual(result.stderr.strip(), "")

    def test_explicit_local_switch_runs_repository_core(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_repository(root, "0.11.2", "LOCAL-CORE")
            result = self.run_launcher(root, "--local", "--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "LOCAL-CORE")
        self.assertEqual(result.stderr.strip(), "")

    def test_root_option_selects_repo_for_warning(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            target = root / "target"
            target.mkdir()
            self.make_repository(target, "0.11.2")
            result = self.run_launcher(
                root,
                "--root",
                str(target),
                "--version",
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0.11.2", result.stderr)
        self.assertIn(VERSION, result.stderr)

    def test_launcher_flags_do_not_swallow_subcommand_values(self):
        args, use_local, use_kit = split_launcher_flags(
            [
                "--root",
                "repo",
                "--local",
                "resume",
                "--evidence",
                "--local",
            ]
        )
        self.assertTrue(use_local)
        self.assertFalse(use_kit)
        self.assertEqual(
            args,
            ["--root", "repo", "resume", "--evidence", "--local"],
        )


if __name__ == "__main__":
    unittest.main()
