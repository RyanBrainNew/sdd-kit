# CI 浅克隆导致 Spec PR 在 PR_READY 必红任务清单（Tasks）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-011 |
| 关联Spec | `docs/specs/SPEC-REQ-011/spec.md` |
| 关联Design | `docs/specs/SPEC-REQ-011/design.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T19:15:06+08:00 |
| 状态 | Done |

## 2. 任务清单

| Task ID | 任务描述 | 关联FR/AC | 依赖Task | 并行标识 | 验收标准 | 单元测试类/方法 | 单Task测试命令 | 状态 | Commit SHA |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | test job 检出完整历史，保留原因注释，并强化工作流契约测试 | FR-001；AC-001-1；AC-001-2 | None | P | checkout 配置含 `fetch-depth: 0`，附近注释说明 merge-base 需要完整历史 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` | `python -m unittest tests.test_ci_contract -v` | Done | d764037 |
| T-002 | 缺 merge-base 文案增加 CI 完整历史提示，并覆盖完整仓库、缺基线、depth-1 克隆行为 | FR-002；FR-003；AC-002-1；AC-002-2；AC-002-3；AC-003-1 | None | P | 原失败条件不变；错误含 `fetch-depth: 0`；depth-1 fetch 后通过 | `CommitAuditTests#test_missing_merge_base_reports_error` | `python -m unittest tests.test_trace.CommitAuditTests -v` | Done | 100c514 |
| T-003 | 升版本到 0.14.8，同步版本引用、文档并重生成 manifest | FR-004；AC-004-1 | T-001,T-002 | S | VERSION、引擎、安装器、pyproject、发布文档一致；manifest 哈希匹配 | `GateBoundaryTests#test_release_metadata_and_ci_contract` | `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract tests.test_install_script -v` | Done | 9c6912a |

字段规则：

- Task ID 采用 `T-xxx`，在当前 Spec 内唯一。
- 状态仅允许 `Todo`、`In Progress`、`Done`。
- 并行标识仅允许 `P` 或 `S`；依赖为空时必须填写 `None`。
- 一个 Task 必须能够在一次实现会话中独立完成并验证。
- 一个 Task 必须对应一个最终本地代码 Commit；创建 Commit 后回填真实 Commit SHA。

## 3. AC—Task—单元测试映射

| AC ID | 覆盖Task | 测试类/方法 | 测试命令/选择器 | 预期结果 | Gate 4实际结果 |
|---|---|---|---|---|---|
| AC-001-1 | T-001 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` | `python -m unittest tests.test_ci_contract -v` | 检出配置与注释断言通过 | 通过 |
| AC-001-2 | T-001 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` | `python -m unittest tests.test_ci_contract -v` | test job 具备完整历史；PR CI 两版本通过 | 本地通过；PR CI 待验证 |
| AC-002-1 | T-002 | `CommitAuditTests#test_merge_commit_is_skipped` | `python -m unittest tests.test_trace.CommitAuditTests -v` | 完整历史审计行为不变 | 通过 |
| AC-002-2 | T-002 | `CommitAuditTests#test_missing_merge_base_reports_error` | `python -m unittest tests.test_trace.CommitAuditTests -v` | 缺基线仍失败 | 通过 |
| AC-002-3 | T-002 | `CommitAuditTests#test_clone_without_origin_main_recovers_after_fetch` | `python -m unittest tests.test_trace.CommitAuditTests -v` | fetch 前失败，fetch 后通过 | 通过 |
| AC-003-1 | T-002 | `CommitAuditTests#test_missing_merge_base_reports_error` | `python -m unittest tests.test_trace.CommitAuditTests -v` | 错误含 `fetch-depth: 0` | 通过 |
| AC-004-1 | T-003 | `GateBoundaryTests#test_release_metadata_and_ci_contract` | `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract -v` | 版本一致、manifest 哈希匹配 | 通过 |

映射规则：

- 必须覆盖 `spec.md` 中的全部适用 AC，不得增加不存在的 AC。
- 每条 AC 至少关联一个 Task 和一个具体测试类/方法。
- 同一测试覆盖多个 AC 时必须逐条登记。
- Gate 4 只有在测试真实存在、已执行且通过时，才能标记为“通过”。

## 4. 依赖图

```mermaid
flowchart LR
    T001["T-001 CI full history"]
    T002["T-002 diagnostics + git tests"]
    T003["T-003 version + manifest"]
    T001 --> T003
    T002 --> T003
```

## 5. 实施与提交顺序

```text
选择一个 Todo Task
→ 状态改为 In Progress
→ 实现代码和单元测试
→ 执行该 Task 的单元测试
→ 测试通过后状态改为 Done
→ 创建本地 Task Commit 并回填 SHA
→ 继续下一个 Task
```

全部 Task 完成后执行全量单元测试、逐 AC 验证和 Gate 5。

## 6. 全量单元测试记录

| 测试命令 | 退出码 | 执行数 | 通过数 | 失败数 | 跳过数 | 结果 |
|---|---:|---:|---:|---:|---:|---|
| `python -m unittest discover -s tests -v` | 0 | - | - | 0 | - | 通过（`sdd verify` run_id 20261205T202915101372-29592） |

## 7. 自检清单（评审辅助，不作Gate依据）

- [ ] Spec ID 及 Spec/Design 引用有效且一致。
- [ ] Task ID 唯一，字段完整，状态值和并行标识合法。
- [ ] 每个 Task 可独立实现、独立单测并对应一个本地 Commit。
- [ ] 全部 FR/AC 均已映射到 Task，不存在孤儿 AC。
- [ ] 每条 AC 均已映射到具体测试类/方法和可执行命令。
- [ ] 所有依赖 Task 真实存在，依赖图无环，并行标识无冲突。

## 8. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-05T19:15:06+08:00 | 1.0.0 | 初始版本 | SDD Agent |
