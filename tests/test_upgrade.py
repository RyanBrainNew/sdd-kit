import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sdd import __version__
from sdd.agents import BEGIN_MARKER, END_MARKER
from sdd.core import verify_core
from sdd.doctor import run_doctor


KIT_ROOT = Path(__file__).resolve().parents[1]
OLD_VERSION = "0.11.2"


class UpgradeCliTest(unittest.TestCase):
    AGENT_ENV_VARS = (
        "CODEX_THREAD_ID",
        "CODEX_SANDBOX",
        "CLAUDE_CODE_SESSION_ID",
        "CLAUDECODE",
        "CLAUDE_CODE_ENTRYPOINT",
        "CURSOR_CONVERSATION_ID",
        "CURSOR_TRACE_ID",
    )

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def git(self, root, *args, check=False):
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if check and completed.returncode != 0:
            self.fail(completed.stderr or completed.stdout)
        return completed

    def make_legacy_repo(self, name="legacy"):
        root = self.base / name
        (root / "sdd").mkdir(parents=True)
        (root / "docs" / "specs" / "SPEC-OLD-001").mkdir(parents=True)
        (root / "sdd" / "reports" / "SPEC-OLD-001").mkdir(parents=True)
        (root / "sdd" / "context").mkdir(parents=True)
        (root / ".sdd" / "runtime" / "sessions").mkdir(parents=True)
        (root / ".githooks").mkdir()
        (root / "app").mkdir()

        (root / "sdd" / "VERSION").write_text(
            OLD_VERSION + "\n", encoding="utf-8"
        )
        config = {
            "project": "legacy-api",
            "sdd_level": "L2",
            "spec_root": "docs/specs",
            "report_root": "sdd/reports",
            "prd_index": "docs/prd-index.md",
            "prd_mode": "workitem",
            "require_prd_index": True,
            "test_globs": ["tests/**/*"],
            "exclude_dirs": [".git", "__pycache__"],
            "test_commands": ["make test"],
            "require_commit_sha": False,
            "require_approver": False,
            "require_artifact_hash": False,
        }
        (root / "sdd" / "config.json").write_text(
            json.dumps(config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (root / "sdd" / "context" / "team.md").write_text(
            "# team context\n", encoding="utf-8"
        )
        (root / "docs" / "specs" / "SPEC-OLD-001" / "spec.md").write_text(
            "# keep this spec\n", encoding="utf-8"
        )
        (root / "sdd" / "reports" / "SPEC-OLD-001" / "report.md").write_text(
            "# keep this report\n", encoding="utf-8"
        )
        (root / ".sdd" / "runtime" / "sessions" / "s.json").write_text(
            '{"keep": true}\n', encoding="utf-8"
        )
        (root / "app" / "main.py").write_text(
            "print('business')\n", encoding="utf-8"
        )
        (root / ".githooks" / "pre-commit").write_text(
            "#!/bin/sh\n# old pre-commit\n", encoding="utf-8"
        )
        (root / ".githooks" / "commit-msg").write_text(
            "#!/bin/sh\n# old commit-msg\n", encoding="utf-8"
        )

        before = "\n".join(f"legacy line {index}" for index in range(1, 46))
        (root / "AGENTS.md").write_text(
            before
            + "\n\n"
            + BEGIN_MARKER
            + "\n# old managed block\n"
            + END_MARKER
            + "\n",
            encoding="utf-8",
        )

        self.git(root, "init", "-q", check=True)
        self.git(root, "config", "user.email", "upgrade@example.com", check=True)
        self.git(root, "config", "user.name", "Upgrade Test", check=True)
        self.git(root, "add", "-A", check=True)
        self.git(root, "commit", "-qm", "legacy baseline", "--no-verify", check=True)
        return root

    def run_upgrade(self, target, *args, expect=0, env=None):
        process_env = os.environ.copy()
        for name in self.AGENT_ENV_VARS:
            process_env.pop(name, None)
        process_env.setdefault("PYTHONIOENCODING", "utf-8")
        if env:
            process_env.update(env)
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "upgrade",
                "--target",
                str(target),
                "--json",
                *args,
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=process_env,
        )
        self.assertEqual(
            completed.returncode,
            expect,
            msg=f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}",
        )
        try:
            payload = json.loads(completed.stdout)
        except json.JSONDecodeError:
            payload = {"raw": completed.stdout, "stderr": completed.stderr}
        return payload, completed

    def snapshot(self, root):
        result = {}
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            if relative.startswith(".git/"):
                continue
            result[relative] = path.read_bytes()
        return result

    def test_upgrade_legacy_workspace(self):
        root = self.make_legacy_repo()
        payload, _ = self.run_upgrade(root)

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["kind"], "upgrade")
        self.assertEqual(payload["from_version"], OLD_VERSION)
        self.assertEqual(payload["to_version"], __version__)
        self.assertFalse(payload["latest"])
        self.assertEqual(
            (root / "sdd" / "VERSION").read_text(encoding="utf-8").strip(),
            __version__,
        )

    def test_second_upgrade_is_idempotent(self):
        root = self.make_legacy_repo()
        self.run_upgrade(root)
        before = self.snapshot(root)

        payload, _ = self.run_upgrade(root)

        self.assertTrue(payload["ok"])
        self.assertTrue(payload["latest"])
        self.assertEqual(payload["actions"], [])
        self.assertEqual(self.snapshot(root), before)

    def test_reject_newer_repository(self):
        root = self.make_legacy_repo()
        (root / "sdd" / "VERSION").write_text("9.9.9\n", encoding="utf-8")
        self.git(root, "add", "sdd/VERSION", check=True)
        self.git(root, "commit", "-qm", "newer", "--no-verify", check=True)
        before = self.snapshot(root)

        payload, _ = self.run_upgrade(root, expect=1)

        self.assertFalse(payload["ok"])
        errors = "\n".join(payload["errors"])
        self.assertIn("9.9.9", errors)
        self.assertIn(__version__, errors)
        self.assertEqual(self.snapshot(root), before)

    def test_reject_uninitialized_target(self):
        target = self.base / "empty"
        target.mkdir()
        payload, _ = self.run_upgrade(target, expect=1)
        self.assertFalse(payload["ok"])
        self.assertIn("sdd init", "\n".join(payload["errors"]))
        self.assertEqual(list(target.iterdir()), [])

    def test_upgrade_adds_new_core_modules(self):
        root = self.make_legacy_repo()
        self.assertFalse((root / "sdd" / "doctor.py").exists())
        self.assertFalse((root / "sdd" / "skills.py").exists())

        self.run_upgrade(root)

        self.assertTrue((root / "sdd" / "doctor.py").is_file())
        self.assertTrue((root / "sdd" / "skills.py").is_file())
        self.assertEqual(verify_core(root), [])

    @unittest.skip("implemented in T-002")
    def test_upgrade_refreshes_hooks(self):
        root = self.make_legacy_repo()
        self.run_upgrade(root)
        for name in ("pre-commit", "commit-msg", "pre-push"):
            expected = (KIT_ROOT / "sdd" / "hooks" / name).read_text(
                encoding="utf-8"
            )
            actual = (root / ".githooks" / name).read_text(encoding="utf-8")
            self.assertEqual(actual, expected, name)
        configured = self.git(root, "config", "--get", "core.hooksPath")
        self.assertEqual(configured.stdout.strip(), ".githooks")

    def test_upgrade_preserves_specs_reports_runtime(self):
        root = self.make_legacy_repo()
        tracked = (
            "docs/specs/SPEC-OLD-001/spec.md",
            "sdd/reports/SPEC-OLD-001/report.md",
            ".sdd/runtime/sessions/s.json",
            "sdd/context/team.md",
        )
        before = {item: (root / item).read_bytes() for item in tracked}

        self.run_upgrade(root)

        for item in tracked:
            self.assertEqual((root / item).read_bytes(), before[item], item)

    def test_upgrade_preserves_config_user_values(self):
        root = self.make_legacy_repo()
        self.run_upgrade(root)
        config = json.loads(
            (root / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        self.assertEqual(config["project"], "legacy-api")
        self.assertEqual(config["test_commands"], ["make test"])
        self.assertEqual(config["commit_msg_mode"], "strict")
        self.assertEqual(config["workflow"], "l2-standard")

    def test_upgrade_merges_nested_defaults(self):
        root = self.make_legacy_repo()
        config_path = root / "sdd" / "config.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["gates"] = {"G0": "human"}
        config["custom_user_key"] = {"keep": "yes"}
        config_path.write_text(
            json.dumps(config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        self.git(root, "add", "sdd/config.json", check=True)
        self.git(root, "commit", "-qm", "custom config", "--no-verify", check=True)

        self.run_upgrade(root)

        merged = json.loads(config_path.read_text(encoding="utf-8"))
        self.assertEqual(merged["gates"]["G0"], "human")
        self.assertIn("G1", merged["gates"])
        self.assertEqual(merged["custom_user_key"], {"keep": "yes"})

    def test_dry_run_changes_nothing(self):
        root = self.make_legacy_repo()
        (root / "app" / "pending.py").write_text("pending\n", encoding="utf-8")
        status_before = self.git(root, "status", "--porcelain").stdout
        before = self.snapshot(root)

        payload, _ = self.run_upgrade(root, "--dry-run")

        self.assertTrue(payload["ok"])
        self.assertTrue(payload["dry_run"])
        paths = {item["path"] for item in payload["actions"]}
        self.assertIn("sdd/doctor.py", paths)
        self.assertEqual(self.git(root, "status", "--porcelain").stdout, status_before)
        self.assertEqual(self.snapshot(root), before)

    def test_upgrade_moves_agents_block_to_top(self):
        root = self.make_legacy_repo()
        self.run_upgrade(root)
        text = (root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(BEGIN_MARKER))
        self.assertIn("legacy line 1", text)
        self.assertLess(text.index(END_MARKER), text.index("legacy line 1"))

    def test_upgrade_does_not_touch_business_files(self):
        root = self.make_legacy_repo()
        business = root / "app" / "main.py"
        before = business.read_bytes()

        self.run_upgrade(root)

        self.assertEqual(business.read_bytes(), before)
        status = self.git(root, "status", "--porcelain").stdout.splitlines()
        allowed = ("sdd/", "AGENTS.md", ".githooks/", ".gitignore", "docs/prd-index.md")
        for line in status:
            path = line[3:].strip()
            self.assertTrue(
                any(path == item or path.startswith(item.rstrip("/") + "/") for item in allowed),
                path,
            )

    @unittest.skip("implemented in T-002")
    def test_upgrade_creates_prd_index_and_gitignore(self):
        root = self.make_legacy_repo()
        self.assertFalse((root / "docs" / "prd-index.md").exists())
        self.assertFalse((root / ".gitignore").exists())

        self.run_upgrade(root)

        self.assertTrue((root / "docs" / "prd-index.md").is_file())
        gitignore = (root / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".sdd/runtime/", gitignore)
        self.assertEqual(gitignore.count(".sdd/runtime/"), 1)

    @unittest.skip("implemented in T-002")
    def test_upgraded_workspace_passes_doctor(self):
        root = self.make_legacy_repo()
        self.run_upgrade(root)
        self.git(root, "add", "-A", check=True)
        self.git(root, "commit", "-qm", "upgrade", "--no-verify", check=True)

        payload = run_doctor(root)

        self.assertTrue(payload["ok"], payload["checks"])
        self.assertEqual(payload["errors"], 0)

    @unittest.skip("implemented in T-003")
    def test_upgrade_refreshes_existing_agent_entry(self):
        root = self.make_legacy_repo()
        (root / ".claude").mkdir()
        self.run_upgrade(root)
        skill = root / ".claude" / "skills" / "sdd" / "SKILL.md"
        command = root / ".claude" / "commands" / "sdd.md"
        self.assertTrue(skill.is_file())
        self.assertTrue(command.is_file())
        self.assertIn(BEGIN_MARKER, skill.read_text(encoding="utf-8"))

    @unittest.skip("implemented in T-003")
    def test_upgrade_installs_env_detected_agent(self):
        root = self.make_legacy_repo()
        self.assertFalse((root / ".codex").exists())
        self.run_upgrade(root, env={"CODEX_THREAD_ID": "test-session"})
        self.assertTrue((root / ".codex" / "skills" / "sdd" / "SKILL.md").is_file())
        self.assertTrue((root / ".codex" / "prompts" / "sdd.md").is_file())

    @unittest.skip("implemented in T-003")
    def test_upgrade_preserves_user_modified_entry(self):
        root = self.make_legacy_repo()
        skill = root / ".claude" / "skills" / "sdd" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        custom = (
            BEGIN_MARKER
            + "\n<!-- sdd-template-sha256: "
            + ("0" * 64)
            + " -->\n# my customized entry\n"
            + END_MARKER
            + "\n"
        )
        skill.write_text(custom, encoding="utf-8")

        payload, _ = self.run_upgrade(root)

        self.assertIn(".claude/skills/sdd/SKILL.md", payload["preserved"])
        self.assertEqual(skill.read_text(encoding="utf-8"), custom)


class UpgradeDocumentationTest(unittest.TestCase):
    @unittest.skip("implemented in T-004")
    def test_upgrade_documented(self):
        readme = (KIT_ROOT / "README.md").read_text(encoding="utf-8")
        guide = (KIT_ROOT / "docs" / "GUIDE.md").read_text(encoding="utf-8")
        for text in (readme, guide):
            self.assertIn("sdd upgrade", text)
            self.assertIn("--dry-run", text)
            self.assertIn("回滚", text)
