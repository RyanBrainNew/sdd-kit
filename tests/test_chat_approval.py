import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from sdd.scripts import sdd as engine
from sdd.testing import ac

try:
    from tests.test_sdd import SPEC_ID, SPEC_TEXT, SddFlowBase
except ImportError:  # pragma: no cover - unittest discover imports top-level modules
    from test_sdd import SPEC_ID, SPEC_TEXT, SddFlowBase


KIT_ROOT = Path(__file__).resolve().parents[1]
APPROVAL_DIR = Path(".sdd") / "runtime" / "approvals"


class ChatApprovalTests(SddFlowBase):
    def setUp(self):
        super().setUp()
        self.write(
            ".gitignore",
            ".sdd/\n.sdd/runtime/approvals/\n",
        )

    def run_module(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "sdd", *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(
            result.returncode,
            0,
            msg=f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )
        return result

    def prepare_spec(self, spec_id=SPEC_ID):
        self.new_spec(spec_id=spec_id)
        self.write(
            f"docs/specs/{spec_id}/spec.md",
            SPEC_TEXT.replace(SPEC_ID, spec_id),
        )
        self.run_sdd("index", "--spec", spec_id)

    def request_approval(self, spec_id=SPEC_ID):
        result = self.run_sdd(
            "approve",
            "--spec",
            spec_id,
            "--request",
            "--json",
        )
        return json.loads(result.stdout)

    def approve_via_chat(self, spec_id=SPEC_ID, evidence=None):
        requested = self.request_approval(spec_id)
        args = [
            "approve",
            "--spec",
            spec_id,
            "--confirm",
            requested["code"],
            "--json",
        ]
        if evidence:
            args.extend(["--evidence", evidence])
        result = self.run_sdd(*args)
        return requested, json.loads(result.stdout)

    def prepare_pr_ready(self):
        self.prepare_spec()
        self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--human",
            "--evidence",
            "需求已确认",
        )
        self.complete_design()
        self.complete_tasks()
        self.run_sdd(
            "complete",
            "--spec",
            SPEC_ID,
            "--evidence",
            "开始实现",
        )
        self.finish_implementation()
        self.finish_verification()

    def approval_record_path(self, code):
        return self.root / APPROVAL_DIR / f"{code}.json"

    def read_approval_record(self, code):
        return json.loads(
            self.approval_record_path(code).read_text(encoding="utf-8")
        )

    def write_approval_record(self, code, data):
        self.approval_record_path(code).write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @ac("AC-001-1")
    def test_approve_request_returns_code_without_state_change(self):
        self.prepare_spec()
        requested = self.request_approval()
        code = requested["code"]
        self.assertRegex(code, r"^[A-Z2-9]{4}-[A-Z2-9]{4}$")
        self.assertFalse(set(code) & set("01OIL"))
        self.assertEqual(requested["spec"], SPEC_ID)
        self.assertEqual(requested["gate"], "approve_spec")
        spec_path = self.root / "docs" / "specs" / SPEC_ID / "spec.md"
        self.assertEqual(requested["digest"], engine.artifact_sha256(spec_path))
        expires = datetime.fromisoformat(requested["expires_at"])
        self.assertGreater(expires, datetime.now().astimezone())
        self.assertEqual(self.state()["state"], "DRAFT")

    @ac("AC-001-3")
    def test_invalid_ttl_is_rejected(self):
        self.prepare_spec()
        for value in ("0m", "-1m", "soon"):
            result = self.run_sdd(
                "approve",
                "--spec",
                SPEC_ID,
                "--request",
                "--ttl",
                value,
                expect=2,
            )
            self.assertIn("ttl", result.stderr.lower())
        requested = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--request",
            "--ttl",
            "2h",
            "--json",
        )
        payload = json.loads(requested.stdout)
        expires = datetime.fromisoformat(payload["expires_at"])
        now = datetime.now().astimezone()
        self.assertGreater(expires, now + timedelta(hours=1, minutes=50))

    @ac("AC-001-4")
    def test_request_record_is_gitignored(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "config", "user.email", "agent@example.invalid"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "Agent"],
            cwd=self.root,
            check=True,
        )
        self.prepare_spec()
        requested = self.request_approval()
        relative = (APPROVAL_DIR / f"{requested['code']}.json").as_posix()
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", relative],
            cwd=self.root,
        )
        self.assertEqual(ignored.returncode, 0)
        tracked = subprocess.run(
            ["git", "ls-files", "--error-unmatch", relative],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(tracked.returncode, 0)

    @ac("AC-002-1")
    def test_approve_confirm_reaches_spec_ready(self):
        self.prepare_spec()
        _, payload = self.approve_via_chat()
        self.assertTrue(payload["ok"])
        self.assertEqual(self.state()["state"], "SPEC_READY")
        self.assertTrue(
            (self.root / "sdd/reports/SPEC-ORDER-001/gate0-report.md").is_file()
        )
        self.assertTrue(
            (self.root / "sdd/reports/SPEC-ORDER-001/gate1-report.md").is_file()
        )

    def test_cli_exposes_request_and_confirm(self):
        self.prepare_spec()
        requested = json.loads(
            self.run_module(
                "approve",
                "--spec",
                SPEC_ID,
                "--request",
                "--json",
            ).stdout
        )
        self.assertRegex(requested["code"], r"^[A-Z2-9]{4}-[A-Z2-9]{4}$")
        confirmed = json.loads(
            self.run_module(
                "approve",
                "--spec",
                SPEC_ID,
                "--confirm",
                requested["code"],
                "--json",
            ).stdout
        )
        self.assertTrue(confirmed["ok"])
        self.assertEqual(self.state()["state"], "SPEC_READY")

    @ac("AC-002-2")
    def test_approve_confirm_records_chat_audit(self):
        self.prepare_spec()
        requested, _ = self.approve_via_chat()
        state = self.state()
        entry = state["history"][-1]
        self.assertEqual(entry["state"], "SPEC_READY")
        self.assertEqual(entry["actor"], "human")
        self.assertEqual(entry["channel"], "chat")
        self.assertTrue(entry["approver"])
        self.assertEqual(entry["digest"], requested["digest"])
        self.assertRegex(entry["code_fingerprint"], r"^[0-9a-f]{64}$")
        self.assertNotEqual(entry["code_fingerprint"], requested["code"])
        self.assertIn("对话内确认", entry["evidence"])
        approval = state["approvals"][-1]
        self.assertEqual(approval["action"], "approve_spec")
        self.assertEqual(approval["channel"], "chat")
        self.assertEqual(approval["code_fingerprint"], entry["code_fingerprint"])
        self.assertEqual(approval["digest"], requested["digest"])

    @ac("AC-002-3")
    def test_confirm_keeps_human_evidence(self):
        self.prepare_spec()
        self.approve_via_chat(evidence="我看过范围了")
        evidence = self.state()["history"][-1]["evidence"]
        self.assertIn("我看过范围了", evidence)
        self.assertIn("对话内确认", evidence)

    @ac("AC-004-1")
    def test_unknown_code_is_rejected(self):
        self.prepare_spec()
        result = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--confirm",
            "AAAA-AAAA",
            expect=2,
        )
        self.assertIn("口令", result.stderr)
        self.assertEqual(self.state()["state"], "DRAFT")

    @ac("AC-004-2")
    def test_expired_code_is_rejected(self):
        self.prepare_spec()
        requested = self.request_approval()
        record = self.read_approval_record(requested["code"])
        record["expires_at"] = (
            datetime.now().astimezone() - timedelta(minutes=1)
        ).isoformat(timespec="seconds")
        self.write_approval_record(requested["code"], record)
        result = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--confirm",
            requested["code"],
            expect=2,
        )
        self.assertIn("过期", result.stderr)
        self.assertEqual(self.state()["state"], "DRAFT")

    @ac("AC-004-3")
    def test_used_code_is_rejected(self):
        self.prepare_spec()
        requested, _ = self.approve_via_chat()
        result = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--confirm",
            requested["code"],
            expect=2,
        )
        self.assertIn("已使用", result.stderr)
        self.assertEqual(self.state()["state"], "SPEC_READY")

    @ac("AC-004-4")
    def test_code_for_other_spec_is_rejected(self):
        self.prepare_spec()
        requested = self.request_approval()
        self.prepare_spec("SPEC-ORDER-002")
        result = self.run_sdd(
            "approve",
            "--spec",
            "SPEC-ORDER-002",
            "--confirm",
            requested["code"],
            expect=2,
        )
        self.assertIn("Spec", result.stderr)
        self.assertEqual(self.state("SPEC-ORDER-002")["state"], "DRAFT")

    @ac("AC-004-5")
    def test_digest_change_is_rejected(self):
        self.prepare_spec()
        requested = self.request_approval()
        spec_path = self.root / "docs" / "specs" / SPEC_ID / "spec.md"
        spec_path.write_text(
            spec_path.read_text(encoding="utf-8") + "\n\n补充说明。\n",
            encoding="utf-8",
        )
        result = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--confirm",
            requested["code"],
            expect=2,
        )
        self.assertIn("摘要", result.stderr)
        self.assertEqual(self.state()["state"], "DRAFT")

    @ac("AC-005-1")
    def test_legacy_human_path_still_works(self):
        self.prepare_spec()
        self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--human",
            "--evidence",
            "需求已确认",
        )
        state = self.state()
        self.assertEqual(state["state"], "SPEC_READY")
        self.assertEqual(state["history"][-1]["actor"], "human")
        self.assertEqual(state["history"][-1]["evidence"], "需求已确认")

    @ac("AC-005-3")
    def test_manual_actions_still_require_human_or_code(self):
        self.prepare_spec()
        result = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--evidence",
            "需求已确认",
            expect=2,
        )
        self.assertIn("--human", result.stderr)
        self.assertIn("--confirm", result.stderr)
        self.assertEqual(self.state()["state"], "DRAFT")

    @ac("AC-001-2")
    def test_merge_request_binds_delivery_artifact(self):
        self.prepare_pr_ready()
        result = self.run_sdd(
            "merge",
            "--spec",
            SPEC_ID,
            "--request",
            "--json",
        )
        payload = json.loads(result.stdout)
        pr_body = self.root / "docs" / "specs" / SPEC_ID / "PR_BODY.md"
        self.assertEqual(payload["gate"], "confirm_delivery")
        self.assertEqual(payload["digest"], engine.artifact_sha256(pr_body))
        self.assertEqual(self.state()["state"], "PR_READY")
        record = self.read_approval_record(payload["code"])
        self.assertEqual(record["gate"], "confirm_delivery")
        self.assertEqual(record["artifact"], f"docs/specs/{SPEC_ID}/PR_BODY.md")

    @ac("AC-003-1")
    def test_merge_confirm_reaches_merged(self):
        self.prepare_pr_ready()
        requested = json.loads(
            self.run_sdd(
                "merge",
                "--spec",
                SPEC_ID,
                "--request",
                "--json",
            ).stdout
        )
        payload = json.loads(
            self.run_sdd(
                "merge",
                "--spec",
                SPEC_ID,
                "--confirm",
                requested["code"],
                "--json",
            ).stdout
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(self.state()["state"], "MERGED")

    @ac("AC-003-2")
    def test_merge_confirm_records_chat_audit(self):
        self.prepare_pr_ready()
        requested = json.loads(
            self.run_sdd(
                "merge",
                "--spec",
                SPEC_ID,
                "--request",
                "--json",
            ).stdout
        )
        self.run_sdd(
            "merge",
            "--spec",
            SPEC_ID,
            "--confirm",
            requested["code"],
            "--json",
        )
        state = self.state()
        entry = state["history"][-1]
        self.assertEqual(entry["state"], "MERGED")
        self.assertEqual(entry["channel"], "chat")
        self.assertEqual(entry["digest"], requested["digest"])
        self.assertRegex(entry["code_fingerprint"], r"^[0-9a-f]{64}$")
        approval = state["approvals"][-1]
        self.assertEqual(approval["action"], "confirm_delivery")
        self.assertEqual(approval["channel"], "chat")
        self.assertEqual(approval["digest"], requested["digest"])

    @ac("AC-003-3")
    def test_code_cannot_cross_gates(self):
        self.prepare_spec()
        approve_code = self.request_approval()["code"]
        self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--human",
            "--evidence",
            "需求已确认",
        )
        self.complete_design()
        self.complete_tasks()
        self.run_sdd(
            "complete",
            "--spec",
            SPEC_ID,
            "--evidence",
            "开始实现",
        )
        self.finish_implementation()
        self.finish_verification()
        result = self.run_sdd(
            "merge",
            "--spec",
            SPEC_ID,
            "--confirm",
            approve_code,
            expect=2,
        )
        self.assertIn("用途", result.stderr)
        self.assertEqual(self.state()["state"], "PR_READY")

    @ac("AC-005-2")
    def test_check_and_doctor_ignore_approval_files(self):
        self.prepare_spec()
        before_check = self.run_sdd(
            "check",
            "--spec",
            SPEC_ID,
            "--stage",
            "spec",
        )
        before_doctor = self.run_sdd("doctor", expect=None)
        requested = self.request_approval()
        self.assertTrue(self.approval_record_path(requested["code"]).is_file())
        after_check = self.run_sdd(
            "check",
            "--spec",
            SPEC_ID,
            "--stage",
            "spec",
        )
        after_doctor = self.run_sdd("doctor", expect=None)
        self.assertEqual(before_check.returncode, after_check.returncode)
        self.assertEqual(before_doctor.returncode, after_doctor.returncode)
        self.assertEqual(self.state()["state"], "DRAFT")

    @ac("AC-006-1", "AC-006-2")
    def test_agent_entry_points_describe_chat_gate(self):
        from sdd.skills import render_skill

        skill = render_skill("skill")
        block = (KIT_ROOT / "sdd" / "agent-block.md").read_text(encoding="utf-8")
        readme = (KIT_ROOT / "README.md").read_text(encoding="utf-8")
        guide = (KIT_ROOT / "docs" / "GUIDE.md").read_text(encoding="utf-8")
        for text in (skill, block):
            self.assertIn("--request", text)
            self.assertIn("--confirm", text)
            self.assertIn("摘要", text)
            self.assertIn("有效期", text)
            self.assertIn("不要", text)
            self.assertIn("终端", text)
        for text in (readme, guide):
            self.assertIn("对话内确认", text)
            self.assertIn("--request", text)
            self.assertIn("--confirm", text)

    @ac("AC-006-3")
    def test_request_output_is_paste_ready(self):
        self.prepare_spec()
        result = self.run_sdd(
            "approve",
            "--spec",
            SPEC_ID,
            "--request",
        )
        self.assertIn("请在对话里回复：确认 ", result.stdout)
        self.assertIn("30 分钟内有效", result.stdout)

    @ac("AC-007-1")
    def test_release_version_is_0150(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        self.assertEqual(version, "0.15.11")
        self.assertIn(
            '__version__ = "0.15.11"',
            (KIT_ROOT / "sdd" / "__init__.py").read_text(encoding="utf-8"),
        )
        self.assertIn(
            'VERSION = "0.15.11"',
            (KIT_ROOT / "sdd" / "scripts" / "sdd.py").read_text(
                encoding="utf-8"
            ),
        )


if __name__ == "__main__":
    unittest.main()
