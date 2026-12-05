# CI 浅克隆导致 Spec PR 在 PR_READY 必红验证报告

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-011 |
| 工作项 ID | SDD-GH-074 |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05 |
| 验证时间 | 2026-12-05 |

## 2. 命令

以下命令均在仓库根目录
`C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\sevengill`
执行，并通过 `sdd verify` 或实际进程退出码记录。

| 命令 | 退出码 | 结果 |
|---|---:|---|
| `python -m sdd verify --spec SPEC-REQ-011` | 0 | 全量 `python -m unittest discover -s tests -v` 通过；run_id `20261205T202915101372-29592`，耗时 794729 ms |
| `python -m unittest tests.test_ci_contract -v` | 0 | Ran 1 test, OK |
| `python -m unittest tests.test_trace.CommitAuditTests -v` | 0 | Ran 5 tests, OK |
| `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract tests.test_install_script -v` | 0 | Ran 13 tests, OK |
| `python -m unittest tests.test_site -v` | 0 | Ran 35 tests, OK |

结构化命令证据：

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:/Users/Administrator.SC-202402081735/orca/workspaces/sdd-kit/sevengill`
- Exit: `0`
- Head: `9c6912a`
- Plan-Hash: `f3adad2fe6cbd0892f7ac021e0c1413af0c4c9feeb90cd2b7f193a9b65baa7ef`
- At: `2026-12-05T20:29:15+08:00`

## 3. 结果

- `test` job 的 checkout 已设置 `fetch-depth: 0`，并保留说明 merge-base 需要完整历史的注释；
  工作流契约测试通过。
- 缺 merge-base 的失败条件未改变；错误信息仍以“无法确定 merge-base”开头，并追加
  “CI 需完整历史（checkout 设 fetch-depth: 0）”。
- 缺失 `origin/main` 的副本在补齐主干引用后，`check_git` 返回空错误列表；
  对应测试 `CommitAuditTests#test_clone_without_origin_main_recovers_after_fetch` 通过。
- 版本升至 0.14.8；`sdd/VERSION`、`sdd/__init__.py`、引擎 `VERSION`、`install.ps1`、
  `pyproject.toml` 与 `sdd/manifest.json` 一致。
- 全量测试通过；本次 `sdd verify` 记录了真实退出码、时间、输出哈希和产物哈希。

Task 证据：

- T-001：工作流完整历史检出，commit `d764037`。
- T-002：缺基线提示与恢复测试，commit `100c514`。
- T-003：版本 0.14.8 与 manifest 重生成，commit `9c6912a`。

## 4. 未运行

- GitHub Actions 的 PR CI 尚未运行；PR 创建后核对 test 3.11/3.12、security 和
  install.ps1 smoke，并确认 mergeable=CLEAN。
- 未在本地执行一次真实 depth-1 仓库克隆；AC-002-3 由缺失主干引用的 Git 集成测试
  覆盖，PR 正文另附临时副本的失败/恢复命令输出。

## 5. AC 覆盖

| AC | 测试/证据 | 结果 |
|---|---|---|
| AC-001-1 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` 检查 `fetch-depth: 0` 与注释 | 通过 |
| AC-001-2 | 工作流契约测试；PR CI test 3.11/3.12 | 本地通过；PR CI 待验证 |
| AC-002-1 | `CommitAuditTests#test_merge_commit_is_skipped` 与全量测试 | 通过 |
| AC-002-2 | `CommitAuditTests#test_missing_merge_base_reports_error` | 通过 |
| AC-002-3 | `CommitAuditTests#test_clone_without_origin_main_recovers_after_fetch` | 通过 |
| AC-003-1 | `CommitAuditTests#test_missing_merge_base_reports_error` 断言 `fetch-depth: 0` | 通过 |
| AC-004-1 | `GateBoundaryTests#test_release_metadata_and_ci_contract`、`verify-core` | 通过 |

## 6. Gate 5 结论

PASS。残余风险：真实 GitHub Actions 检出是否自动保留 `origin/main` 需要由 PR CI 确认；
若仍缺失，Spec 已定义在 check 前显式 fetch 主干的回退方案。
