import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from sdd import bootstrap as bootstrap_module
from sdd import cli as cli_module
from sdd import skills as skills_module


KIT_ROOT = Path(__file__).resolve().parents[1]


class InitCliTest(unittest.TestCase):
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

    def run_init(self, target, *args, expect=0, env=None):
        process_env = os.environ.copy()
        for name in self.AGENT_ENV_VARS:
            process_env.pop(name, None)
        process_env.setdefault("PYTHONIOENCODING", "utf-8")
        if env:
            process_env.update(env)
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "init",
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
            result.returncode,
            expect,
            msg=f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError:
            payload = {"raw": result.stdout, "stderr": result.stderr}
        return payload, result

    def test_install_creates_workspace_and_passes_verification(self):
        target = self.base / "order api"
        target.mkdir()
        payload, _ = self.run_init(
            target,
            "--project",
            "order-api",
            "--no-hooks",
        )

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["kind"], "init")
        self.assertEqual(payload["mode"], "install")
        self.assertEqual(payload["project"], "order-api")
        self.assertEqual(
            [check["name"] for check in payload["checks"]],
            ["verify-core", "verify-agent"],
        )
        self.assertTrue(all(check["ok"] for check in payload["checks"]))
        self.assertFalse((target / ".sdd").exists())
        self.assertFalse(
            list(target.rglob("state.json")),
            "init must not create SDD state",
        )
        self.assertFalse(
            list(target.rglob("events.jsonl")),
            "init must not create audit events",
        )

        for relative in (
            "sdd/scripts/sdd.py",
            "sdd/config.json",
            "sdd/manifest.json",
            "AGENTS.md",
            ".gitignore",
            "docs/prd-index.md",
            "sdd/context/services",
        ):
            self.assertTrue((target / relative).exists(), relative)

        config = json.loads(
            (target / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        self.assertEqual(config["project"], "order-api")
        self.assertEqual(config["sdd_level"], "L2")
        self.assertTrue(config["require_approver"])
        self.assertTrue(config["require_artifact_hash"])
        self.assertEqual(config["workflow"], "l2-standard")
        self.assertEqual(config["test_commands"], [])
        self.assertEqual(config["commit_msg_mode"], "strict")

        agents = (target / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("<!-- SDD:MANAGED:START -->", agents)
        self.assertIn("<!-- SDD:MANAGED:END -->", agents)
        gitignore = (target / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".sdd/runtime/", gitignore)
        self.assertIn(".sdd-allocations.json", gitignore)
        manifest = json.loads(
            (target / "sdd" / "manifest.json").read_text(encoding="utf-8")
        )
        self.assertIn("sdd/bootstrap.py", manifest["files"])

    def test_detects_test_command_when_flag_is_omitted(self):
        target = self.base / "detected"
        target.mkdir()
        (target / "pyproject.toml").write_text(
            "[project]\n"
            "name = 'detected'\n"
            "\n"
            "[tool.pytest.ini_options]\n"
            "addopts = '-q'\n",
            encoding="utf-8",
        )

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertEqual(
            payload["notices"],
            ["探测到 python -m pytest -q，可用 --test-command 覆盖"],
        )
        config = json.loads(
            (target / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        self.assertEqual(config["test_commands"], ["python -m pytest -q"])

    def test_commit_msg_mode_flag_is_written_and_idempotent(self):
        target = self.base / "commit-mode"
        target.mkdir()

        first, _ = self.run_init(
            target,
            "--no-hooks",
            "--commit-msg-mode",
            "loose",
        )

        self.assertTrue(first["ok"])
        config = json.loads(
            (target / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        self.assertEqual(config["commit_msg_mode"], "loose")

        second, _ = self.run_init(
            target,
            "--no-hooks",
            "--commit-msg-mode",
            "loose",
        )

        self.assertTrue(second["ok"])
        config = json.loads(
            (target / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        self.assertEqual(config["commit_msg_mode"], "loose")
        self.assertNotIn(
            "write-config",
            [action["action"] for action in second["actions"]],
        )

    def test_warns_when_test_command_cannot_be_detected(self):
        target = self.base / "no-tests"
        target.mkdir()

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["notices"], [])
        self.assertTrue(
            any(
                "未探测到测试命令" in item
                for item in payload["warnings"]
            )
        )
        config = json.loads(
            (target / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        self.assertEqual(config["test_commands"], [])

    def test_init_warning_lists_scan_scope_and_options(self):
        target = self.base / "warning-details"
        target.mkdir()

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        warning = next(
            item
            for item in payload["warnings"]
            if "未探测到测试命令" in item
        )
        self.assertIn("当前目录没有可识别的测试文件", warning)
        self.assertIn("config.test_globs", warning)
        self.assertIn("tests/**/*", warning)
        self.assertIn("补充测试", warning)
        self.assertIn(
            'sdd init --test-command "python -m unittest discover -s tests -v"',
            warning,
        )

    def test_init_installs_claude_skill_and_slash_command(self):
        target = self.base / "claude-repo"
        (target / ".claude").mkdir(parents=True)

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        skill = target / ".claude" / "skills" / "sdd" / "SKILL.md"
        command = target / ".claude" / "commands" / "sdd.md"
        self.assertTrue(skill.is_file())
        self.assertTrue(command.is_file())
        text = skill.read_text(encoding="utf-8")
        for expected in (
            "新增功能",
            "修复 bug",
            "重构",
            "某项改动该怎么做",
            "python -m sdd resume --json",
            "next.action",
            "l2-standard",
            "l2-hotfix",
            "l2-strict",
            "l2-refactor",
            "显式指定",
            "不追问",
        ):
            self.assertIn(expected, text)
        self.assertIn(
            {"action": "install-skill", "path": ".claude/skills/sdd/SKILL.md"},
            payload["actions"],
        )
        self.assertIn(
            {"action": "install-command", "path": ".claude/commands/sdd.md"},
            payload["actions"],
        )
        self.assertIn("$ARGUMENTS", command.read_text(encoding="utf-8"))

    def test_init_generates_entry_points_for_each_detected_agent(self):
        target = self.base / "multi-agent"
        for name in (".claude", ".agents", ".codex", ".cursor"):
            (target / name).mkdir(parents=True)

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        for relative in (
            ".claude/skills/sdd/SKILL.md",
            ".claude/commands/sdd.md",
            ".agents/skills/sdd/SKILL.md",
            ".agents/commands/sdd.md",
            ".codex/skills/sdd/SKILL.md",
            ".codex/prompts/sdd.md",
            ".cursor/rules/sdd.mdc",
            ".cursor/commands/sdd.md",
        ):
            self.assertTrue((target / relative).is_file(), relative)
        self.assertIn(
            "某项改动该怎么做",
            (target / ".cursor" / "rules" / "sdd.mdc").read_text(
                encoding="utf-8"
            ),
        )

    def test_init_only_touches_detected_agents(self):
        target = self.base / "cursor-only"
        (target / ".cursor").mkdir(parents=True)

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertTrue((target / ".cursor" / "rules" / "sdd.mdc").is_file())
        self.assertFalse((target / ".claude").exists())
        self.assertFalse((target / ".codex").exists())

    def test_explicit_agents_installs_codex_without_directory(self):
        target = self.base / "explicit-codex"
        target.mkdir()

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", "codex"
        )

        self.assertTrue(payload["ok"])
        self.assertTrue(
            (target / ".codex" / "skills" / "sdd" / "SKILL.md").is_file()
        )
        self.assertTrue(
            (target / ".codex" / "prompts" / "sdd.md").is_file()
        )

    def test_explicit_agents_accepts_multiple_names_and_dedupes(self):
        target = self.base / "explicit-multi"
        target.mkdir()

        payload, _ = self.run_init(
            target,
            "--no-hooks",
            "--agents",
            "claude, codex, codex",
        )

        self.assertTrue(payload["ok"])
        install_paths = [
            action["path"]
            for action in payload["actions"]
            if action["action"].startswith("install-")
        ]
        self.assertEqual(len(install_paths), len(set(install_paths)))
        self.assertTrue(
            (target / ".claude" / "skills" / "sdd" / "SKILL.md").is_file()
        )
        self.assertTrue(
            (target / ".codex" / "prompts" / "sdd.md").is_file()
        )

    def test_explicit_agents_does_not_touch_unlisted_existing_agent(self):
        target = self.base / "explicit-unlisted"
        (target / ".claude").mkdir(parents=True)

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", "codex"
        )

        self.assertTrue(payload["ok"])
        self.assertFalse((target / ".claude" / "skills").exists())
        self.assertFalse((target / ".claude" / "commands").exists())
        self.assertTrue(
            (target / ".codex" / "skills" / "sdd" / "SKILL.md").is_file()
        )

    def test_no_agent_env_prints_actionable_notice(self):
        target = self.base / "no-agent-env"
        target.mkdir()

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        warning = "\n".join(payload["warnings"])
        self.assertIn("未检测到 agent 目录", warning)
        self.assertIn("未安装 /sdd", warning)
        self.assertIn("--agents", warning)
        for name in (".claude", ".agents", ".codex", ".cursor"):
            self.assertFalse((target / name).exists(), name)

    def test_unknown_agent_errors_with_choices(self):
        target = self.base / "unknown-agent"
        target.mkdir()

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", "unknown", expect=1
        )

        error = "\n".join(payload["errors"])
        self.assertIn("unknown", error)
        self.assertIn("claude, agents, codex, cursor", error)

    def test_empty_agent_list_errors(self):
        target = self.base / "empty-agents"
        target.mkdir()

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", "", expect=1
        )

        error = "\n".join(payload["errors"])
        self.assertIn("不能为空", error)
        self.assertIn("claude, agents, codex, cursor", error)

    def test_agent_names_are_normalized(self):
        target = self.base / "normalized-agents"
        target.mkdir()

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", " Codex , .CLAUDE "
        )

        self.assertTrue(payload["ok"])
        self.assertTrue(
            (target / ".codex" / "skills" / "sdd" / "SKILL.md").is_file()
        )
        self.assertTrue(
            (target / ".claude" / "skills" / "sdd" / "SKILL.md").is_file()
        )

    def test_invalid_agents_write_nothing(self):
        target = self.base / "invalid-agents"
        target.mkdir()
        before = sorted(target.iterdir())

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", "bad", expect=1
        )

        self.assertFalse(payload["ok"])
        self.assertEqual(sorted(target.iterdir()), before)

    def test_explicit_agents_second_init_is_idempotent(self):
        target = self.base / "explicit-idempotent"
        target.mkdir()
        self.run_init(target, "--no-hooks", "--agents", "codex")
        skill = target / ".codex" / "skills" / "sdd" / "SKILL.md"
        command = target / ".codex" / "prompts" / "sdd.md"
        before = (skill.read_bytes(), command.read_bytes())

        payload, _ = self.run_init(
            target, "--no-hooks", "--agents", "codex"
        )

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["actions"], [])
        self.assertEqual((skill.read_bytes(), command.read_bytes()), before)

    def test_no_skill_skips_entry_points(self):
        target = self.base / "no-skill"
        (target / ".claude").mkdir(parents=True)

        payload, _ = self.run_init(
            target, "--no-hooks", "--no-skill"
        )

        self.assertTrue(payload["ok"])
        self.assertFalse((target / ".claude" / "skills").exists())
        self.assertFalse((target / ".claude" / "commands").exists())
        self.assertTrue(
            any("--no-skill" in item for item in payload["warnings"])
        )

    def test_second_init_keeps_user_edits_outside_managed_block(self):
        target = self.base / "skill-edits"
        (target / ".claude").mkdir(parents=True)
        self.run_init(target, "--no-hooks")
        skill = target / ".claude" / "skills" / "sdd" / "SKILL.md"
        skill.write_text(
            skill.read_text(encoding="utf-8")
            + "\n## 团队补充\n\n保留这段用户内容。\n",
            encoding="utf-8",
        )

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["actions"], [])
        text = skill.read_text(encoding="utf-8")
        self.assertIn("保留这段用户内容。", text)
        self.assertEqual(text.count("<!-- SDD:MANAGED:START -->"), 1)
        self.assertEqual(text.count("<!-- SDD:MANAGED:END -->"), 1)

    def test_init_preserves_unmarked_user_skill(self):
        target = self.base / "custom-skill"
        skill = target / ".claude" / "skills" / "sdd" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# 我自己的 skill\n", encoding="utf-8")

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertEqual(
            skill.read_text(encoding="utf-8"), "# 我自己的 skill\n"
        )
        self.assertIn(".claude/skills/sdd/SKILL.md", payload["preserved"])

    def test_second_init_keeps_user_edit_inside_managed_block(self):
        target = self.base / "skill-body-edits"
        (target / ".claude").mkdir(parents=True)
        self.run_init(target, "--no-hooks")
        skill = target / ".claude" / "skills" / "sdd" / "SKILL.md"
        edited = skill.read_text(encoding="utf-8").replace(
            "先恢复当前工作",
            "用户改过的标题",
        )
        skill.write_text(edited, encoding="utf-8")

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["actions"], [])
        self.assertIn("用户改过的标题", skill.read_text(encoding="utf-8"))
        self.assertIn(".claude/skills/sdd/SKILL.md", payload["preserved"])

    def test_dry_run_plans_skill_without_writing(self):
        target = self.base / "dry-skill"
        (target / ".claude").mkdir(parents=True)

        payload, _ = self.run_init(target, "--dry-run")

        self.assertTrue(payload["ok"])
        self.assertIn(
            {"action": "install-skill", "path": ".claude/skills/sdd/SKILL.md"},
            payload["actions"],
        )
        self.assertFalse((target / ".claude" / "skills").exists())

    def test_second_run_is_repair_and_keeps_files_unchanged(self):
        target = self.base / "demo"
        target.mkdir()
        self.run_init(target, "--no-hooks")
        tracked = (
            "AGENTS.md",
            "sdd/config.json",
            "sdd/manifest.json",
            ".gitignore",
            "docs/prd-index.md",
        )
        before = {
            item: (target / item).read_bytes()
            for item in tracked
        }

        payload, _ = self.run_init(target, "--no-hooks")

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["mode"], "repair")
        self.assertEqual(payload["actions"], [])
        for item in tracked:
            self.assertEqual((target / item).read_bytes(), before[item], item)

    def test_second_run_in_a_git_repo_has_no_actions(self):
        target = self.base / "git-demo"
        target.mkdir()
        subprocess.run(
            ["git", "init", "-q"],
            cwd=target,
            check=True,
        )
        self.run_init(target)
        payload, _ = self.run_init(target)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["mode"], "repair")
        self.assertEqual(payload["actions"], [])

    def test_force_refreshes_core_and_preserves_user_files(self):
        target = self.base / "legacy"
        target.mkdir()
        self.run_init(
            target,
            "--project",
            "legacy-api",
            "--test-command",
            "make test",
        )

        spec = target / "docs" / "specs" / "SPEC-ORDER-001" / "spec.md"
        spec.parent.mkdir(parents=True)
        spec.write_text("# keep me\n", encoding="utf-8")
        service = target / "sdd" / "context" / "services" / "order.yaml"
        service.write_text("name: order\n", encoding="utf-8")
        context_readme = target / "sdd" / "context" / "README.md"
        context_readme.write_text("# team context\n", encoding="utf-8")
        config_path = target / "sdd" / "config.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["gate_overrides"] = {"G2": "human"}
        config_path.write_text(
            json.dumps(config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        core = target / "sdd" / "agents.py"
        core.write_text(
            core.read_text(encoding="utf-8") + "\n# local drift\n",
            encoding="utf-8",
        )
        hook = target / ".githooks" / "pre-commit"
        hook.write_text("#!/bin/sh\n# local hook\n", encoding="utf-8")

        payload, _ = self.run_init(target, "--force")

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["mode"], "repair")
        self.assertIn("sdd/config.json", payload["preserved"])
        self.assertIn("sdd/context", payload["preserved"])
        self.assertEqual(spec.read_text(encoding="utf-8"), "# keep me\n")
        self.assertEqual(service.read_text(encoding="utf-8"), "name: order\n")
        self.assertEqual(
            context_readme.read_text(encoding="utf-8"), "# team context\n"
        )
        config = json.loads(config_path.read_text(encoding="utf-8"))
        self.assertEqual(config["project"], "legacy-api")
        self.assertEqual(config["test_commands"], ["make test"])
        self.assertEqual(config["gate_overrides"], {"G2": "human"})
        self.assertNotIn(
            "local drift", core.read_text(encoding="utf-8")
        )
        self.assertEqual(
            hook.read_text(encoding="utf-8"), "#!/bin/sh\n# local hook\n"
        )

    def test_dry_run_writes_nothing(self):
        target = self.base / "dry"
        target.mkdir()
        payload, _ = self.run_init(target, "--dry-run")

        self.assertTrue(payload["ok"])
        self.assertTrue(payload["dry_run"])
        self.assertTrue(payload["actions"])
        self.assertEqual(list(target.iterdir()), [])

    def test_rejects_target_inside_the_kit_source(self):
        for target in (KIT_ROOT, KIT_ROOT / "docs"):
            payload, _ = self.run_init(target, expect=1)
            self.assertFalse(payload["ok"])
            self.assertIn(
                "sdd-kit source repository",
                "\n".join(payload["errors"]),
            )
            self.assertIn("--target", payload["next"]["command"])

    def test_half_initialized_workspace_requires_force(self):
        target = self.base / "half"
        (target / "sdd" / "context").mkdir(parents=True)
        payload, _ = self.run_init(target, "--no-hooks", expect=1)
        self.assertFalse(payload["ok"])
        self.assertIn("--force", payload["next"]["command"])

        payload, _ = self.run_init(target, "--force", "--no-hooks")
        self.assertTrue(payload["ok"])
        self.assertTrue((target / "sdd" / "config.json").is_file())
        self.assertTrue((target / "sdd" / "manifest.json").is_file())

    def test_ci_and_hooks_install_and_existing_files_are_kept(self):
        target = self.base / "pipeline"
        target.mkdir()
        payload, _ = self.run_init(target, "--ci", "github")
        self.assertTrue(payload["ok"])
        github = target / ".github" / "workflows" / "sdd.yml"
        self.assertTrue(github.is_file())
        self.assertTrue((target / ".githooks" / "pre-commit").is_file())
        self.assertTrue((target / ".githooks" / "commit-msg").is_file())
        self.assertTrue((target / ".githooks" / "pre-push").is_file())

        github.write_text("# custom workflow\n", encoding="utf-8")
        payload, _ = self.run_init(target, "--ci", "github")
        self.assertTrue(payload["ok"])
        self.assertEqual(
            github.read_text(encoding="utf-8"), "# custom workflow\n"
        )
        self.assertIn(
            ".github/workflows/sdd.yml", payload["preserved"]
        )

        payload, _ = self.run_init(target, "--ci", "gitlab")
        self.assertTrue(payload["ok"])
        self.assertTrue((target / ".gitlab-ci.yml").is_file())

    def test_no_hooks_skips_pre_push_install(self):
        target = self.base / "nohooks"
        target.mkdir()
        payload, _ = self.run_init(target, "--no-hooks")
        self.assertTrue(payload["ok"])
        self.assertFalse((target / ".githooks" / "pre-push").exists())

    def test_no_agent_skips_agents_and_verify_agent(self):
        target = self.base / "agentless"
        target.mkdir()
        payload, _ = self.run_init(
            target, "--no-agent", "--no-hooks"
        )
        self.assertTrue(payload["ok"])
        self.assertFalse((target / "AGENTS.md").exists())
        checks = {check["name"]: check for check in payload["checks"]}
        self.assertTrue(checks["verify-core"]["ok"])
        self.assertTrue(checks["verify-agent"]["skipped"])

    def test_invalid_target_returns_stable_json_error(self):
        target = self.base / "missing"
        payload, _ = self.run_init(target, expect=1)
        for key in (
            "ok",
            "kind",
            "mode",
            "target",
            "project",
            "actions",
            "warnings",
            "next",
            "errors",
        ):
            self.assertIn(key, payload)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["kind"], "init")
        self.assertTrue(payload["errors"])

    def test_bootstrap_shim_prints_deprecation_and_delegates(self):
        target = self.base / "shim"
        target.mkdir()
        env = os.environ.copy()
        env.setdefault("PYTHONIOENCODING", "utf-8")
        result = subprocess.run(
            [
                sys.executable,
                str(KIT_ROOT / "bootstrap.py"),
                "--target",
                str(target),
                "--no-hooks",
                "--json",
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("deprecated", result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertTrue((target / "sdd" / "config.json").is_file())


class AgentDetectionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_codex_env_detected(self):
        with mock.patch.dict(
            os.environ, {"CODEX_THREAD_ID": "thread"}, clear=True
        ):
            result = skills_module.install_skills(self.base, apply=True)

        self.assertEqual(result["agents"], [".codex"])
        self.assertTrue(
            (self.base / ".codex" / "skills" / "sdd" / "SKILL.md").is_file()
        )

    def test_claude_env_detected(self):
        with mock.patch.dict(
            os.environ, {"CLAUDE_CODE_SESSION_ID": "session"}, clear=True
        ):
            result = skills_module.install_skills(self.base, apply=True)

        self.assertEqual(result["agents"], [".claude"])
        self.assertTrue(
            (self.base / ".claude" / "commands" / "sdd.md").is_file()
        )

    def test_cursor_env_detected(self):
        with mock.patch.dict(
            os.environ, {"CURSOR_CONVERSATION_ID": "conversation"}, clear=True
        ):
            result = skills_module.install_skills(self.base, apply=True)

        self.assertEqual(result["agents"], [".cursor"])
        self.assertTrue(
            (self.base / ".cursor" / "rules" / "sdd.mdc").is_file()
        )

    def test_multiple_env_signals_detected(self):
        with mock.patch.dict(
            os.environ,
            {"CODEX_THREAD_ID": "thread", "CURSOR_TRACE_ID": "trace"},
            clear=True,
        ):
            result = skills_module.install_skills(self.base, apply=True)

        self.assertEqual(result["agents"], [".codex", ".cursor"])
        self.assertTrue(
            (self.base / ".codex" / "skills" / "sdd" / "SKILL.md").is_file()
        )
        self.assertTrue(
            (self.base / ".cursor" / "commands" / "sdd.md").is_file()
        )


class VersionConsistencyTest(unittest.TestCase):
    def test_pyproject_version_matches_kit_version(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        pyproject = tomllib.loads(
            (KIT_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        )
        self.assertEqual(pyproject["project"]["version"], version)
        self.assertIn(
            f'__version__ = "{version}"',
            (KIT_ROOT / "sdd" / "__init__.py").read_text(encoding="utf-8"),
        )
        self.assertIn(
            f'VERSION = "{version}"',
            (KIT_ROOT / "sdd" / "scripts" / "sdd.py").read_text(
                encoding="utf-8"
            ),
        )


class InitVerificationFailureTest(unittest.TestCase):
    def test_verify_failure_is_reported_and_fails_the_payload(self):
        with tempfile.TemporaryDirectory() as temp:
            args = SimpleNamespace(
                target=temp,
                project="demo",
                test_command=[],
                ci="none",
                no_hooks=True,
                no_agent=False,
                force=False,
                dry_run=False,
                source=str(KIT_ROOT),
                json=True,
            )
            with mock.patch(
                "sdd.bootstrap.verify_core",
                return_value=["broken core"],
            ):
                payload = bootstrap_module.init_repository(args)
        self.assertFalse(payload["ok"])
        self.assertIn("verify-core: broken core", payload["errors"])
        checks = {check["name"]: check for check in payload["checks"]}
        self.assertFalse(checks["verify-core"]["ok"])

    def test_init_failure_returns_a_nonzero_cli_exit_code(self):
        payload = {
            "ok": False,
            "kind": "init",
            "mode": "install",
            "target": ".",
            "project": None,
            "actions": [],
            "warnings": [],
            "preserved": [],
            "checks": [],
            "errors": ["verify-core: broken"],
            "dry_run": False,
            "next": None,
        }
        with mock.patch("sdd.cli.run_init", return_value=payload):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli_module.main(
                    ["init", "--target", ".", "--json"]
                )
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(output.getvalue())["ok"])


if __name__ == "__main__":
    unittest.main()
