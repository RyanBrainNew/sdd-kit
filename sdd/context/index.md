# Context 知识索引

> 本文件由 `python -m sdd recall check --write-index` 生成，禁止手写。
> 条目按类型和 ID 排序；`*.example.md` / `*-example.md` 只作样例，不参与校验和注入。

## 条目

| ID | Type | Scope | Source | Verified | Status | Path |
| --- | --- | --- | --- | --- | --- | --- |
| PIT-0001 | pitfall | README.md, docs/STANDARD-CONFORMANCE.md, sdd/manifest.json, site/index.html, sdd/VERSION | retro 2026-11-29 | 2026-11-29 | active | sdd/context/pitfalls/PIT-0001.md |
| PIT-0002 | pitfall | README.md, tests/test_site.py | retro 2026-11-29 | 2026-11-29 | active | sdd/context/pitfalls/PIT-0002.md |
| PIT-0003 | pitfall | sdd/dashboard.py, sdd/view.py | retro 2026-11-29 | 2026-11-29 | active | sdd/context/pitfalls/PIT-0003.md |
| PIT-0004 | pitfall | sdd/scripts/recall.py, sdd/scripts/sdd.py, tests/test_recall.py | retro 2026-11-30 | 2026-11-30 | active | sdd/context/pitfalls/PIT-0004.md |
| PIT-0005 | pitfall | tests/test_recall.py | retro 2026-11-30 | 2026-11-30 | active | sdd/context/pitfalls/PIT-0005.md |
| PIT-0006 | pitfall | install.ps1, .github/workflows/release.yml, README.md, sdd/VERSION, tests/test_install_script.py | retro 2026-12-01 | 2026-12-01 | active | sdd/context/pitfalls/PIT-0006.md |
| PIT-0007 | pitfall | sdd/explorer.py, sdd/scripts/sdd.py, tests/test_explorer.py, docs/GUIDE.md | retro 2026-12-02 | 2026-12-02 | active | sdd/context/pitfalls/PIT-0007.md |
| PIT-0008 | pitfall | sdd/scripts/sdd.py, sdd/config.json, sdd/bootstrap.py, docs/GUIDE.md, tests/test_sdd.py | retro 2026-12-02 | 2026-12-02 | active | sdd/context/pitfalls/PIT-0008.md |
| PIT-0009 | pitfall | sdd/manifest.json, sdd/VERSION, sdd/__init__.py, sdd/scripts/sdd.py, tests/test_ci_contract.py, tests/test_sdd.py | retro 2026-12-03 | 2026-12-03 | active | sdd/context/pitfalls/PIT-0009.md |
| PIT-0010 | pitfall | tests/** | retro 2026-12-03 | 2026-12-03 | active | sdd/context/pitfalls/PIT-0010.md |
| PIT-0011 | pitfall | sdd/launcher.py, bin/sdd, bin/sdd.cmd, bin/sdd.ps1, install.ps1, pyproject.toml, sdd/scripts/sdd.py, tests/test_launcher.py, tests/test_install_script.py | retro 2026-12-05 | 2026-12-05 | active | sdd/context/pitfalls/PIT-0011.md |
| PIT-0012 | pitfall | .github/workflows/tests.yml, sdd/scripts/sdd.py, sdd/core.py, tests/test_sdd.py | retro 2026-12-05 | 2026-12-05 | active | sdd/context/pitfalls/PIT-0012.md |
| PIT-0013 | pitfall | sdd/scripts/sdd.py, sdd/core.py, sdd/doctor.py, .github/workflows/tests.yml, docs/specs/**/state.json, tests/test_sdd.py | retro 2026-12-06 | 2026-12-06 | active | sdd/context/pitfalls/PIT-0013.md |
| PIT-0014 | pitfall | install.ps1, tests/test_install_script.py, .github/workflows/tests.yml | retro 2026-12-09 | 2026-12-17 | active | sdd/context/pitfalls/PIT-0014.md |
| PIT-0015 | pitfall | sdd/scripts/sdd.py, sdd/hooks/**, sdd/bootstrap.py, sdd/cli.py, sdd/core.py, tests/test_hooks.py, tests/test_bootstrap.py, tests/test_sdd.py, docs/GUIDE.md, docs/STANDARD-CONFORMANCE.md, sdd/README.md | retro 2026-12-10 | 2026-12-10 | active | sdd/context/pitfalls/PIT-0015.md |
| PIT-0016 | pitfall | sdd/scripts/sdd.py, tests/test_sdd.py, tests/test_cli.py, docs/GUIDE.md, README.md | retro 2026-12-10 | 2026-12-10 | active | sdd/context/pitfalls/PIT-0016.md |
| PIT-0017 | pitfall | sdd/scripts/sdd.py, tests/test_sdd.py, docs/prd-index.md, docs/GUIDE.md | retro 2026-12-10 | 2026-12-10 | active | sdd/context/pitfalls/PIT-0017.md |
| PIT-0018 | pitfall | install.ps1, tests/test_install_script.py, .github/workflows/tests.yml | retro 2026-12-11 | 2026-12-11 | active | sdd/context/pitfalls/PIT-0018.md |
| PIT-0019 | pitfall | sdd/cli.py, sdd/core.py, sdd/scripts/sdd.py, sdd/hooks/commit-msg, sdd/hooks/pre-commit, sdd/hooks/pre-push, tests/test_cli.py, tests/test_hooks.py | retro 2026-12-11 | 2026-12-11 | active | sdd/context/pitfalls/PIT-0019.md |
| PIT-0020 | pitfall | sdd/core.py, sdd/cli.py, tests/test_cli.py, docs/GUIDE.md | retro 2026-12-11 | 2026-12-11 | active | sdd/context/pitfalls/PIT-0020.md |
| PIT-0021 | pitfall | install.ps1, tests/test_install_script.py, .github/workflows/tests.yml | retro 2026-12-17 | 2026-12-17 | active | sdd/context/pitfalls/PIT-0021.md |
| PIT-0022 | pitfall | install.ps1, tests/test_install_script.py, docs/GUIDE.md | retro 2026-12-17 | 2026-12-17 | active | sdd/context/pitfalls/PIT-0022.md |

## 样例

| ID | Type | Source | Path |
| --- | --- | --- | --- |
| CONV-0001 | convention | SPEC-DEVTOOLS-002#FR-003 | sdd/context/conventions/CONV-0001-example.md |
| PIT-0001 | pitfall | SPEC-DEVTOOLS-002#AC-003-3 | sdd/context/pitfalls/PIT-0001-example.md |
