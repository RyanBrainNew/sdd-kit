# 为旧版本初始化的项目提供一次性升级路径任务清单（Tasks）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-010 |
| 关联Spec | `docs/specs/SPEC-REQ-010/spec.md` |
| 关联Design | `docs/specs/SPEC-REQ-010/design.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05 |
| 状态 | Draft |

## 2. 任务清单

| Task ID | 任务描述 | 关联FR/AC | 依赖Task | 并行标识 | 验收标准 | 单元测试类/方法 | 单Task测试命令 | 状态 | Commit SHA |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | 实现 `sdd upgrade` 的版本判定、核心覆盖、config 递归补缺、AGENTS 置顶和 dry-run 差异计划 | FR-001；FR-002；FR-003；FR-004；FR-006；AC-001-1、AC-001-2、AC-001-3、AC-001-4、AC-002-1、AC-002-3、AC-003-1、AC-003-2、AC-003-3、AC-004-1、AC-004-2、AC-006-1、AC-006-2 | None | S | 低版本升级成功；同版本幂等；高版本拒绝；Spec/report/runtime 和业务文件不变；config 保留用户值；AGENTS 首行是托管块；dry-run 不写盘 | `UpgradeCliTest#test_upgrade_legacy_workspace`、`UpgradeCliTest#test_second_upgrade_is_idempotent`、`UpgradeCliTest#test_reject_newer_repository`、`UpgradeCliTest#test_reject_uninitialized_target`、`UpgradeCliTest#test_upgrade_adds_new_core_modules`、`UpgradeCliTest#test_upgrade_preserves_specs_reports_runtime`、`UpgradeCliTest#test_upgrade_preserves_config_user_values`、`UpgradeCliTest#test_upgrade_merges_nested_defaults`、`UpgradeCliTest#test_dry_run_changes_nothing`、`UpgradeCliTest#test_upgrade_moves_agents_block_to_top`、`UpgradeCliTest#test_upgrade_does_not_touch_business_files` | `python -m unittest tests.test_upgrade.UpgradeCliTest -v` | Done | 59b59a7 |
| T-002 | 刷新 hooks、布局、PRD 索引与忽略规则，重建 manifest 并接入 verify-core/verify-agent | FR-002；FR-006；FR-007；AC-002-2、AC-002-4、AC-006-3、AC-007-1 | T-001 | S | pre-push 存在且三条 hooks 来自新模板；缺失 PRD 索引和 .gitignore 被创建；第二次升级无动作；升级后 doctor 0 error | `UpgradeCliTest#test_upgrade_refreshes_hooks`、`UpgradeCliTest#test_upgrade_creates_prd_index_and_gitignore`、`UpgradeCliTest#test_upgraded_workspace_passes_doctor` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_refreshes_hooks -v` | Done | 6f583d0 |
| T-003 | 复用入口安装逻辑，按 agent 目录与宿主环境刷新 skill/命令并保护用户改动 | FR-005；AC-005-1、AC-005-2、AC-005-3 | T-001 | S | 已有目录入口更新；环境命中时创建入口；用户改过的托管块 preserved | `UpgradeCliTest#test_upgrade_refreshes_existing_agent_entry`、`UpgradeCliTest#test_upgrade_installs_env_detected_agent`、`UpgradeCliTest#test_upgrade_preserves_user_modified_entry` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_refreshes_existing_agent_entry -v` | Done | 5e6728b |
| T-004 | 在 README 与完整指南增加“升级已接入的项目”章节，含 dry-run 与回滚建议 | FR-007；AC-007-2 | None | P | 两份文档都包含 `sdd upgrade`、`--dry-run`、保留项和回滚步骤 | `UpgradeDocumentationTest#test_upgrade_documented` | `python -m unittest tests.test_upgrade.UpgradeDocumentationTest.test_upgrade_documented -v` | Done | 5b86ffe |
| T-005 | 版本 bump 到 0.14.7、重生成 manifest 并跑全量门禁与 0.11.2 夹具实测 | FR-007；AC-007-3 | T-001, T-002, T-003, T-004 | S | VERSION、pyproject、install.ps1、site、README/GUIDE 与 manifest 一致；全量门禁通过 | `GateBoundaryTests#test_release_metadata_and_ci_contract` | `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract -v` | Done | bec7e43 |

字段规则：

- Task ID 采用 `T-xxx`，在当前 Spec 内唯一。
- 状态仅允许 `Todo`、`In Progress`、`Done`。
- 并行标识仅允许 `P` 或 `S`；依赖为空时必须填写 `None`。
- 一个 Task 必须能够在一次实现会话中独立完成并验证。
- 一个 Task 必须对应一个最终本地代码 Commit；创建 Commit 后回填真实 Commit SHA。

## 3. AC—Task—单元测试映射

| AC ID | 覆盖Task | 测试类/方法 | 测试命令/选择器 | 预期结果 | Gate 4实际结果 |
|---|---|---|---|---|---|
| AC-001-1 | T-001 | `UpgradeCliTest#test_upgrade_legacy_workspace` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_legacy_workspace -v` | 0.11.2 夹具升级到 0.14.7 且退出 0 | 未执行 |
| AC-001-2 | T-001 | `UpgradeCliTest#test_second_upgrade_is_idempotent` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_second_upgrade_is_idempotent -v` | 第二次 latest=true、actions 为空、文件不变 | 未执行 |
| AC-001-3 | T-001 | `UpgradeCliTest#test_reject_newer_repository` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_reject_newer_repository -v` | 退出 1，错误含 9.9.9 与当前版本，无写入 | 未执行 |
| AC-001-4 | T-001 | `UpgradeCliTest#test_reject_uninitialized_target` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_reject_uninitialized_target -v` | 退出 1，错误提示 sdd init | 未执行 |
| AC-002-1 | T-001 | `UpgradeCliTest#test_upgrade_adds_new_core_modules` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_adds_new_core_modules -v` | doctor.py/skills.py 存在，verify_core 无错误 | 未执行 |
| AC-002-2 | T-002 | `UpgradeCliTest#test_upgrade_refreshes_hooks` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_refreshes_hooks -v` | 三条 hook 内容等于新模板 | 未执行 |
| AC-002-3 | T-001 | `UpgradeCliTest#test_upgrade_preserves_specs_reports_runtime` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_preserves_specs_reports_runtime -v` | Spec/report/runtime 字节不变 | 未执行 |
| AC-002-4 | T-002 | `UpgradeCliTest#test_second_upgrade_is_idempotent` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_second_upgrade_is_idempotent -v` | 第二次无动作且摘要不变 | 未执行 |
| AC-003-1 | T-001 | `UpgradeCliTest#test_upgrade_preserves_config_user_values` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_preserves_config_user_values -v` | project/test_commands 保留，commit_msg_mode 补 strict | 未执行 |
| AC-003-2 | T-001 | `UpgradeCliTest#test_upgrade_merges_nested_defaults` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_merges_nested_defaults -v` | 自定义键与已有 gates 值保留，缺键补齐 | 未执行 |
| AC-003-3 | T-001 | `UpgradeCliTest#test_dry_run_changes_nothing` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_dry_run_changes_nothing -v` | dry-run 后 config 字节不变 | 未执行 |
| AC-004-1 | T-001 | `UpgradeCliTest#test_upgrade_moves_agents_block_to_top` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_moves_agents_block_to_top -v` | AGENTS 首行是托管块开始标记 | 未执行 |
| AC-004-2 | T-001 | `UpgradeCliTest#test_second_upgrade_is_idempotent` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_second_upgrade_is_idempotent -v` | 第二次 AGENTS 字节不变 | 未执行 |
| AC-005-1 | T-003 | `UpgradeCliTest#test_upgrade_refreshes_existing_agent_entry` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_refreshes_existing_agent_entry -v` | .claude skill 与命令入口存在 | 未执行 |
| AC-005-2 | T-003 | `UpgradeCliTest#test_upgrade_installs_env_detected_agent` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_installs_env_detected_agent -v` | CODEX_THREAD_ID 命中后 .codex 入口存在 | 未执行 |
| AC-005-3 | T-003 | `UpgradeCliTest#test_upgrade_preserves_user_modified_entry` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_preserves_user_modified_entry -v` | 入口出现在 preserved 且内容不变 | 未执行 |
| AC-006-1 | T-001 | `UpgradeCliTest#test_dry_run_changes_nothing` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_dry_run_changes_nothing -v` | git status 前后一致，含计划路径 | 未执行 |
| AC-006-2 | T-001 | `UpgradeCliTest#test_upgrade_does_not_touch_business_files` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_does_not_touch_business_files -v` | 业务文件字节不变，变更路径受白名单约束 | 未执行 |
| AC-006-3 | T-002 | `UpgradeCliTest#test_upgrade_creates_prd_index_and_gitignore` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_creates_prd_index_and_gitignore -v` | prd-index 与 .gitignore 存在且再次升级不重复 | 未执行 |
| AC-007-1 | T-002 | `UpgradeCliTest#test_upgraded_workspace_passes_doctor` | `python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgraded_workspace_passes_doctor -v` | 升级并提交后 doctor errors=0 | 未执行 |
| AC-007-2 | T-004 | `UpgradeDocumentationTest#test_upgrade_documented` | `python -m unittest tests.test_upgrade.UpgradeDocumentationTest.test_upgrade_documented -v` | README/GUIDE 含 upgrade、dry-run、回滚 | 未执行 |
| AC-007-3 | T-005 | `GateBoundaryTests#test_release_metadata_and_ci_contract` | `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract -v` | 版本与 manifest 一致 | 未执行 |

映射规则：

- 必须覆盖 `spec.md` 中的全部适用 AC，不得增加不存在的 AC。
- 每条 AC 至少关联一个 Task 和一个具体测试类/方法。
- 同一测试覆盖多个 AC 时必须逐条登记。
- Gate 4 只有在测试真实存在、已执行且通过时，才能标记为“通过”。

## 4. 依赖图

```mermaid
flowchart LR
    T001["T-001"]
    T002["T-002"]
    T003["T-003"]
    T004["T-004"]
    T005["T-005"]
    T001 --> T002
    T001 --> T003
    T001 --> T005
    T002 --> T005
    T003 --> T005
    T004 --> T005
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

T-001 → T-002 / T-003 → T-004 → T-005。T-002 与 T-003 可在 T-001 后并行，T-004 可独立进行。

全部 Task 完成后执行全量单元测试、逐 AC 验证和 Gate 5。

## 6. 全量单元测试记录

| 测试命令 | 退出码 | 执行数 | 通过数 | 失败数 | 跳过数 | 结果 |
|---|---:|---:|---:|---:|---:|---|
| `python -m unittest discover -s tests -v` | 未执行 | 0 | 0 | 0 | 0 | 未执行 |

## 7. 自检清单（评审辅助，不作Gate依据）

- [x] Spec ID 及 Spec/Design 引用有效且一致。
- [x] Task ID 唯一，字段完整，状态值和并行标识合法。
- [x] 每个 Task 可独立实现、独立单测并对应一个本地 Commit。
- [x] 全部 FR/AC 均已映射到 Task，不存在孤儿 AC。
- [x] 每条 AC 均已映射到具体测试类/方法和可执行命令。
- [x] 所有依赖 Task 真实存在，依赖图无环，并行标识无冲突。

## 8. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-05 | 1.0.0 | 初始版本 | SDD Agent |
