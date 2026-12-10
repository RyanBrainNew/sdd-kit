import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from sdd.testing import ac

try:
    from test_sdd import DESIGN_TEXT, SPEC_TEXT, TASKS_TEXT, valid_v2_profile
except ImportError:  # pragma: no cover
    try:
        from tests.test_sdd import (
            DESIGN_TEXT,
            SPEC_TEXT,
            TASKS_TEXT,
            valid_v2_profile,
        )
    except ImportError:
        SPEC_TEXT = DESIGN_TEXT = TASKS_TEXT = ""
        valid_v2_profile = None


KIT_ROOT = Path(__file__).resolve().parents[1]


class CliTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(KIT_ROOT / "sdd", self.root / "sdd")
        shutil.copyfile(KIT_ROOT / "AGENTS.md", self.root / "AGENTS.md")
        (self.root / "docs").mkdir()
        (self.root / "tests").mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=False)

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args, session="session-a", expect=0):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "--root",
                str(self.root),
                "--session-key",
                session,
                *args,
                "--json",
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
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
        return payload

    def run_cli_raw(self, *args, session="session-a", expect=0):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "--root",
                str(self.root),
                "--session-key",
                session,
                *args,
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(
            result.returncode,
            expect,
            msg=f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )
        return result

    def start(self, work_item, title, session="session-a", domain="ORDER"):
        return self.run_cli(
            "start-work",
            "--work-item",
            work_item,
            "--title",
            title,
            "--domain",
            domain,
            session=session,
        )

    def write_artifact(self, spec, name, text):
        path = self.root / "docs" / "specs" / spec / name
        path.write_text(text.replace("SPEC-ORDER-001", spec), encoding="utf-8")

    def prepare_design_ready(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        self.write_artifact(spec, "spec.md", SPEC_TEXT)
        self.run_cli(
            "submit",
            "--spec",
            spec,
            "--artifact",
            "spec.md",
            "--file",
            str(self.root / "docs" / "specs" / spec / "spec.md"),
        )
        self.run_cli(
            "approve", "--spec", spec, "--human", "--evidence", "需求已确认"
        )
        self.write_artifact(spec, "design.md", DESIGN_TEXT)
        self.run_cli(
            "submit",
            "--spec",
            spec,
            "--artifact",
            "design.md",
            "--file",
            str(self.root / "docs" / "specs" / spec / "design.md"),
        )
        return spec

    def prepare_tasks_ready(self):
        spec = self.prepare_design_ready()
        self.write_artifact(spec, "tasks.md", TASKS_TEXT)
        tasks = self.run_cli(
            "submit",
            "--spec",
            spec,
            "--artifact",
            "tasks.md",
            "--file",
            str(self.root / "docs" / "specs" / spec / "tasks.md"),
        )
        self.assertEqual(tasks["next"]["action"], "implement_task")
        return spec

    def assert_envelope(self, payload, *, ok, spec, state, next_action=None):
        for key in ("ok", "spec", "state", "errors", "next"):
            self.assertIn(key, payload)
        self.assertIsInstance(payload["ok"], bool)
        self.assertEqual(payload["ok"], ok)
        if spec is None:
            self.assertIsNone(payload["spec"])
        else:
            self.assertEqual(payload["spec"], spec)
        if state is None:
            self.assertIsNone(payload["state"])
        else:
            self.assertEqual(payload["state"], state)
        self.assertIsInstance(payload["errors"], list)
        self.assertIsInstance(payload["next"], dict)
        if next_action is not None:
            self.assertEqual(payload["next"].get("action"), next_action)

    def test_verify_command_is_exposed(self):
        result = subprocess.run(
            [sys.executable, "-m", "sdd", "--help"],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("verify", result.stdout)

    def test_check_without_json_reports_pass_and_failure(self):
        passed = self.run_cli_raw("check", "--all", "--stage", "ci")
        self.assertIn("[sdd] check passed (stage=ci)", passed.stdout)
        self.assertNotIn("Spec:   -", passed.stdout)

        started = self.start("srdcloud-553377", "订单取消")
        failed = self.run_cli_raw(
            "check", "--spec", started["spec_id"], "--stage", "spec", expect=1
        )
        self.assertIn("[sdd] check failed (stage=spec)", failed.stdout)
        self.assertRegex(failed.stdout, r"(?m)^- ")

    def test_start_command_is_available_and_marks_task_in_progress(self):
        help_result = subprocess.run(
            [sys.executable, "-m", "sdd", "--help"],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("start", help_result.stdout)
        self.assertIn(
            "python -m sdd start --task T-xxx",
            (KIT_ROOT / "sdd" / "prompts" / "task.md").read_text(encoding="utf-8"),
        )

        spec = self.prepare_tasks_ready()
        started = self.run_cli("start", "--spec", spec, "--task", "T-001")
        self.assert_envelope(
            started,
            ok=True,
            spec=spec,
            state="IMPLEMENTING",
            next_action="implement_task",
        )
        board = self.run_cli("board")
        item = next(item for item in board["specs"] if item["spec"] == spec)
        self.assertEqual(item["tasks"][0]["status"], "In Progress")

    def test_resume_empty_repo_returns_next_create_spec_envelope(self):
        payload = self.run_cli("resume")
        self.assert_envelope(
            payload,
            ok=True,
            spec=None,
            state=None,
            next_action="create_spec",
        )
        self.assertEqual(payload["action"], "create_spec")

        failed = self.run_cli(
            "resume", "--spec", "SPEC-ORDER-999", expect=2
        )
        self.assert_envelope(
            failed,
            ok=False,
            spec="SPEC-ORDER-999",
            state=None,
        )
        self.assertTrue(failed["errors"])

    def test_approve_envelope_success_and_failure(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        failed = self.run_cli(
            "approve",
            "--spec",
            spec,
            "--human",
            "--evidence",
            "需求已确认",
            expect=2,
        )
        self.assert_envelope(
            failed, ok=False, spec=spec, state="DRAFT", next_action="write_spec"
        )
        self.assertTrue(failed["errors"])

        self.write_artifact(spec, "spec.md", SPEC_TEXT)
        requested = self.run_cli("approve", "--spec", spec, "--request")
        self.assert_envelope(
            requested, ok=True, spec=spec, state="DRAFT", next_action="write_spec"
        )
        self.assertIn("instruction", requested)

        approved = self.run_cli(
            "approve", "--spec", spec, "--human", "--evidence", "需求已确认"
        )
        self.assert_envelope(
            approved,
            ok=True,
            spec=spec,
            state="SPEC_READY",
            next_action="write_design",
        )

    def test_submit_task_envelope_success_and_failure(self):
        spec = self.prepare_tasks_ready()
        failed = self.run_cli(
            "submit-task",
            "--spec",
            spec,
            "--task",
            "T-999",
            "--evidence",
            "not run",
            expect=1,
        )
        self.assert_envelope(
            failed,
            ok=False,
            spec=spec,
            state="IMPLEMENTING",
            next_action="implement_task",
        )
        self.assertTrue(failed["errors"])

        (self.root / "tests" / "test_status.py").write_text(
            "import unittest\n\n"
            "class StatusTest(unittest.TestCase):\n"
            "    def test_cancel_pending_order(self):\n"
            "        # [AC-001-1]\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        submitted = self.run_cli(
            "submit-task",
            "--spec",
            spec,
            "--task",
            "T-001",
            "--evidence",
            "python -m unittest tests.test_status: 1 passed",
            "--commit",
            "abc1234",
        )
        self.assert_envelope(
            submitted,
            ok=True,
            spec=spec,
            state="VERIFYING",
            next_action="run_verification",
        )
        self.assertTrue(submitted["completed"])

    def test_complete_envelope_success_and_failure(self):
        spec = self.prepare_design_ready()
        self.write_artifact(spec, "tasks.md", TASKS_TEXT)
        completed = self.run_cli(
            "complete", "--spec", spec, "--evidence", "tasks 完成"
        )
        self.assert_envelope(
            completed,
            ok=True,
            spec=spec,
            state="TASKS_READY",
            next_action="start_implementation",
        )

        draft = self.start("srdcloud-553378", "订单改址")
        draft_spec = draft["spec_id"]
        failed = self.run_cli(
            "complete", "--spec", draft_spec, "--evidence", "提前完成", expect=2
        )
        self.assert_envelope(
            failed,
            ok=False,
            spec=draft_spec,
            state="DRAFT",
            next_action="write_spec",
        )
        self.assertTrue(failed["errors"])

    def test_start_work_binds_session_and_resume_restores_it(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        self.assertEqual(started["work_order"]["next"]["action"], "write_spec")
        self.assertEqual(started["work_order"]["next"]["kind"], "artifact")
        self.assertEqual(started["work_order"]["next"]["step_id"], f"{spec}:spec")
        self.assertEqual(
            started["work_order"]["next"]["prompt_file"],
            "sdd/prompts/spec.md",
        )
        pointer = self.root / ".sdd" / "runtime" / "sessions"
        self.assertTrue(any(pointer.iterdir()))

        resumed = self.run_cli("resume")
        self.assertEqual(resumed["spec"], spec)
        self.assertEqual(resumed["next"]["action"], "write_spec")

    def test_start_work_requires_submit_to_sync_feat_mapping(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        done_when = started["work_order"]["next"]["done_when"]
        self.assertIn("sdd submit", done_when)
        self.assertIn("sdd index", done_when)

        self.write_artifact(spec, "spec.md", SPEC_TEXT)
        submitted = self.run_cli(
            "submit",
            "--spec",
            spec,
            "--artifact",
            "spec.md",
            "--file",
            str(self.root / "docs" / "specs" / spec / "spec.md"),
        )
        self.assertTrue(submitted["ok"], submitted)

        index = (self.root / "docs" / "prd-index.md").read_text(encoding="utf-8")
        self.assertIn("## FEAT 映射", index)
        self.assertIn(
            f"| FEAT-001 | srdcloud-553377 | {spec} | FR-001 | AC-001-1 |",
            index,
        )

    def test_start_work_accepts_workflow(self):
        started = self.run_cli(
            "start-work",
            "--work-item",
            "srdcloud-553379",
            "--title",
            "紧急修复",
            "--domain",
            "ORDER",
            "--workflow",
            "l2-hotfix",
            "--risk",
            "medium",
        )
        spec = started["spec_id"]
        status = self.run_cli("status", "--spec", spec)
        self.assertEqual(
            status["state"]["workflow"]["name"],
            "l2-hotfix",
        )
        self.assertEqual(
            status["next"]["workflow"]["version"],
            1,
        )
        snapshot = json.loads(
            (
                self.root
                / "docs"
                / "specs"
                / spec
                / "workflow.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(snapshot["name"], "l2-hotfix")

    def test_start_work_default_is_slim_and_full_adds_scoped_context(self):
        started = self.start("srdcloud-553381", "订单取消精简输出")
        spec = started["spec_id"]
        self.assertEqual(started["state"], "DRAFT")
        self.assertEqual(started["work_order"]["next"]["action"], "write_spec")
        self.assertEqual(
            started["prompt_file"], "sdd/prompts/spec.md"
        )
        self.assertNotIn("context", started)
        self.assertNotIn("context", started["work_order"])

        full = self.run_cli(
            "start-work",
            "--work-item",
            "srdcloud-553382",
            "--title",
            "订单取消完整输出",
            "--domain",
            "ORDER",
            "--full",
        )
        full_spec = full["spec_id"]
        context = full["work_order"]["context"]
        self.assertTrue(context["filtered"])
        paths = {item["path"] for item in context["files"]}
        self.assertIn(f"docs/specs/{full_spec}/context.md", paths)
        self.assertFalse(
            any(path.startswith("sdd/context/") for path in paths)
        )

    def test_status_output_is_utf8_without_env_override(self):
        started = self.start("srdcloud-553383", "订单取消编码")
        env = os.environ.copy()
        env.pop("PYTHONIOENCODING", None)
        env["PYTHONUTF8"] = "0"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "--root",
                str(self.root),
                "status",
                "--spec",
                started["spec_id"],
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout.decode("utf-8")
        self.assertIn("订单取消编码", text)

    def test_start_work_rejects_unknown_workflow_and_lists_presets(self):
        result = self.run_cli(
            "start-work",
            "--work-item",
            "srdcloud-553380",
            "--title",
            "未知工作流",
            "--domain",
            "ORDER",
            "--workflow",
            "l2-unknown",
            expect=2,
        )
        self.assertFalse(result["ok"])
        errors = "\n".join(result["errors"])
        self.assertIn("l2-unknown", errors)
        for preset in (
            "l2-standard",
            "l2-hotfix",
            "l2-strict",
            "l2-refactor",
        ):
            self.assertIn(preset, errors)

    def test_two_sessions_keep_independent_current_specs(self):
        first = self.start("srdcloud-553377", "订单取消", session="session-a")
        second = self.start("srdcloud-553378", "订单改址", session="session-b")
        self.assertNotEqual(first["spec_id"], second["spec_id"])

        self.assertEqual(self.run_cli("resume", session="session-a")["spec"], first["spec_id"])
        self.assertEqual(self.run_cli("resume", session="session-b")["spec"], second["spec_id"])

    def test_branch_name_is_used_when_session_pointer_is_missing(self):
        first = self.start("srdcloud-553377", "订单取消", session="session-a")
        second = self.start("srdcloud-553378", "订单改址", session="session-b")
        self.assertNotEqual(first["spec_id"], second["spec_id"])
        subprocess.run(
            ["git", "checkout", "-q", "-b", f"feature/{second['spec_id']}-address"],
            cwd=self.root,
            check=True,
        )
        session_file = next((self.root / ".sdd" / "runtime" / "sessions").iterdir())
        session_file.unlink()
        resumed = self.run_cli("resume", session="session-c")
        self.assertEqual(resumed["spec"], second["spec_id"])

    def test_approve_is_rejected_without_human_flag(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        self.write_artifact(spec, "spec.md", SPEC_TEXT)
        rejected = self.run_cli(
            "approve",
            "--spec",
            spec,
            "--evidence",
            "需求已确认",
            expect=2,
        )
        self.assertFalse(rejected["ok"])
        state = self.run_cli("status", "--spec", spec)["state"]["state"]
        self.assertEqual(state, "DRAFT")

        approved = self.run_cli(
            "approve",
            "--spec",
            spec,
            "--human",
            "--evidence",
            "需求已确认",
        )
        self.assertTrue(approved["ok"])
        self.assertEqual(approved["next"]["state"], "SPEC_READY")

    def test_submit_wrong_stage_is_rejected(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        result = self.run_cli(
            "submit",
            "--spec",
            spec,
            "--artifact",
            "design.md",
            "--content",
            "# design",
            expect=1,
        )
        self.assertFalse(result["ok"])
        self.assertIn("write_spec", result["errors"][0])

    def test_check_all_with_no_specs_is_ok(self):
        result = self.run_cli("check", "--all", "--stage", "ci", "--check-git")
        self.assertTrue(result["ok"])
        self.assertEqual(result["specs"], [])

    def test_full_cli_loop_reaches_pr_ready(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        self.write_artifact(spec, "spec.md", SPEC_TEXT)
        submitted = self.run_cli(
            "submit", "--spec", spec, "--artifact", "spec.md",
            "--file", str(self.root / "docs" / "specs" / spec / "spec.md"),
        )
        self.assertTrue(submitted["awaiting_human_approval"])

        self.run_cli(
            "approve", "--spec", spec, "--human", "--evidence", "需求已确认"
        )
        self.write_artifact(spec, "design.md", DESIGN_TEXT)
        design = self.run_cli(
            "submit", "--spec", spec, "--artifact", "design.md",
            "--file", str(self.root / "docs" / "specs" / spec / "design.md"),
        )
        self.assertEqual(design["next"]["action"], "write_tasks")
        self.assertIn("git add", design["git_add_command"])
        self.assertTrue(
            any(
                f"sdd/reports/{spec}/gate2-report.md" == path
                for path in design["git_add"]
            ),
            design["git_add"],
        )

        self.write_artifact(spec, "tasks.md", TASKS_TEXT)
        tasks = self.run_cli(
            "submit", "--spec", spec, "--artifact", "tasks.md",
            "--file", str(self.root / "docs" / "specs" / spec / "tasks.md"),
        )
        self.assertEqual(tasks["next"]["action"], "implement_task")
        board = self.run_cli("board")
        self.assertEqual(board["kind"], "board")
        self.assertEqual(board["specs"][0]["tasks"][0]["status"], "Todo")

        (self.root / "tests" / "test_status.py").write_text(
            "import unittest\n\n"
            "class StatusTest(unittest.TestCase):\n"
            "    def test_cancel_pending_order(self):\n"
            "        # [AC-001-1]\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        task = self.run_cli(
            "submit-task",
            "--spec",
            spec,
            "--task",
            "T-001",
            "--evidence",
            "python -m unittest tests.test_status: 1 passed",
            "--commit",
            "abc1234",
        )
        self.assertEqual(task["next"]["action"], "run_verification")
        verified = self.run_cli(
            "verify",
            "--spec",
            spec,
            "--command",
            "python -m unittest tests.test_status -v",
        )
        self.assertIn("verify passed", verified["stdout"])
        evidence = (
            self.root
            / "docs"
            / "specs"
            / spec
            / "verification-evidence.jsonl"
        )
        self.assertTrue(evidence.is_file())

    def test_events_are_append_only_and_board_marks_current_session(self):
        started = self.start("srdcloud-553377", "订单取消")
        spec = started["spec_id"]
        first = self.run_cli("events", "--spec", spec)
        self.assertEqual(first["kind"], "events")
        self.assertEqual(first["source"], "events.jsonl")
        self.assertEqual(first["count"], 1)
        first_event = first["events"][0]
        self.assertEqual(first_event["event"], "spec_created")
        self.assertEqual(first_event["to_state"], "DRAFT")

        self.write_artifact(spec, "spec.md", SPEC_TEXT)
        self.run_cli(
            "submit",
            "--spec",
            spec,
            "--artifact",
            "spec.md",
            "--file",
            str(self.root / "docs" / "specs" / spec / "spec.md"),
        )
        self.run_cli(
            "approve", "--spec", spec, "--human", "--evidence", "需求已确认"
        )

        second = self.run_cli("events", "--spec", spec)
        self.assertGreaterEqual(second["count"], 2)
        self.assertEqual(second["events"][0], first_event)
        self.assertEqual(second["events"][-1]["to_state"], "SPEC_READY")

        board = self.run_cli("board")
        self.assertEqual(board["current_spec"], spec)
        item = next(item for item in board["specs"] if item["spec"] == spec)
        self.assertTrue(item["current"])
        self.assertEqual(item["events_count"], second["count"])

    def test_verify_core_and_agent_detect_tampering(self):
        self.run_cli("manifest", "--write")
        self.assertEqual(self.run_cli("verify-core")["ok"], True)
        core = self.root / "sdd" / "core.py"
        core.write_text(core.read_text(encoding="utf-8") + "\n# tamper\n", encoding="utf-8")
        tampered = self.run_cli("verify-core", expect=1)
        self.assertTrue(tampered["errors"])

        self.run_cli("sync-agent")
        self.assertTrue(self.run_cli("verify-agent")["ok"])
        agents = self.root / "AGENTS.md"
        agents.write_text(
            agents.read_text(encoding="utf-8").replace(
                "python -m sdd resume --json", "python -m sdd status"
            ),
            encoding="utf-8",
        )
        self.assertFalse(self.run_cli("verify-agent", expect=1)["ok"])


class WorkflowCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(KIT_ROOT / "sdd", self.root / "sdd")
        shutil.copyfile(KIT_ROOT / "AGENTS.md", self.root / "AGENTS.md")
        (self.root / "docs").mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args, session="workflow-session", expect=0):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "--root",
                str(self.root),
                "--session-key",
                session,
                *args,
                "--json",
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(
            result.returncode,
            expect,
            msg=f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            return {"raw": result.stdout, "stderr": result.stderr}

    def write_profile(self, preset, name=None):
        name = name or preset["name"]
        path = self.root / "sdd" / "workflows" / f"{name}.json"
        path.write_text(
            json.dumps(preset, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return path

    @ac("AC-004-1")
    def test_workflow_validate_json(self):
        path = self.write_profile(valid_v2_profile())
        payload = self.run_cli(
            "workflow", "validate", "--file", str(path)
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["name"], "l2-refactor")
        self.assertEqual(payload["version"], 1)
        self.assertRegex(payload["digest"], r"^[0-9a-f]{64}$")

    @ac("AC-004-2")
    def test_workflow_validate_errors(self):
        missing = self.run_cli(
            "workflow",
            "validate",
            "--file",
            str(self.root / "sdd" / "workflows" / "missing.json"),
            expect=1,
        )
        self.assertFalse(missing["ok"])
        self.assertTrue(missing["errors"][0]["message"])

        broken = self.root / "sdd" / "workflows" / "broken.json"
        broken.write_text("{ not json", encoding="utf-8")
        parsed = self.run_cli(
            "workflow", "validate", "--file", str(broken), expect=1
        )
        self.assertFalse(parsed["ok"])
        self.assertIn("JSON", parsed["errors"][0]["message"])

        unknown = valid_v2_profile("l2-unknown")
        unknown["unexpected"] = True
        path = self.write_profile(unknown)
        invalid = self.run_cli(
            "workflow", "validate", "--file", str(path), expect=1
        )
        self.assertFalse(invalid["ok"])
        self.assertTrue(
            any(
                error["path"] == "$.unexpected"
                for error in invalid["errors"]
            )
        )
        self.assertFalse((self.root / "docs" / "specs").exists())


if __name__ == "__main__":
    unittest.main()
