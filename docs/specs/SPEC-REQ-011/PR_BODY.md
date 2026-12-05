# fix(ci): 浅克隆下 check --check-git 无法解析 merge-base

Closes #74

## Spec

- Spec ID：`SPEC-REQ-011`
- 工作项：`SDD-GH-074`
- Spec：`docs/specs/SPEC-REQ-011/spec.md`
- 设计：`docs/specs/SPEC-REQ-011/design.md`
- 任务：`docs/specs/SPEC-REQ-011/tasks.md`
- 验证：`docs/specs/SPEC-REQ-011/verification.md`

## Spec Items

- FR-001：CI `test` job 提供可计算 merge-base 的完整 Git 历史。
- FR-002：保持 `--check-git` 的失败条件和审计强度不变。
- FR-003：缺 merge-base 时错误信息补充 CI 完整历史提示。
- FR-004：受保护文件修改时同步版本与 manifest。
- AC-001-1、AC-001-2、AC-002-1、AC-002-2、AC-002-3、AC-003-1、AC-004-1。

## Change Summary

- `test` job 的 checkout 增加 `fetch-depth: 0`，并加注释说明 `--check-git` 需要 merge-base
  历史，避免后续被改回浅克隆。
- 缺 merge-base 错误保留原句，追加“CI 需完整历史（checkout 设 fetch-depth: 0）”。
- 新增工作流契约断言与缺失 `origin/main` 后补齐引用的恢复测试。
- 版本升至 0.14.8，同步 `sdd/VERSION`、`sdd/__init__.py`、引擎 `VERSION`、
  `install.ps1`、`pyproject.toml`、README/GUIDE/site，并重生成 `sdd/manifest.json`。
- 未改变 merge-base 解析顺序，未放宽 `--check-git` 校验。

## AC Verification

| AC | 验证结果 |
|---|---|
| AC-001-1 | `tests.test_ci_contract.CiWorkflowTests.test_ci_workflow_runs_sdd_checks` 通过，断言 `fetch-depth: 0` 与原因注释 |
| AC-001-2 | 工作流契约测试通过；PR CI 的 test 3.11/3.12 待本次 PR 验证 |
| AC-002-1 | 完整历史审计行为不变；全量测试通过 |
| AC-002-2 | 缺基线仍返回非零错误，`CommitAuditTests#test_missing_merge_base_reports_error` 通过 |
| AC-002-3 | 缺失 `origin/main` 后补齐引用恢复，`CommitAuditTests#test_clone_without_origin_main_recovers_after_fetch` 通过 |
| AC-003-1 | 错误信息包含 `fetch-depth: 0`，单测通过 |
| AC-004-1 | `test_release_metadata_and_ci_contract`、`verify-core`、`verify-agent` 通过 |

### 本地验证

```text
python -m sdd verify --spec SPEC-REQ-011
-> exit 0；python -m unittest discover -s tests -v 通过
   run_id 20261205T202915101372-29592，耗时 794729 ms

python -m sdd check --all --stage ci --check-git
-> exit 0（本地完整仓库）
```

### 浅克隆复现（临时副本）

删除副本的 `main` / `origin/main` 引用后，模拟 CI 无主干引用：

```text
python -m sdd check --all --stage ci --check-git
-> exit 1
   无法确定 merge-base；需要 origin/main、main 或 master 之一；
   CI 需完整历史（checkout 设 fetch-depth: 0）
```

在同一副本建立主干引用后复跑：

```text
git fetch --no-tags origin '+refs/heads/main:refs/remotes/origin/main'
-> exit 0（origin/main 已创建）

python -m sdd check --all --stage ci --check-git
-> exit 0
```

### 待 CI 确认

- test 3.11 / 3.12 全绿。
- security 与 install.ps1 smoke 全绿。
- mergeable=CLEAN。

未合并 PR，未推送 `main`。
