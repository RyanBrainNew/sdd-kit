import os
import subprocess
import sys
import unittest

try:
    from tests.test_sdd import SPEC_ID, SPEC_TEXT, SddFlowBase
except ImportError:  # pragma: no cover - unittest discover
    from test_sdd import SPEC_ID, SPEC_TEXT, SddFlowBase


class HookLogTests(SddFlowBase):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.git("config", "user.email", "hooks@example.invalid")
        self.git("config", "user.name", "Hooks Test")

    def git(self, *args):
        return subprocess.run(
            ["git", *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )

    def log_records(self):
        path = self.root / ".sdd" / "runtime" / "hooks.log"
        self.assertTrue(path.is_file(), "hook 未写日志")
        return [
            line.split("\t")
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def test_pre_commit_logs_pass_and_block(self):
        self.run_sdd("hook", "pre-commit")
        records = self.log_records()
        self.assertEqual(records[-1][1], "pre-commit")
        self.assertEqual(records[-1][2], "pass")

        spec_dir = self.root / "docs" / "specs"
        spec_dir.mkdir(parents=True, exist_ok=True)
        duplicate = spec_dir / "spec_v2.md"
        duplicate.write_text("# duplicate\n", encoding="utf-8")
        self.git("add", str(duplicate.relative_to(self.root)))

        blocked = self.run_sdd("hook", "pre-commit", expect=1)
        self.assertIn("禁止创建重复版本文件", blocked.stderr)
        records = self.log_records()
        self.assertEqual(records[-1][1], "pre-commit")
        self.assertEqual(records[-1][2], "block")
        self.assertIn("重复版本", records[-1][3])

    def test_hook_output_is_utf8_without_env_override(self):
        env = os.environ.copy()
        env.pop("PYTHONIOENCODING", None)
        env["PYTHONUTF8"] = "0"
        result = subprocess.run(
            [
                sys.executable,
                str(self.root / "sdd" / "scripts" / "sdd.py"),
                "hook",
                "pre-commit",
            ],
            cwd=self.root,
            capture_output=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout.decode("utf-8")
        self.assertIn("pre-commit 检查通过", text)

    def test_commit_msg_logs_pass_and_block(self):
        self.new_spec()
        self.approve_valid_spec()
        message = self.root / "message.txt"
        message.write_text(
            "%srdcloud-553377 docs(spec): 更新规格\n\n"
            f"Spec-Id: {SPEC_ID}\n",
            encoding="utf-8",
        )
        self.run_sdd(
            "hook", "commit-msg", "--message-file", str(message)
        )
        records = self.log_records()
        self.assertEqual(records[-1][1], "commit-msg")
        self.assertEqual(records[-1][2], "pass")

        message.write_text("bad message\n", encoding="utf-8")
        blocked = self.run_sdd(
            "hook", "commit-msg", "--message-file", str(message), expect=1
        )
        self.assertIn("首行必须匹配", blocked.stderr)
        records = self.log_records()
        self.assertEqual(records[-1][1], "commit-msg")
        self.assertEqual(records[-1][2], "block")
        self.assertIn("首行必须匹配", records[-1][3])

    def test_bootstrap_commit_passes_before_first_spec(self):
        self.run_sdd("init", "--hooks")
        message = self.root / "message.txt"
        message.write_text("chore(sdd): bootstrap\n", encoding="utf-8")
        passed = self.run_sdd(
            "hook", "commit-msg", "--message-file", str(message)
        )
        self.assertIn("bootstrap", passed.stdout)

        self.new_spec()
        blocked = self.run_sdd(
            "hook", "commit-msg", "--message-file", str(message), expect=1
        )
        self.assertIn("Spec-Id", blocked.stderr)

    def test_spec_only_commit_does_not_require_design_or_tasks_staged(self):
        self.new_spec()
        self.write(f"docs/specs/{SPEC_ID}/spec.md", SPEC_TEXT)
        self.git("add", f"docs/specs/{SPEC_ID}/spec.md")
        self.run_sdd("hook", "pre-commit")
        staged = self.git(
            "diff", "--cached", "--name-only"
        ).stdout.splitlines()
        self.assertEqual(staged, [f"docs/specs/{SPEC_ID}/spec.md"])

    def test_pre_push_passes_without_specs(self):
        self.run_sdd("hook", "pre-push")
        records = self.log_records()
        self.assertEqual(records[-1][1], "pre-push")
        self.assertEqual(records[-1][2], "pass")

    def test_pre_push_blocks_failed_ci_checks(self):
        self.new_spec()
        blocked = self.run_sdd("hook", "pre-push", expect=1)
        self.assertIn("CI 检查要求状态为 PR_READY 或 MERGED", blocked.stdout)
        records = self.log_records()
        self.assertEqual(records[-1][1], "pre-push")
        self.assertEqual(records[-1][2], "block")
        self.assertNotEqual(records[-1][3], "no details")


if __name__ == "__main__":
    unittest.main()
