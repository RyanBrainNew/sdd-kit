import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sdd.doctor import run_doctor
from sdd.scripts import repos as repo_module


KIT_ROOT = Path(__file__).resolve().parents[1]

BASE_REPOS = """  - id: ORDER-GOV
    role: governance
    topology: multi-repo
    path: .
    owners: ["@alice"]
    allow_business_code: false

  - id: ORDER-API
    role: business
    topology: multi-repo
    path: ../order-api
    specs_root: docs/specs
    contracts: []
    exempt: null
"""


class ReposCheckTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "workspace"
        self.root.mkdir()
        (self.root / "docs" / "specs").mkdir(parents=True)
        self.write_registry(BASE_REPOS)
        self.write_feat_map(repo_module.default_feat_map())

    def tearDown(self):
        self.temp.cleanup()

    # -- helpers ---------------------------------------------------------

    def write_registry(
        self,
        body,
        *,
        source="workitem",
        prd="docs/prd-index.md",
        governance="ORDER-GOV",
        feat_map="docs/specs/FEAT-MAP.md",
    ):
        text = (
            "version: 1\n"
            "project: demo\n"
            f"source: {source}\n"
            f"prd: {prd}\n"
            f"governance_repo: {governance}\n"
            "repos:\n"
            f"{body}"
            f"feat_map: {feat_map}\n"
            "change_set:\n"
            "  prefix: CS\n"
            '  trailer: "Change-Set:"\n'
        )
        (self.root / "repos.yaml").write_text(text, encoding="utf-8")

    def write_feat_map(self, text):
        path = self.root / "docs" / "specs" / "FEAT-MAP.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write_spec(self, spec_id, body=""):
        directory = self.root / "docs" / "specs" / spec_id
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "spec.md").write_text(
            f"# {spec_id}\n\n"
            "| 项 | 内容 |\n| --- | --- |\n"
            f"| Spec ID | {spec_id} |\n\n{body}\n",
            encoding="utf-8",
        )

    def write(self, relative, text=""):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def rule(self, payload, rule):
        return next(item for item in payload["results"] if item["rule"] == rule)

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    # -- rule 1: reference-registered ------------------------------------

    def test_rule_reference_registered_passes(self):
        self.write_spec(
            "SPEC-ORDER-API-001",
            "| Repos | ORDER-API |\n",
        )
        payload = repo_module.check_repos(self.root)
        self.assertTrue(payload["ok"], payload["errors"])
        self.assertTrue(self.rule(payload, "reference-registered")["ok"])

    def test_rule_reference_registered_fails(self):
        self.write_spec(
            "SPEC-ORDER-API-001",
            "| Repos | ORDER-API, ORDER-PAY |\n",
        )
        payload = repo_module.check_repos(self.root)
        self.assertFalse(payload["ok"])
        errors = self.rule(payload, "reference-registered")["errors"]
        self.assertTrue(any("ORDER-PAY" in error for error in errors), errors)

    # -- rule 2: governance-clean ---------------------------------------

    def test_rule_governance_clean_passes(self):
        self.write("docs/specs/SPEC-ORDER-API-001/spec.md", "# spec\n")
        payload = repo_module.check_repos(self.root)
        self.assertTrue(self.rule(payload, "governance-clean")["ok"])

    def test_rule_governance_clean_fails_and_reports_path(self):
        self.write("src/main.py", "print('business code')\n")
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "governance-clean")["errors"]
        self.assertTrue(any("src/main.py" in error for error in errors), errors)
        self.assertFalse(payload["ok"])

    # -- rule 3: contracts-not-copied -----------------------------------

    def test_rule_contracts_not_copied_passes_for_external_reference(self):
        self.write(
            "repos.yaml",
            self._registry_text(
                """  - id: ORDER-GOV
    role: governance
    topology: monorepo
    path: .
    allow_business_code: false

  - id: ORDER-API
    role: business
    topology: monorepo
    path: repo-api
    contracts:
      - ../contracts/openapi.yaml
    exempt: null
"""
            ),
        )
        self.write("contracts/openapi.yaml", "openapi: 3.0.0\n")
        payload = repo_module.check_repos(self.root)
        self.assertTrue(
            self.rule(payload, "contracts-not-copied")["ok"],
            self.rule(payload, "contracts-not-copied")["errors"],
        )

    def test_rule_contracts_not_copied_fails_on_content_drift(self):
        self.write(
            "repos.yaml",
            self._registry_text(
                """  - id: ORDER-GOV
    role: governance
    topology: monorepo
    path: .
    allow_business_code: false

  - id: ORDER-API
    role: business
    topology: monorepo
    path: repo-api
    contracts:
      - contracts/openapi.yaml
    exempt: null
"""
            ),
        )
        self.write("contracts/openapi.yaml", "openapi: 3.0.0\n")
        self.write("repo-api/contracts/openapi.yaml", "openapi: 3.1.0\n")
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "contracts-not-copied")["errors"]
        self.assertTrue(any("复制副本" in error for error in errors), errors)

    def _registry_text(self, body):
        return (
            "version: 1\n"
            "project: demo\n"
            "source: workitem\n"
            "prd: docs/prd-index.md\n"
            "governance_repo: ORDER-GOV\n"
            "repos:\n"
            f"{body}"
            "feat_map: docs/specs/FEAT-MAP.md\n"
            "change_set:\n"
            "  prefix: CS\n"
            '  trailer: "Change-Set:"\n'
        )

    # -- rule 4: prd-single-source --------------------------------------

    def test_rule_prd_single_source_workitem_passes(self):
        self.write("docs/prd-index.md", "# index\n")
        payload = repo_module.check_repos(self.root)
        self.assertTrue(self.rule(payload, "prd-single-source")["ok"])

    def test_rule_prd_single_source_workitem_fails_with_prd_body(self):
        self.write("docs/prd.md", "# PRD body\n")
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "prd-single-source")["errors"]
        self.assertTrue(any("source=workitem" in error for error in errors), errors)

    def test_rule_prd_single_source_repo_passes(self):
        self.write_registry(
            BASE_REPOS,
            source="repo",
            prd="prd.md",
        )
        self.write("prd.md", "# PRD\n")
        payload = repo_module.check_repos(self.root)
        self.assertTrue(
            self.rule(payload, "prd-single-source")["ok"],
            self.rule(payload, "prd-single-source")["errors"],
        )

    def test_rule_prd_single_source_repo_fails_without_governance_prd(self):
        self.write_registry(
            BASE_REPOS,
            source="repo",
            prd="prd.md",
        )
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "prd-single-source")["errors"]
        self.assertTrue(any("缺少" in error for error in errors), errors)

    # -- rule 5: feat-map-exists ----------------------------------------

    def test_rule_feat_map_exists_passes(self):
        self.write_spec("SPEC-ORDER-API-001")
        self.write_feat_map(
            "# FEAT Map\n\n"
            "| FEAT | Repo | Spec |\n"
            "| --- | --- | --- |\n"
            "| FEAT-ORDER-001 | ORDER-API | SPEC-ORDER-API-001 |\n"
        )
        payload = repo_module.check_repos(self.root)
        self.assertTrue(
            self.rule(payload, "feat-map-exists")["ok"],
            self.rule(payload, "feat-map-exists")["errors"],
        )

    def test_rule_feat_map_exists_fails_when_file_missing(self):
        (self.root / "docs" / "specs" / "FEAT-MAP.md").unlink()
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "feat-map-exists")["errors"]
        self.assertTrue(any("feat_map" in error for error in errors), errors)

    def test_rule_feat_map_exists_fails_with_incomplete_row(self):
        self.write_feat_map(
            "# FEAT Map\n\n"
            "| FEAT | Repo | Spec |\n"
            "| --- | --- | --- |\n"
            "| FEAT-ORDER-001 | ORDER-API |  |\n"
        )
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "feat-map-exists")["errors"]
        self.assertTrue(any("FEAT-ORDER-001" in error for error in errors), errors)

    # -- rule 6: id-prefix ----------------------------------------------

    def test_rule_id_prefix_passes(self):
        self.write_spec("SPEC-ORDER-API-001")
        self.write_spec("SPEC-ORDER-GOV-001")
        payload = repo_module.check_repos(self.root)
        self.assertTrue(
            self.rule(payload, "id-prefix")["ok"],
            self.rule(payload, "id-prefix")["errors"],
        )

    def test_rule_id_prefix_fails_for_unregistered_prefix(self):
        self.write_spec("SPEC-PAY-001")
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "id-prefix")["errors"]
        self.assertTrue(any("SPEC-PAY-001" in error for error in errors), errors)

    # -- Change-Set ------------------------------------------------------

    def _cross_repo_workspace(self):
        (self.root / "docs" / "specs" / "FEAT-MAP.md").unlink()
        self.write(
            "repos.yaml",
            self._registry_text(
                """  - id: GOV
    role: governance
    topology: monorepo
    path: gov
    allow_business_code: false

  - id: A
    role: business
    topology: monorepo
    path: repo-a
    exempt: null

  - id: B
    role: business
    topology: monorepo
    path: repo-b
    exempt: null
"""
            ).replace(
                "feat_map: docs/specs/FEAT-MAP.md",
                "feat_map: FEAT-MAP.md",
            ),
        )
        self.write("FEAT-MAP.md", "# FEAT Map\n\n| FEAT | Repo | Spec |\n| --- | --- | --- |\n")
        self.write("gov/docs/index.md", "# gov\n")
        self.write("repo-a/.gitkeep", "")
        self.write("repo-b/.gitkeep", "")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "repo@example.com")
        self.git("config", "user.name", "Repo Test")
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-qm", "init").returncode, 0)
        self.git("checkout", "-qb", "feature")

    def test_change_set_missing_trailer_fails_for_cross_repo_batch(self):
        self._cross_repo_workspace()
        self.write("repo-a/a.py", "a = 1\n")
        self.write("repo-b/b.py", "b = 1\n")
        self.git("add", "-A")
        self.assertEqual(
            self.git("commit", "-qm", "feat(x): cross repo").returncode, 0
        )
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "change-set")["errors"]
        self.assertTrue(any("Change-Set" in error for error in errors), errors)

    def test_change_set_same_batch_passes(self):
        self._cross_repo_workspace()
        self.write("repo-a/a.py", "a = 1\n")
        self.write("repo-b/b.py", "b = 1\n")
        self.git("add", "-A")
        self.assertEqual(
            self.git(
                "commit",
                "-qm",
                "feat(x): cross repo\n\nChange-Set: CS-2026-001",
            ).returncode,
            0,
        )
        payload = repo_module.check_repos(self.root)
        self.assertTrue(
            self.rule(payload, "change-set")["ok"],
            self.rule(payload, "change-set")["errors"],
        )
        self.assertEqual(payload["change_set"]["trailers"], ["CS-2026-001"])

    def test_change_set_inconsistent_batch_fails(self):
        self._cross_repo_workspace()
        self.write("repo-a/a.py", "a = 1\n")
        self.git("add", "-A")
        self.assertEqual(
            self.git(
                "commit",
                "-qm",
                "feat(x): repo a\n\nChange-Set: CS-2026-001",
            ).returncode,
            0,
        )
        self.write("repo-b/b.py", "b = 1\n")
        self.git("add", "-A")
        self.assertEqual(
            self.git(
                "commit",
                "-qm",
                "feat(x): repo b\n\nChange-Set: CS-2026-002",
            ).returncode,
            0,
        )
        payload = repo_module.check_repos(self.root)
        errors = self.rule(payload, "change-set")["errors"]
        self.assertTrue(any("不一致" in error for error in errors), errors)

    def test_commit_message_requires_trailer_for_multiple_repos(self):
        self._cross_repo_workspace()
        errors = repo_module.commit_message_errors(
            self.root,
            "feat(x): cross repo",
            changed_paths=["repo-a/a.py", "repo-b/b.py"],
        )
        self.assertTrue(any("Change-Set" in error for error in errors), errors)
        ok = repo_module.commit_message_errors(
            self.root,
            "feat(x): cross repo\n\nChange-Set: CS-2026-001",
            changed_paths=["repo-a/a.py", "repo-b/b.py"],
        )
        self.assertEqual(ok, [])


class MultiRepoInitDoctorTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "target"
        self.root.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_init_multi_repo_generates_self_consistent_template(self):
        env = os.environ.copy()
        env.setdefault("PYTHONIOENCODING", "utf-8")
        init = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "init",
                "--target",
                str(self.root),
                "--multi-repo",
                "--no-hooks",
                "--no-agent",
                "--no-skill",
                "--json",
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        self.assertEqual(init.returncode, 0, init.stderr)
        payload = json.loads(init.stdout)
        self.assertTrue(payload["ok"], payload["errors"])
        self.assertTrue((self.root / "repos.yaml").is_file())
        self.assertTrue((self.root / "docs" / "specs" / "FEAT-MAP.md").is_file())
        checked = subprocess.run(
            [
                sys.executable,
                "-m",
                "sdd",
                "--root",
                str(self.root),
                "repos",
                "check",
                "--json",
            ],
            cwd=KIT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        result = json.loads(checked.stdout)
        self.assertTrue(result["ok"], result["errors"])

    def test_doctor_warns_multi_repo_structure_without_repos_yaml(self):
        (self.root / "sdd").mkdir()
        (self.root / "sdd" / "config.json").write_text(
            json.dumps({"project": "multi-demo", "test_commands": ["x"]}),
            encoding="utf-8",
        )
        (self.root / "sdd" / "VERSION").write_text("1.0.0\n", encoding="utf-8")
        (self.root / "sdd" / "manifest.json").write_text(
            json.dumps({"version": "1.0.0", "files": {}}), encoding="utf-8"
        )
        (self.root / "sdd" / "__main__.py").write_text("", encoding="utf-8")
        (self.root / "sdd" / "context" / "services" / "api").mkdir(parents=True)
        (self.root / "sdd" / "context" / "services" / "worker").mkdir()
        check = next(
            item
            for item in run_doctor(self.root)["checks"]
            if item["id"] == "multi-repo"
        )
        self.assertEqual(check["status"], "warning")
        self.assertIn("repos.yaml", check["message"])
        self.assertIn("init --multi-repo", check["fix"])
