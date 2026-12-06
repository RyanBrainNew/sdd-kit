import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from sdd.agents import BEGIN_MARKER, END_MARKER
from sdd.doctor import run_doctor
from sdd import __version__


KIT_ROOT = Path(__file__).resolve().parents[1]


class DoctorTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "order-api"
        self.root.mkdir()
        (self.root / "sdd").mkdir()
        (self.root / "sdd" / "__main__.py").write_text("", encoding="utf-8")
        (self.root / "sdd" / "VERSION").write_text("1.2.3\n", encoding="utf-8")
        (self.root / "sdd" / "manifest.json").write_text(
            json.dumps({"version": "1.2.3", "files": {}}),
            encoding="utf-8",
        )
        self.write_config()
        (self.root / "AGENTS.md").write_text(
            f"{BEGIN_MARKER}\n# Managed\n{END_MARKER}\n",
            encoding="utf-8",
        )
        hooks = self.root / ".githooks"
        hooks.mkdir()
        for name in ("pre-commit", "commit-msg", "pre-push"):
            (hooks / name).write_text("#!/bin/sh\n", encoding="utf-8")
        hook_log = self.root / ".sdd" / "runtime" / "hooks.log"
        hook_log.parent.mkdir(parents=True)
        hook_log.write_text(
            "2026-12-02T10:00:00+08:00\tpre-commit\tpass\tok\n",
            encoding="utf-8",
        )
        self.git("init", "-q")
        self.git("config", "user.email", "doctor@example.com")
        self.git("config", "user.name", "Doctor Test")
        self.git("config", "core.hooksPath", ".githooks")
        self.commit_all("initial")

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def commit_all(self, message):
        self.git("add", "-A")
        completed = self.git("commit", "-qm", message)
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def write_config(self, **overrides):
        config = {
            "project": "order-api-service",
            "test_commands": ["python -m unittest"],
        }
        config.update(overrides)
        (self.root / "sdd" / "config.json").write_text(
            json.dumps(config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def write_spec(self, spec_id, state="PR_READY", pr_url=None):
        directory = self.root / "docs" / "specs" / spec_id
        directory.mkdir(parents=True, exist_ok=True)
        payload = {"spec_id": spec_id, "state": state}
        if pr_url is not None:
            payload["pr_url"] = pr_url
        (directory / "state.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def check(self, check_id):
        return next(
            item for item in run_doctor(self.root)["checks"]
            if item["id"] == check_id
        )

    def doctor_with_pr(self, pr):
        with mock.patch("sdd.doctor._gh_pr_view", return_value=pr):
            return run_doctor(self.root)

    def run_cli(self):
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "--root",
                str(self.root),
                "doctor",
                "--json",
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_healthy_workspace_passes(self):
        payload = run_doctor(self.root)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["errors"], 0)
        self.assertEqual(payload["warnings"], 0)
        entry = self.check("entry")
        self.assertEqual(entry["status"], "ok")
        self.assertIn(__version__, entry["message"])
        self.assertIn("1.2.3", entry["message"])
        self.assertIn("sdd --local", entry["message"])

    def test_untracked_core_is_an_error(self):
        self.git("rm", "-r", "--cached", "-q", "sdd")
        check = self.check("core-tracked")
        self.assertEqual(check["status"], "error")
        self.assertIn("git add sdd", check["fix"])
        completed = self.run_cli()
        self.assertEqual(completed.returncode, 1, completed.stderr)

    def test_managed_block_must_exist_in_head(self):
        (self.root / "AGENTS.md").write_text("# local only\n", encoding="utf-8")
        self.commit_all("remove managed block")
        check = self.check("managed-block-tracked")
        self.assertEqual(check["status"], "error")
        self.assertIn("sync-agent", check["fix"])

    def test_missing_hooks_directory_is_an_error(self):
        for path in sorted((self.root / ".githooks").iterdir(), reverse=True):
            path.unlink()
        (self.root / ".githooks").rmdir()
        check = self.check("hooks")
        self.assertEqual(check["status"], "error")
        self.assertIn("python -m sdd init", check["fix"])

    def test_missing_pre_push_is_an_error(self):
        (self.root / ".githooks" / "pre-push").unlink()
        check = self.check("hooks")
        self.assertEqual(check["status"], "error")
        self.assertIn("pre-push", check["message"])

    def test_missing_hook_log_warns_without_failing(self):
        (self.root / ".sdd" / "runtime" / "hooks.log").unlink()
        payload = run_doctor(self.root)
        self.assertTrue(payload["ok"])
        self.assertEqual(self.check("hooks-log")["status"], "warning")
        self.assertIn("从未产生", self.check("hooks-log")["message"])

    def test_empty_test_commands_is_an_error(self):
        self.write_config(test_commands=[])
        check = self.check("test-commands")
        self.assertEqual(check["status"], "error")
        self.assertIn("--test-command", check["fix"])

    def test_version_mismatch_is_an_error(self):
        (self.root / "sdd" / "VERSION").write_text("9.9.9\n", encoding="utf-8")
        check = self.check("version")
        self.assertEqual(check["status"], "error")
        self.assertIn("manifest --write", check["fix"])

    def test_project_fallback_warns_without_failing(self):
        self.write_config(project=self.root.name)
        payload = run_doctor(self.root)
        self.assertTrue(payload["ok"])
        self.assertGreaterEqual(payload["warnings"], 1)
        self.assertEqual(self.check("project")["status"], "warning")
        completed = self.run_cli()
        self.assertEqual(completed.returncode, 0, completed.stderr)
        parsed = json.loads(completed.stdout)
        self.assertTrue(parsed["ok"])

    def test_suspicious_project_label_warns(self):
        self.write_config(project="测试工作区")
        check = self.check("project")
        self.assertEqual(check["status"], "warning")
        self.assertIn("兜底", check["message"])
        self.assertTrue(run_doctor(self.root)["ok"])

    def test_stale_spec_merged_pr_is_an_error_with_commands(self):
        self.write_spec(
            "SPEC-REQ-901",
            pr_url="https://github.com/RyanBrainNew/sdd-kit/pull/901",
        )
        payload = self.doctor_with_pr(
            ({"state": "MERGED", "mergedAt": "2026-12-06T01:00:00Z"}, "")
        )
        self.assertFalse(payload["ok"])
        check = next(
            item for item in payload["checks"]
            if item["id"] == "stale-specs"
        )
        self.assertEqual(check["status"], "error")
        self.assertIn("SPEC-REQ-901", check["message"])
        self.assertIn(
            "python -m sdd merge --spec SPEC-REQ-901 --request",
            check["message"],
        )
        self.assertIn(
            "python -m sdd merge --spec SPEC-REQ-901 --confirm <code>",
            check["message"],
        )
        self.assertIn(
            "python -m sdd merge --spec SPEC-REQ-901 --human",
            check["message"],
        )
        self.assertIn('--evidence "PR merged"', check["message"])

    def test_stale_spec_open_pr_is_ok(self):
        self.write_spec(
            "SPEC-REQ-902",
            pr_url="https://github.com/RyanBrainNew/sdd-kit/pull/902",
        )
        payload = self.doctor_with_pr(({"state": "OPEN", "mergedAt": None}, ""))
        self.assertTrue(payload["ok"])
        check = next(
            item for item in payload["checks"]
            if item["id"] == "stale-specs"
        )
        self.assertEqual(check["status"], "ok")

    def test_stale_spec_without_pr_url_warns(self):
        self.write_spec("SPEC-REQ-903")
        with mock.patch("sdd.doctor._gh_pr_view") as gh:
            payload = run_doctor(self.root)
        gh.assert_not_called()
        self.assertTrue(payload["ok"])
        check = next(
            item for item in payload["checks"]
            if item["id"] == "stale-specs"
        )
        self.assertEqual(check["status"], "warning")
        self.assertIn("没有 pr_url", check["message"])

    def test_stale_spec_gh_missing_warns_without_error(self):
        self.write_spec(
            "SPEC-REQ-904",
            pr_url="https://github.com/RyanBrainNew/sdd-kit/pull/904",
        )
        real_run = subprocess.run

        def fake_run(command, *args, **kwargs):
            if command and command[0] == "gh":
                raise FileNotFoundError("gh")
            return real_run(command, *args, **kwargs)

        with mock.patch("sdd.doctor.subprocess.run", side_effect=fake_run):
            payload = run_doctor(self.root)
        self.assertTrue(payload["ok"])
        check = next(
            item for item in payload["checks"]
            if item["id"] == "stale-specs"
        )
        self.assertEqual(check["status"], "warning")
        self.assertIn("无法验证 PR 状态", check["message"])
        self.assertIn("gh 不可用", check["message"])

    def test_stale_spec_gh_failure_warns_without_error(self):
        self.write_spec(
            "SPEC-REQ-905",
            pr_url="https://github.com/RyanBrainNew/sdd-kit/pull/905",
        )
        real_run = subprocess.run

        def fake_run(command, *args, **kwargs):
            if command and command[0] == "gh":
                return subprocess.CompletedProcess(
                    command,
                    1,
                    stdout="",
                    stderr="authentication required",
                )
            return real_run(command, *args, **kwargs)

        with mock.patch("sdd.doctor.subprocess.run", side_effect=fake_run):
            payload = run_doctor(self.root)
        self.assertTrue(payload["ok"])
        check = next(
            item for item in payload["checks"]
            if item["id"] == "stale-specs"
        )
        self.assertEqual(check["status"], "warning")
        self.assertIn("无法验证 PR 状态", check["message"])
        self.assertIn("gh 调用失败", check["message"])


if __name__ == "__main__":
    unittest.main()
