import json
import unittest
from unittest import mock

from sdd.scripts import sdd as engine

try:
    from tests.test_sdd import DESIGN_TEXT, TASKS_TEXT, SddFlowBase
except ImportError:  # pragma: no cover - direct test discovery fallback
    from test_sdd import DESIGN_TEXT, TASKS_TEXT, SddFlowBase


SPEC_ID = "SPEC-ORDER-001"


class StackPromptTests(SddFlowBase):
    def prepare_implementing(self):
        self.new_spec()
        self.approve_valid_spec()
        self.write(f"docs/specs/{SPEC_ID}/design.md", DESIGN_TEXT)
        self.run_sdd("complete", "--spec", SPEC_ID, "--evidence", "design 完成")
        self.write(f"docs/specs/{SPEC_ID}/tasks.md", TASKS_TEXT)
        self.run_sdd("complete", "--spec", SPEC_ID, "--evidence", "tasks 完成")
        self.run_sdd("complete", "--spec", SPEC_ID, "--evidence", "开始实现")
        return self.next_action()

    def write_node_fixture(self, files=1):
        self.write(
            "package.json",
            json.dumps({"scripts": {"test": "node --test"}}),
        )
        for index in range(files):
            self.write(f"web/file_{index}.js", "export const value = 1;\n")

    def test_python_repo_injects_python_prompt(self):
        action = self.prepare_implementing()
        prompts = action["context_bundle"]["stack_prompts"]
        by_id = {item["id"]: item for item in prompts}

        self.assertIn("python", by_id)
        self.assertEqual(by_id["python"]["title"], "Python 技术栈补充")
        self.assertIn("pytest", by_id["python"]["content"])
        self.assertEqual(
            by_id["python"]["path"], "sdd/prompts/stacks/python.md"
        )
        self.assertFalse(by_id["python"]["truncated"])
        self.assertIn("Python 技术栈补充", action["task_card"])
        self.assertIn("Task Card: T-001", action["task_card"])

    def test_node_repo_injects_node_prompt(self):
        self.write_node_fixture()
        action = self.prepare_implementing()
        by_id = {
            item["id"]: item
            for item in action["context_bundle"]["stack_prompts"]
        }

        self.assertIn("node", by_id)
        self.assertEqual(
            by_id["node"]["title"], "Node / TypeScript 技术栈补充"
        )
        self.assertIn("package.json", by_id["node"]["content"])
        self.assertIn(by_id["node"]["title"], action["task_card"])

    def test_multi_stack_order_is_primary_language_then_stable(self):
        facts = {
            "stack": ["python", "node", "java"],
            "languages": {"javascript": 10, "python": 5, "java": 2},
        }

        self.assertEqual(engine.select_stack_ids(facts), ["node", "python"])
        self.assertEqual(engine.select_stack_ids(facts), ["node", "python"])

    def test_multi_stack_bundle_caps_at_two_and_is_stable(self):
        self.write_node_fixture(files=30)
        self.write(
            "pom.xml",
            "<project><dependencies><dependency>"
            "<groupId>org.junit.jupiter</groupId>"
            "<artifactId>junit-jupiter</artifactId>"
            "</dependency></dependencies></project>\n",
        )
        self.prepare_implementing()

        first = self.next_action()["context_bundle"]["stack_prompts"]
        second = self.next_action()["context_bundle"]["stack_prompts"]

        self.assertLessEqual(len(first), 2)
        self.assertEqual([item["id"] for item in first], ["node", "python"])
        self.assertEqual(
            [item["id"] for item in first],
            [item["id"] for item in second],
        )

    def test_no_stack_keeps_existing_task_action(self):
        self.prepare_implementing()
        directory = self.root / "docs" / "specs" / SPEC_ID
        with mock.patch.object(
            engine,
            "detect_stack_facts",
            return_value={"stack": [], "languages": {}},
        ):
            action = engine.build_next_action(
                self.root, directory, self.state()
            )

        self.assertEqual(action["context_bundle"]["stack_prompts"], [])
        self.assertNotIn("task_card", action)
        self.assertEqual(action["prompt_file"], "sdd/prompts/task.md")

    def test_stack_prompts_disabled_by_config(self):
        self.prepare_implementing()
        config_path = self.root / "sdd" / "config.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["router"] = {"stack_prompts": False}
        config_path.write_text(
            json.dumps(config, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        action = self.next_action()

        self.assertEqual(action["context_bundle"]["stack_prompts"], [])
        self.assertNotIn("task_card", action)

    def test_stack_prompt_truncation_adds_marker(self):
        long_text = "# Python 技术栈补充\n\n" + ("x" * 5000)
        self.write("sdd/prompts/stacks/python.md", long_text)

        prompt = engine.load_stack_prompt(self.root, "python")

        self.assertIsNotNone(prompt)
        self.assertTrue(prompt["truncated"])
        self.assertIn("[truncated]", prompt["content"])
        self.assertLessEqual(
            len(prompt["content"]),
            engine.STACK_PROMPT_LIMIT + 100,
        )


if __name__ == "__main__":
    unittest.main()
