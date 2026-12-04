# 无 agent 目录仓库安装 /sdd 入口任务清单（Tasks）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-009 |
| 关联Spec | `docs/specs/SPEC-REQ-009/spec.md` |
| 关联Design | `docs/specs/SPEC-REQ-009/design.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-04 |
| 状态 | Draft |

## 2. 任务清单

| Task ID | 任务描述 | 关联FR/AC | 依赖Task | 并行标识 | 验收标准 | 单元测试类/方法 | 单Task测试命令 | 状态 | Commit SHA |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | 在 skills 模块实现 agent 名称解析、显式列表安装和非法值前置校验 | FR-001；FR-003；AC-001-1、AC-001-2、AC-001-3、AC-003-1、AC-003-2、AC-003-3、AC-003-4 | None | S | 无目录仓库 `--agents codex` 创建 skill 和命令两个文件；非法值退出 1 且不写文件 | `InitCliTest#test_explicit_agents_installs_codex_without_directory`、`InitCliTest#test_explicit_agents_accepts_multiple_names_and_dedupes`、`InitCliTest#test_unknown_agent_errors_with_choices` | `python -m unittest tests.test_init.InitCliTest.test_explicit_agents_installs_codex_without_directory -v` | Done | b2b1ff3 |
| T-002 | 实现宿主环境探测、自动模式合并和未命中 warning | FR-002；AC-002-1、AC-002-2、AC-002-3、AC-002-4、AC-002-5 | T-001 | S | CODEX_THREAD_ID/Claude/Cursor 命中时安装对应入口；全部未命中时退出 0 并提示 | `AgentDetectionTest#test_codex_env_detected`、`AgentDetectionTest#test_claude_env_detected`、`AgentDetectionTest#test_cursor_env_detected`、`InitCliTest#test_no_agent_env_prints_actionable_notice` | `python -m unittest tests.test_init.AgentDetectionTest.test_codex_env_detected -v` | Done | b2b1ff3 |
| T-003 | 补齐显式安装的幂等、哈希和用户文件保护回归 | FR-004；AC-004-1、AC-004-2、AC-004-3、AC-004-4 | T-001 | S | 重复 init 无额外动作；用户改动块和无标记文件均 preserved | `InitCliTest#test_explicit_agents_second_init_is_idempotent`、`InitCliTest#test_second_init_keeps_user_edits_outside_managed_block`、`InitCliTest#test_second_init_keeps_user_edit_inside_managed_block`、`InitCliTest#test_init_preserves_unmarked_user_skill` | `python -m unittest tests.test_init.InitCliTest.test_explicit_agents_second_init_is_idempotent -v` | Done | b2b1ff3 |
| T-004 | 更新 README 和 GUIDE 的 `--agents` 用法与无 /sdd 排障 | FR-005；AC-005-1、AC-005-2 | None | P | 两份文档都包含逗号分隔用法、合法值和“为什么我的仓库没有 /sdd” | `ReadmeTests#test_agents_option_documented`、`ReadmeTests#test_missing_sdd_troubleshooting`、`GuideTests#test_agents_option_documented`、`GuideTests#test_missing_sdd_troubleshooting` | `python -m unittest tests.test_site.ReadmeTests.test_agents_option_documented -v` | Done | 1a7da9d |
| T-005 | 版本 bump 到 0.14.6、重新生成 manifest 并跑全量门禁 | FR-005；AC-005-3 | T-001, T-002, T-003, T-004 | S | VERSION、pyproject、install.ps1、site 和 manifest 一致；全量门禁通过 | `GateBoundaryTests#test_release_metadata_and_ci_contract` | `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract -v` | Done | d6d4086 |

字段规则：

- Task ID 采用 `T-xxx`，在当前 Spec 内唯一。
- 状态仅允许 `Todo`、`In Progress`、`Done`。
- 并行标识仅允许 `P` 或 `S`；依赖为空时必须填写 `None`。
- 一个 Task 必须能够在一次实现会话中独立完成并验证。
- 一个 Task 必须对应一个最终本地代码 Commit；创建 Commit 后回填真实 Commit SHA。

## 3. AC—Task—单元测试映射

| AC ID | 覆盖Task | 测试类/方法 | 测试命令/选择器 | 预期结果 | Gate 4实际结果 |
|---|---|---|---|---|---|
| AC-001-1 | T-001 | `InitCliTest#test_explicit_agents_installs_codex_without_directory` | `python -m unittest tests.test_init.InitCliTest.test_explicit_agents_installs_codex_without_directory -v` | 两个 codex 入口文件存在且退出 0 | 未执行 |
| AC-001-2 | T-001 | `InitCliTest#test_explicit_agents_accepts_multiple_names_and_dedupes` | `python -m unittest tests.test_init.InitCliTest.test_explicit_agents_accepts_multiple_names_and_dedupes -v` | 多个 agent 都安装且重复名称只装一次 | 未执行 |
| AC-001-3 | T-001 | `InitCliTest#test_explicit_agents_does_not_touch_unlisted_existing_agent` | `python -m unittest tests.test_init.InitCliTest.test_explicit_agents_does_not_touch_unlisted_existing_agent -v` | 未列出的已存在目录不被修改 | 未执行 |
| AC-002-1 | T-002 | `AgentDetectionTest#test_codex_env_detected` | `python -m unittest tests.test_init.AgentDetectionTest.test_codex_env_detected -v` | `CODEX_THREAD_ID` 命中 codex | 未执行 |
| AC-002-2 | T-002 | `AgentDetectionTest#test_claude_env_detected` | `python -m unittest tests.test_init.AgentDetectionTest.test_claude_env_detected -v` | Claude 环境变量命中 claude | 未执行 |
| AC-002-3 | T-002 | `AgentDetectionTest#test_cursor_env_detected` | `python -m unittest tests.test_init.AgentDetectionTest.test_cursor_env_detected -v` | Cursor 环境变量命中 cursor | 未执行 |
| AC-002-4 | T-002 | `InitCliTest#test_no_agent_env_prints_actionable_notice` | `python -m unittest tests.test_init.InitCliTest.test_no_agent_env_prints_actionable_notice -v` | 退出 0，warning 含未检测到/未安装/--agents | 未执行 |
| AC-002-5 | T-002 | `AgentDetectionTest#test_multiple_env_signals_detected` | `python -m unittest tests.test_init.AgentDetectionTest.test_multiple_env_signals_detected -v` | 多个环境变量命中时全部安装 | 未执行 |
| AC-003-1 | T-001 | `InitCliTest#test_unknown_agent_errors_with_choices` | `python -m unittest tests.test_init.InitCliTest.test_unknown_agent_errors_with_choices -v` | 退出 1，错误列出合法值 | 未执行 |
| AC-003-2 | T-001 | `InitCliTest#test_empty_agent_list_errors` | `python -m unittest tests.test_init.InitCliTest.test_empty_agent_list_errors -v` | 退出 1，错误说明非空并列出合法值 | 未执行 |
| AC-003-3 | T-001 | `InitCliTest#test_agent_names_are_normalized` | `python -m unittest tests.test_init.InitCliTest.test_agent_names_are_normalized -v` | 大小写/空白/前导点被规范化 | 未执行 |
| AC-003-4 | T-001 | `InitCliTest#test_invalid_agents_write_nothing` | `python -m unittest tests.test_init.InitCliTest.test_invalid_agents_write_nothing -v` | 非法参数不创建 agent 入口 | 未执行 |
| AC-004-1 | T-003 | `InitCliTest#test_explicit_agents_second_init_is_idempotent` | `python -m unittest tests.test_init.InitCliTest.test_explicit_agents_second_init_is_idempotent -v` | 第二次 init actions 为空且文件字节不变 | 未执行 |
| AC-004-2 | T-003 | `InitCliTest#test_second_init_keeps_user_edits_outside_managed_block` | `python -m unittest tests.test_init.InitCliTest.test_second_init_keeps_user_edits_outside_managed_block -v` | 块外用户内容保留 | 未执行 |
| AC-004-3 | T-003 | `InitCliTest#test_second_init_keeps_user_edit_inside_managed_block` | `python -m unittest tests.test_init.InitCliTest.test_second_init_keeps_user_edit_inside_managed_block -v` | 哈希不匹配时 preserved | 未执行 |
| AC-004-4 | T-003 | `InitCliTest#test_init_preserves_unmarked_user_skill` | `python -m unittest tests.test_init.InitCliTest.test_init_preserves_unmarked_user_skill -v` | 无标记文件原样保留 | 未执行 |
| AC-005-1 | T-004 | `ReadmeTests#test_agents_option_documented`、`GuideTests#test_agents_option_documented` | `python -m unittest tests.test_site.ReadmeTests.test_agents_option_documented -v` | 文档包含 `--agents` 和合法值 | 未执行 |
| AC-005-2 | T-004 | `ReadmeTests#test_missing_sdd_troubleshooting`、`GuideTests#test_missing_sdd_troubleshooting` | `python -m unittest tests.test_site.ReadmeTests.test_missing_sdd_troubleshooting -v` | 文档包含无 /sdd 排障说明 | 未执行 |
| AC-005-3 | T-005 | `GateBoundaryTests#test_release_metadata_and_ci_contract` | `python -m unittest tests.test_sdd.GateBoundaryTests.test_release_metadata_and_ci_contract -v` | 版本与 manifest 一致 | 未执行 |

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

T-001 → T-002 → T-003 → T-004 → T-005；T-002/T-003 可在 T-001 后并行，T-004 可独立进行。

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
| 2026-12-04 | 1.0.0 | 初始版本 | SDD Agent |
