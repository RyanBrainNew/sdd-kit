import json
import sys
import unittest
from datetime import date
from pathlib import Path

try:
    from test_sdd import SPEC_ID, SddFlowBase
except ImportError:  # pragma: no cover - direct module execution
    from .test_sdd import SPEC_ID, SddFlowBase

from sdd.scripts import sdd as engine


def write_entry(
    case: SddFlowBase,
    entry_id: str,
    entry_type: str,
    scope,
    source: str,
    verified_at: str = date.today().isoformat(),
    body: str = "## 示例规则\n\n说明。\n",
) -> str:
    directory = "conventions" if entry_type == "convention" else "pitfalls"
    relative = f"sdd/context/{directory}/{entry_id}.md"
    scope_value = json.dumps(scope, ensure_ascii=False)
    case.write(
        relative,
        "---\n"
        f"id: {entry_id}\n"
        f"type: {entry_type}\n"
        f"scope: {scope_value}\n"
        f"source: {source}\n"
        f"verified_at: {verified_at}\n"
        "status: active\n"
        "supersedes: null\n"
        "---\n\n"
        f"{body}",
    )
    return relative


class RecallCommandTests(SddFlowBase):
    def recall(self, *args, expect=0):
        result = self.run_sdd("recall", *args, "--json", expect=expect)
        return json.loads(result.stdout)

    def test_missing_source_and_scope_fail(self):
        self.new_spec()
        self.write(
            "sdd/context/conventions/CONV-0001.md",
            "---\n"
            "id: CONV-0001\n"
            "type: convention\n"
            "verified_at: 2026-11-29\n"
            "status: active\n"
            "---\n\n"
            "## 缺字段\n",
        )
        payload = self.recall("check", expect=1)
        rendered = "\n".join(payload["errors"])
        self.assertIn("scope", rendered)
        self.assertIn("source", rendered)

    def test_unresolvable_source_fails(self):
        self.new_spec()
        write_entry(
            self,
            "CONV-0001",
            "convention",
            ["src/**"],
            "SPEC-MISSING-999#FR-001",
        )
        self.recall("list", "--write-index", expect=1)
        payload = self.recall("check", expect=1)
        self.assertTrue(
            any("Spec 不存在" in error for error in payload["errors"])
        )

    def test_retro_source_is_valid_offline(self):
        self.new_spec()
        write_entry(
            self,
            "PIT-0001",
            "pitfall",
            ["README.md"],
            "retro 2026-11-29",
        )
        payload = self.recall("check", "--write-index")
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["errors"], [])

    def test_retro_source_rejects_invalid_date(self):
        self.new_spec()
        write_entry(
            self,
            "PIT-0001",
            "pitfall",
            ["README.md"],
            "retro 2026-02-30",
        )
        payload = self.recall("check", expect=1)
        self.assertTrue(
            any("retro 日期不合法" in error for error in payload["errors"])
        )

    def test_source_change_marks_entry_stale(self):
        self.new_spec()
        write_entry(
            self,
            "CONV-0001",
            "convention",
            ["src/**"],
            f"{SPEC_ID}#FR-001",
            verified_at="2020-01-01",
        )
        self.recall("list", "--write-index")
        payload = self.recall("check", expect=1)
        self.assertEqual(payload["stale"][0]["id"], "CONV-0001")
        self.assertIn("source 在 verified_at 之后有变更", payload["stale"][0]["reason"])
        self.assertTrue(payload["stale"][0]["source_changed_at"])

        write_entry(
            self,
            "CONV-0001",
            "convention",
            ["src/**"],
            f"{SPEC_ID}#FR-001",
            verified_at=date.today().isoformat(),
        )
        self.recall("list", "--write-index")
        payload = self.recall("check")
        self.assertEqual(payload["stale"], [])
        self.assertTrue(payload["ok"])

    def test_index_is_generated_and_hand_edits_fail(self):
        self.new_spec()
        write_entry(
            self,
            "CONV-0001",
            "convention",
            ["src/**"],
            f"{SPEC_ID}#FR-001",
        )
        payload = self.recall("check", expect=1)
        self.assertTrue(
            any("index.md" in error for error in payload["errors"])
        )
        payload = self.recall("check", "--write-index")
        self.assertTrue(payload["index"]["written"])
        self.assertTrue(payload["index"]["match"])

        self.write("sdd/context/index.md", "# 手写索引\n")
        payload = self.recall("check", expect=1)
        self.assertTrue(
            any("index.md" in error for error in payload["errors"])
        )
        self.assertIn("CONV-0001", Path(
            self.root / "sdd" / "context" / "conventions" / "CONV-0001.md"
        ).read_text(encoding="utf-8"))


class HarvestTests(SddFlowBase):
    def recall(self, *args, expect=0):
        result = self.run_sdd("recall", *args, "--json", expect=expect)
        return json.loads(result.stdout)

    def prepare_spec_evidence(self):
        self.new_spec()
        spec_path = self.root / "docs" / "specs" / SPEC_ID / "spec.md"
        text = spec_path.read_text(encoding="utf-8")
        spec_path.write_text(
            text
            + "\n## 约束与假设\n\n"
            "- 所有取消接口必须返回统一的 Result 结构。\n",
            encoding="utf-8",
        )
        self.write(
            f"docs/specs/{SPEC_ID}/gates.md",
            "# Gate 记录\n\n"
            "| Gate | State | Mode | Result | Evidence | At |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| G4 | VERIFYING | auto | FAILED | 取消接口返回结构不一致 | 2026-11-29T10:00:00+08:00 |\n",
        )
        self.write(
            f"docs/specs/{SPEC_ID}/review-findings.json",
            json.dumps(
                [
                    {
                        "id": "REVIEW-001",
                        "location": "src/order/cancel.py:42",
                        "evidence": "取消接口返回裸 dict。",
                        "impact": "调用方无法统一处理错误码。",
                        "recommendation": "统一返回 Result 结构并补回归测试。",
                        "authority": "独立审查",
                        "severity": "high",
                        "verification": "open",
                        "blocking": True,
                    }
                ],
                ensure_ascii=False,
                indent=2,
            ),
        )

    def test_harvest_preview_write_and_idempotency(self):
        self.prepare_spec_evidence()
        state_path = self.root / "docs" / "specs" / SPEC_ID / "state.json"
        events_path = self.root / "docs" / "specs" / SPEC_ID / "events.jsonl"
        state_before = state_path.read_bytes()
        events_before = events_path.read_bytes()

        preview = self.recall("harvest", "--spec", SPEC_ID)
        self.assertEqual(preview["mode"], "preview")
        self.assertGreater(preview["counts"]["convention"], 0)
        self.assertGreater(preview["counts"]["pitfall"], 0)
        self.assertEqual(preview["written"], [])
        self.assertFalse(
            [
                path
                for path in (
                    self.root / "sdd" / "context" / "conventions"
                ).glob("CONV-*.md")
                if "-example." not in path.name
            ]
        )

        first = self.recall("harvest", "--spec", SPEC_ID, "--write")
        self.assertTrue(first["written"])
        saved = [
            item
            for item in first["candidates"]
            if item["path"] in first["written"]
        ]
        self.assertTrue(any(item["type"] == "pitfall" for item in saved))
        self.assertTrue(any(item["type"] == "convention" for item in saved))

        second = self.recall("harvest", "--spec", SPEC_ID, "--write")
        self.assertEqual(second["written"], [])
        self.assertTrue(second["skipped"])
        self.assertEqual(
            {item["id"] for item in first["candidates"]},
            {item["id"] for item in second["candidates"]},
        )
        self.assertEqual(state_path.read_bytes(), state_before)
        self.assertEqual(events_path.read_bytes(), events_before)

        checked = self.recall("check")
        self.assertTrue(checked["ok"])
        self.assertEqual(checked["stale"], [])

    def test_harvest_never_writes_state_or_events(self):
        self.prepare_spec_evidence()
        state_path = self.root / "docs" / "specs" / SPEC_ID / "state.json"
        events_path = self.root / "docs" / "specs" / SPEC_ID / "events.jsonl"
        before = (state_path.read_bytes(), events_path.read_bytes())
        self.recall("harvest", "--spec", SPEC_ID)
        self.recall("list")
        self.recall("check")
        self.assertEqual(
            (state_path.read_bytes(), events_path.read_bytes()), before
        )


class RecallBundleTests(SddFlowBase):
    def build(self, description, entries_spec, limit=None):
        self.new_spec()
        for entry_id, scope in entries_spec:
            write_entry(
                self,
                entry_id,
                "convention",
                scope,
                f"{SPEC_ID}#FR-001",
            )
        if limit is not None:
            config_path = self.root / "sdd" / "config.json"
            config = json.loads(config_path.read_text(encoding="utf-8"))
            config["recall_bundle_limit"] = limit
            config_path.write_text(
                json.dumps(config, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        task = {
            "id": "T-001",
            "description": description,
            "status": "Todo",
            "frs": ["FR-001"],
            "acs": ["AC-001-1"],
            "test": "",
            "command": "",
        }
        return engine.build_context_bundle(
            self.root,
            self.root / "docs" / "specs" / SPEC_ID,
            {"spec_id": SPEC_ID},
            task,
        )

    def test_bundle_filters_by_scope_across_repos(self):
        bundle = self.build(
            "修改 `order-service/src/cancel.py`",
            [
                ("CONV-0001", ["order-service/**"]),
                ("CONV-0002", ["payment-service/**"]),
            ],
        )
        self.assertEqual([item["id"] for item in bundle["recall"]], ["CONV-0001"])
        rendered = json.dumps(bundle, ensure_ascii=False)
        self.assertNotIn("CONV-0002", rendered)
        self.assertNotIn("payment-service", rendered)
        self.assertNotIn("sdd/context/index.md", rendered)

    def test_bundle_takes_top_n(self):
        entries = [
            (f"CONV-{number:04d}", ["**"])
            for number in range(1001, 1008)
        ]
        bundle = self.build("修改 `src/cancel.py`", entries, limit=3)
        self.assertEqual(
            [item["id"] for item in bundle["recall"]],
            ["CONV-1001", "CONV-1002", "CONV-1003"],
        )
        self.assertEqual(len(bundle["recall"]), 3)


class RecallGateTests(SddFlowBase):
    def test_ci_gate_includes_recall_errors(self):
        self.new_spec()
        self.write(
            "sdd/context/pitfalls/PIT-0001.md",
            "---\n"
            "id: PIT-0001\n"
            "type: pitfall\n"
            "verified_at: 2026-11-29\n"
            "status: active\n"
            "---\n\n"
            "## 缺 scope 和 source\n",
        )
        config = json.loads(
            (self.root / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        directory = self.root / "docs" / "specs" / SPEC_ID
        errors, _stage = engine.run_checks(
            self.root, config, directory, self.state(), "ci"
        )
        self.assertTrue(
            any("context recall" in error for error in errors),
            "\n".join(errors),
        )


if __name__ == "__main__":
    unittest.main()
