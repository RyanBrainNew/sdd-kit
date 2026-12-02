import json
import tempfile
import unittest
from pathlib import Path

from sdd.scripts import sdd as engine
from sdd.testing import ac


class AcMarkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "tests").mkdir()
        (self.root / "docs" / "specs").mkdir(parents=True)
        self.config = {
            "test_globs": ["tests/**/*.py"],
            "exclude_dirs": [],
            "spec_root": "docs/specs",
        }

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write_spec(self, spec_id, acs):
        lines = ["# 示例 Spec", "", "## 验收条件", ""]
        lines.extend(f"- {ac_id}：示例验收条件。" for ac_id in acs)
        self.write(f"docs/specs/{spec_id}/spec.md", "\n".join(lines) + "\n")

    def write_marked_test(self, decorator='@ac("AC-001-1")'):
        self.write(
            "tests/test_sample.py",
            "import unittest\n"
            "from missing.dependency import ac\n\n"
            "class SampleTest(unittest.TestCase):\n"
            f"    {decorator}\n"
            "    def test_one(self):\n"
            "        self.assertTrue(True)\n",
        )

    @ac("AC-004-4")
    def test_decorator_is_a_runtime_noop(self):
        @ac("AC-001-1")
        @ac("AC-001-2")
        def sample(value):
            return value + 1

        self.assertEqual(sample(1), 2)
        self.assertEqual(set(sample.__sdd_acs__), {"AC-001-1", "AC-001-2"})

    @ac("AC-004-4")
    def test_ast_scan_reads_markers_without_import(self):
        source = (
            "import unittest\n"
            "from missing.dependency import ac\n\n"
            "class SampleTest(unittest.TestCase):\n"
            '    @ac("AC-001-1", "AC-001-2")\n'
            '    @sdd_ac("AC-001-3")\n'
            "    def test_one(self):\n"
            "        self.assertTrue(True)\n"
        )
        definitions = engine.scan_test_definitions(
            [("tests/test_sample.py", source)]
        )
        record = definitions["test_one"]
        self.assertEqual(
            record["marked_acs"], ["AC-001-1", "AC-001-2", "AC-001-3"]
        )
        self.assertEqual(record["legacy_acs"], [])

    @ac("AC-004-4")
    def test_missing_ac_coverage_fails_and_lists_ac(self):
        self.write_spec("SPEC-SAMPLE-001", ["AC-001-1", "AC-001-2"])
        self.write_marked_test()
        errors = engine.check_test_coverage(
            self.root, self.config, ["AC-001-1", "AC-001-2"]
        )
        self.assertTrue(
            any("AC-001-2" in error for error in errors), errors
        )

    @ac("AC-002-3")
    def test_unknown_marker_fails(self):
        self.write_spec("SPEC-SAMPLE-001", ["AC-001-1"])
        self.write_marked_test('@ac("AC-999-1")')
        errors = engine.check_test_coverage(
            self.root, self.config, ["AC-001-1"]
        )
        self.assertTrue(
            any("不存在" in error and "AC-999-1" in error for error in errors),
            errors,
        )

    @ac("AC-004-4")
    def test_many_to_many_markers_pass(self):
        self.write_spec("SPEC-SAMPLE-001", ["AC-001-1", "AC-001-2"])
        self.write(
            "tests/test_sample.py",
            "import unittest\n"
            "from sdd.testing import ac\n\n"
            "class SampleTest(unittest.TestCase):\n"
            '    @ac("AC-001-1", "AC-001-2")\n'
            "    def test_both(self):\n"
            "        self.assertTrue(True)\n\n"
            '    @ac("AC-001-1")\n'
            "    def test_one(self):\n"
            "        self.assertTrue(True)\n",
        )
        errors = engine.check_test_coverage(
            self.root, self.config, ["AC-001-1", "AC-001-2"]
        )
        self.assertEqual(errors, [])

    @ac("AC-004-4")
    def test_legacy_literal_still_covers_but_warns(self):
        self.write_spec("SPEC-SAMPLE-001", ["AC-001-1"])
        self.write(
            "tests/test_sample.py",
            "import unittest\n\n"
            "class SampleTest(unittest.TestCase):\n"
            "    def test_one(self):\n"
            '        """[AC-001-1] legacy 标记。"""\n'
            "        self.assertTrue(True)\n",
        )
        warnings = []
        errors = engine.check_test_coverage(
            self.root, self.config, ["AC-001-1"], warnings
        )
        self.assertEqual(errors, [])
        self.assertTrue(any("legacy" in item for item in warnings), warnings)

    @ac("AC-004-4")
    def test_marker_takes_precedence_over_legacy_literal(self):
        self.write_spec("SPEC-SAMPLE-001", ["AC-001-1", "AC-001-2"])
        self.write(
            "tests/test_sample.py",
            "import unittest\n"
            "from sdd.testing import ac\n\n"
            "class SampleTest(unittest.TestCase):\n"
            '    @ac("AC-001-1")\n'
            "    def test_one(self):\n"
            '        """[AC-001-2] 旧标记。"""\n'
            "        self.assertTrue(True)\n",
        )
        warnings = []
        errors = engine.check_test_coverage(
            self.root, self.config, ["AC-001-1", "AC-001-2"], warnings
        )
        self.assertTrue(
            any("AC-001-2" in error for error in errors), errors
        )
        self.assertTrue(any("legacy" in item for item in warnings), warnings)

    @ac("AC-004-4")
    def test_plain_string_content_is_not_a_legacy_tag(self):
        self.write_spec("SPEC-SAMPLE-001", ["AC-001-1"])
        self.write(
            "tests/test_sample.py",
            "import unittest\n"
            "from sdd.testing import ac\n\n"
            "class SampleTest(unittest.TestCase):\n"
            '    @ac("AC-001-1")\n'
            "    def test_one(self):\n"
            '        self.assertEqual("AC-001-1", "AC-001-1")\n',
        )
        warnings = []
        errors = engine.check_test_coverage(
            self.root, self.config, ["AC-001-1"], warnings
        )
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    @ac("AC-004-4")
    def test_kit_tests_have_no_legacy_ac_literals(self):
        root = Path(__file__).resolve().parents[1]
        config = json.loads(
            (root / "sdd" / "config.json").read_text(encoding="utf-8")
        )
        records = engine.test_ac_coverage_records(root, config)
        legacy = [
            (record["path"], record["name"], record["legacy_acs"])
            for record in records
            if record["legacy_acs"]
        ]
        self.assertEqual(legacy, [])


if __name__ == "__main__":
    unittest.main()
