# 在 agent 对话内完成 approve/merge 人工 Gate（一次性口令）任务清单（Tasks）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-012 |
| 关联Spec | `docs/specs/SPEC-REQ-012/spec.md` |
| 关联Design | `docs/specs/SPEC-REQ-012/design.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T22:15:13+08:00 |
| 状态 | Draft |

## 2. 任务清单

| Task ID | 任务描述 | 关联FR/AC | 依赖Task | 并行标识 | 验收标准 | 单元测试类/方法 | 单Task测试命令 | 状态 | Commit SHA |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | 实现一次性令牌签发/兑换核心，并为 approve 增加 request/confirm | FR-001；FR-002；FR-004；FR-005；AC-001-1；AC-001-3；AC-001-4；AC-002-1；AC-002-2；AC-002-3；AC-004-1；AC-004-2；AC-004-3；AC-004-4；AC-004-5；AC-005-1；AC-005-3 | None | P | request 不推进状态；confirm 到达 SPEC_READY 且审计字段完整；过期/重复/错 Spec/摘要变化均拒绝；旧 --human 通过 | `ChatApprovalTests#test_approve_request_returns_code_without_state_change`、`ChatApprovalTests#test_invalid_ttl_is_rejected`、`ChatApprovalTests#test_request_record_is_gitignored`、`ChatApprovalTests#test_approve_confirm_reaches_spec_ready`、`ChatApprovalTests#test_approve_confirm_records_chat_audit`、`ChatApprovalTests#test_confirm_keeps_human_evidence`、`ChatApprovalTests#test_unknown_code_is_rejected`、`ChatApprovalTests#test_expired_code_is_rejected`、`ChatApprovalTests#test_used_code_is_rejected`、`ChatApprovalTests#test_code_for_other_spec_is_rejected`、`ChatApprovalTests#test_digest_change_is_rejected`、`ChatApprovalTests#test_manual_actions_still_require_human_or_code`、`ChatApprovalTests#test_legacy_human_path_still_works` | `python -m unittest tests.test_chat_approval.ChatApprovalTests -v` | Done | 365154d |
| T-002 | 为 merge 增加 request/confirm 并复用令牌兑换 | FR-001；FR-003；AC-001-2；AC-003-1；AC-003-2；AC-003-3 | T-001 | S | merge request 不推进状态；confirm 到达 MERGED；审计字段完整；approve/merge 口令不能交叉使用 | `ChatApprovalTests#test_merge_request_binds_delivery_artifact`、`ChatApprovalTests#test_merge_confirm_reaches_merged`、`ChatApprovalTests#test_merge_confirm_records_chat_audit`、`ChatApprovalTests#test_code_cannot_cross_gates` | `python -m unittest tests.test_chat_approval.ChatApprovalTests -v` | Done | 8066aa6 |
| T-003 | 更新 /sdd 入口、AGENTS 托管块、提示词与只读边界测试 | FR-005；FR-006；AC-005-2；AC-006-1；AC-006-2；AC-006-3 | T-001 | S | 入口说明先 request、展示摘要与口令、等待回复再 confirm，不要让用户去终端；check/doctor 不受口令文件影响 | `ChatApprovalTests#test_check_and_doctor_ignore_approval_files`、`ChatApprovalTests#test_agent_entry_points_describe_chat_gate`、`ChatApprovalTests#test_request_output_is_paste_ready` | `python -m unittest tests.test_chat_approval.ChatApprovalTests -v` | Done | d6b4dab |
| T-004 | 更新 README/GUIDE、版本 0.15.0 与 manifest，并跑全量门禁 | FR-006；FR-007；AC-006-2；AC-007-1；AC-007-2 | T-001, T-002, T-003 | S | 文档含对话内确认与安全边界；版本/manifest 一致；全量单测与 verify/check 全绿 | `ChatApprovalTests#test_release_version_is_0150`、`CiWorkflowTests#test_ci_workflow_runs_sdd_checks` | `python -m unittest discover -s tests -v` | In Progress | — |

字段规则：

- Task ID 采用 `T-xxx`，在当前 Spec 内唯一。
- 状态仅允许 `Todo`、`In Progress`、`Done`。
- 并行标识仅允许 `P` 或 `S`；依赖为空时必须填写 `None`。
- 一个 Task 必须能够在一次实现会话中独立完成并验证。
- 一个 Task 必须对应一个最终本地代码 Commit；创建 Commit 后回填真实 Commit SHA。

## 3. AC—Task—单元测试映射

| AC ID | 覆盖Task | 测试类/方法 | 测试命令/选择器 | 预期结果 | Gate 4实际结果 |
|---|---|---|---|---|---|
| AC-001-1 | T-001 | `ChatApprovalTests#test_approve_request_returns_code_without_state_change` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_approve_request_returns_code_without_state_change` | 返回 code/digest/expires_at，状态仍为 DRAFT | 未执行 |
| AC-001-2 | T-002 | `ChatApprovalTests#test_merge_request_binds_delivery_artifact` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_merge_request_binds_delivery_artifact` | 绑定 PR_BODY 摘要，状态仍为 PR_READY | 未执行 |
| AC-001-3 | T-001 | `ChatApprovalTests#test_invalid_ttl_is_rejected` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_invalid_ttl_is_rejected` | 非法 TTL 非零失败，合法 TTL 生成未来过期时间 | 未执行 |
| AC-001-4 | T-001 | `ChatApprovalTests#test_request_record_is_gitignored` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_request_record_is_gitignored` | git check-ignore 覆盖审批目录 | 未执行 |
| AC-002-1 | T-001 | `ChatApprovalTests#test_approve_confirm_reaches_spec_ready` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_approve_confirm_reaches_spec_ready` | 状态变为 SPEC_READY 且 G0/G1 报告存在 | 未执行 |
| AC-002-2 | T-001 | `ChatApprovalTests#test_approve_confirm_records_chat_audit` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_approve_confirm_records_chat_audit` | channel=chat、审批人/证据/摘要/指纹齐全 | 未执行 |
| AC-002-3 | T-001 | `ChatApprovalTests#test_confirm_keeps_human_evidence` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_confirm_keeps_human_evidence` | evidence 保留人类原话 | 未执行 |
| AC-003-1 | T-002 | `ChatApprovalTests#test_merge_confirm_reaches_merged` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_merge_confirm_reaches_merged` | 状态变为 MERGED | 未执行 |
| AC-003-2 | T-002 | `ChatApprovalTests#test_merge_confirm_records_chat_audit` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_merge_confirm_records_chat_audit` | confirm_delivery 记录 channel/摘要/指纹 | 未执行 |
| AC-003-3 | T-002 | `ChatApprovalTests#test_code_cannot_cross_gates` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_code_cannot_cross_gates` | 交叉使用口令被拒绝 | 未执行 |
| AC-004-1 | T-001 | `ChatApprovalTests#test_unknown_code_is_rejected` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_unknown_code_is_rejected` | 不存在口令被拒绝，状态不变 | 未执行 |
| AC-004-2 | T-001 | `ChatApprovalTests#test_expired_code_is_rejected` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_expired_code_is_rejected` | 过期口令被拒绝，状态不变 | 未执行 |
| AC-004-3 | T-001 | `ChatApprovalTests#test_used_code_is_rejected` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_used_code_is_rejected` | 重复兑换被拒绝 | 未执行 |
| AC-004-4 | T-001 | `ChatApprovalTests#test_code_for_other_spec_is_rejected` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_code_for_other_spec_is_rejected` | Spec 不符被拒绝 | 未执行 |
| AC-004-5 | T-001 | `ChatApprovalTests#test_digest_change_is_rejected` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_digest_change_is_rejected` | 摘要变化被拒绝 | 未执行 |
| AC-005-1 | T-001 | `ChatApprovalTests#test_legacy_human_path_still_works` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_legacy_human_path_still_works` | 旧 --human 路径仍可批准 | 未执行 |
| AC-005-2 | T-003 | `ChatApprovalTests#test_check_and_doctor_ignore_approval_files` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_check_and_doctor_ignore_approval_files` | check/doctor 不受审批文件影响 | 未执行 |
| AC-005-3 | T-001 | `ChatApprovalTests#test_manual_actions_still_require_human_or_code` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_manual_actions_still_require_human_or_code` | 无 --human/--confirm 仍拒绝 | 未执行 |
| AC-006-1 | T-003 | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_agent_entry_points_describe_chat_gate` | 入口含 request/confirm 与等待人类回复 | 未执行 |
| AC-006-2 | T-003；T-004 | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_agent_entry_points_describe_chat_gate` | README/GUIDE 含主路径与安全边界 | 未执行 |
| AC-006-3 | T-003 | `ChatApprovalTests#test_request_output_is_paste_ready` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_request_output_is_paste_ready` | 输出可直接粘贴的确认提示 | 未执行 |
| AC-007-1 | T-004 | `ChatApprovalTests#test_release_version_is_0150` | `python -m unittest tests.test_chat_approval.ChatApprovalTests.test_release_version_is_0150` | 版本与包/脚本一致为 0.15.0 | 未执行 |
| AC-007-2 | T-004 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` | `python -m unittest tests.test_ci_contract.CiWorkflowTests.test_ci_workflow_runs_sdd_checks` | CI 契约测试通过，另由 verification 记录全量门禁 | 未执行 |

映射规则：

- 必须覆盖 `spec.md` 中的全部适用 AC，不得增加不存在的 AC。
- 每条 AC 至少关联一个 Task 和一个具体测试类/方法。
- 同一测试覆盖多个 AC 时必须逐条登记。
- Gate 4 只有在测试真实存在、已执行且通过时，才能标记为“通过”。

## 4. 依赖图

```mermaid
flowchart LR
    T001["T-001 令牌核心 + approve"]
    T002["T-002 merge"]
    T003["T-003 Agent 入口与只读边界"]
    T004["T-004 文档、版本与门禁"]
    T001 --> T002
    T001 --> T003
    T002 --> T004
    T003 --> T004
```

## 5. 实施与提交顺序

```text
T-001 实现令牌核心与 approve，运行目标测试并提交
T-002 实现 merge，运行目标测试并提交
T-003 更新 Agent 入口/提示词/只读边界测试并提交
T-004 更新 README/GUIDE、版本与 manifest，跑全量门禁并提交
```

## 6. 全量单元测试记录

| 测试命令 | 退出码 | 执行数 | 通过数 | 失败数 | 跳过数 | 结果 |
|---|---:|---:|---:|---:|---:|---|
| `python -m unittest discover -s tests -v` | 待执行 | 待执行 | 待执行 | 待执行 | 待执行 | 未执行 |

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
| 2026-12-05T22:15:13+08:00 | 1.0.0 | 初始版本 | SDD Agent |
