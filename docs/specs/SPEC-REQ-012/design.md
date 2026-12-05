# 在 agent 对话内完成 approve/merge 人工 Gate（一次性口令）设计文档（Design）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-012 |
| 关联Spec | `docs/specs/SPEC-REQ-012/spec.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T22:15:13+08:00 |
| 状态 | Draft |
| 评审人 | 待确认 |

## 2. 设计目标

- 核心问题：人工 Gate 目前只接受终端命令 `--human`，人必须离开 Agent 对话；需要在不降低审批强度的前提下，让人在对话里回复一句口令完成确认。
- 设计范围：为 `approve` 和 `merge` 增加 `--request` / `--confirm`；设计一次性口令的签发、绑定、兑换、失效与审计；更新 Agent 指令与文档；补齐测试和版本。
- 非设计范围：不改变阶段图、Gate 检查项、PR 合并责任；不新增外部服务、网络调用或依赖；不把人工动作暴露为 MCP 工具；不改变 `check` / `doctor` 的只读语义。

## 3. 方案概述

- 高层方案：在 `sdd/scripts/sdd.py` 内新增一个“确认令牌”小模块，负责生成高熵短码、把令牌记录写入 `.sdd/runtime/approvals/`、在兑换时校验并回写使用状态。`command_approve` 和 `command_merge` 在原有 `--human` 分支前增加 `--request` / `--confirm` 分支；兑换成功后复用原有审批、Gate 检查、状态迁移和报告生成逻辑。
- 关键决策：
  - 令牌记录与状态机分离：请求只写运行期文件，不改 `state.json`；兑换成功才推进状态。
  - 每个 Gate 使用独立用途字段：`approve_spec` 只能兑换 Spec 确认，`confirm_delivery` 只能兑换交付确认。
  - approve 绑定 `spec.md` 摘要；merge 同时绑定 `spec.md` 与 `PR_BODY.md` 摘要，防止确认后工件被替换。
  - 令牌默认 30 分钟、单次使用；兑换成功后在记录上写 `used_at` / `used_by`，重复兑换返回明确错误而不是“文件不存在”。
  - 历史与审批记录只保存 `code_fingerprint`（SHA-256），不增加专用明文字段；`evidence` 保留人类确认原话或默认确认语义，便于审计。
- 方案对比：
  - 方案 A（`--confirmed-by` 直接确认）实现更简单，但无法证明人确认的是当前工件版本；不采用。
  - 方案 B（一次性口令）增加一次 request 往返，但能绑定摘要、过期和单次使用，审计强度最高；采用。
  - 方案 C（IM/研发云审批）需要外部系统，超出边界；不采用。

## 4. Spec覆盖关系

| FR/AC | 设计章节/模块 | 实现方式 | 验证方式 |
|---|---|---|---|
| FR-001 / AC-001-1 | 4. 令牌模块；5. 模块划分 | `approve --request` 生成 8 位短码并写请求记录 | `ChatApprovalTests#test_approve_request_returns_code_without_state_change` |
| FR-001 / AC-001-2 | 4. 令牌模块；5. 模块划分 | `merge --request` 绑定 `PR_BODY.md` 摘要 | `ChatApprovalTests#test_merge_request_binds_delivery_artifact` |
| FR-001 / AC-001-3 | 4.1 TTL | 解析 `30m` / `2h` / `90s` / 整数分钟，默认 1800 秒 | `ChatApprovalTests#test_invalid_ttl_is_rejected` |
| FR-001 / AC-001-4 | 4.2 运行期目录 | 记录写入 `.sdd/runtime/approvals/`，显式补 gitignore | `ChatApprovalTests#test_request_record_is_gitignored` |
| FR-002 / AC-002-1 | 5.2 命令分支 | `approve --confirm` 复用原 G0/G1 与 transition | `ChatApprovalTests#test_approve_confirm_reaches_spec_ready` |
| FR-002 / AC-002-2 | 5.3 审计字段 | 历史写入 `actor` / `channel` / `approver` / `evidence` / `digest` / `code_fingerprint` | `ChatApprovalTests#test_approve_confirm_records_chat_audit` |
| FR-002 / AC-002-3 | 5.3 审计字段 | 人类原话加到 `evidence` | `ChatApprovalTests#test_confirm_keeps_human_evidence` |
| FR-003 / AC-003-1 | 5.2 命令分支 | `merge --confirm` 复用交付确认与 `confirm_delivery` | `ChatApprovalTests#test_merge_confirm_reaches_merged` |
| FR-003 / AC-003-2 | 5.3 审计字段 | 审批记录写 `channel`、摘要、指纹和时间 | `ChatApprovalTests#test_merge_confirm_records_chat_audit` |
| FR-003 / AC-003-3 | 4.3 用途校验 | 记录中的 `gate` 必须与当前命令一致 | `ChatApprovalTests#test_code_cannot_cross_gates` |
| FR-004 / AC-004-1 | 4.3 用途校验 | 不存在或非法格式直接拒绝 | `ChatApprovalTests#test_unknown_code_is_rejected` |
| FR-004 / AC-004-2 | 4.4 过期与使用 | 比较 `expires_at` 与当前时间 | `ChatApprovalTests#test_expired_code_is_rejected` |
| FR-004 / AC-004-3 | 4.4 过期与使用 | 兑换后写 `used_at`，再次兑换拒绝 | `ChatApprovalTests#test_used_code_is_rejected` |
| FR-004 / AC-004-4 | 4.3 用途校验 | 记录 `spec` 与 `--spec` 必须一致 | `ChatApprovalTests#test_code_for_other_spec_is_rejected` |
| FR-004 / AC-004-5 | 4.5 摘要绑定 | 重新计算 `artifact_sha256` 并比对 | `ChatApprovalTests#test_digest_change_is_rejected` |
| FR-005 / AC-005-1 | 5.2 命令分支 | 保留原 `--human` 分支代码 | `ChatApprovalTests#test_legacy_human_path_still_works` |
| FR-005 / AC-005-2 | 5.4 只读边界 | 不在 `check` / `doctor` 中读取 approvals | `ChatApprovalTests#test_check_and_doctor_ignore_approval_files` |
| FR-005 / AC-005-3 | 5.2 命令分支 | 无 `--human` / `--confirm` 时保留拒绝 | `ChatApprovalTests#test_manual_actions_still_require_human_or_code` |
| FR-006 / AC-006-1 | 6. Agent 入口 | 更新 `sdd/skills.py` 与 `sdd/agent-block.md` | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` |
| FR-006 / AC-006-2 | 6. 文档 | README / GUIDE 增加主路径与安全边界 | 人工评审 + `test_agent_entry_points_describe_chat_gate` |
| FR-006 / AC-006-3 | 4.1 输出格式 | 输出“请在对话里回复：确认 XXXX-XXXX（30 分钟内有效）” | `ChatApprovalTests#test_request_output_is_paste_ready` |
| FR-007 / AC-007-1 | 7. 版本与 manifest | `VERSION`、包版本、manifest 同步到 0.15.0 | `tests.test_sdd.GateBoundaryTests#test_release_metadata_and_ci_contract` |
| FR-007 / AC-007-2 | 7. 版本与 manifest | 运行全量门禁 | 本地集成验证 |

## 5. 系统架构

### 5.1 架构图

```mermaid
sequenceDiagram
  participant U as 人类
  participant A as Agent
  participant CLI as sdd.py
  participant FS as .sdd/runtime/approvals
  A->>CLI: approve --spec X --request
  CLI->>FS: 写一次性令牌记录（摘要、过期、用途）
  CLI-->>A: code / digest / expires_at / 对话提示
  A->>U: 范围摘要 + 口令 + 有效期
  U-->>A: 确认 7K2M-9QX4
  A->>CLI: approve --spec X --confirm 7K2M-9QX4
  CLI->>FS: 校验存在/未过期/未使用/用途/Spec/摘要
  CLI->>CLI: 复用 G0/G1、审批记录、SPEC_READY 迁移
  CLI->>FS: 标记 used_at / used_by
  CLI-->>A: ok + next.action
```

### 5.2 模块划分

| 模块/服务 | 职责 | 输入 | 输出 | 依赖 |
|---|---|---|---|---|
| 令牌签发/兑换（`sdd/scripts/sdd.py`） | 生成短码、写/读运行期记录、校验有效期与摘要、标记使用 | Gate、Spec、TTL、当前时间 | 令牌记录或明确错误 | 标准库 `secrets` / `hashlib` / `json` |
| `command_approve` | 识别 `--request` / `--confirm` / `--human` 三种入口并复用 Spec 审批逻辑 | CLI 参数、Spec 状态 | `SPEC_READY` 或 JSON 输出 | 令牌模块、G0/G1 |
| `command_merge` | 识别三种入口并复用交付确认逻辑 | CLI 参数、Spec 状态、CI 检查 | `MERGED` 或 JSON 输出 | 令牌模块、CI 检查 |
| Agent 入口（`sdd/skills.py`、`sdd/agent-block.md`） | 告诉 Agent 在 Gate 处先 request，再展示、等待、confirm | 生成的入口模板 | 对话内确认指令 | 无 |
| 文档与测试 | 说明安全边界、回归旧路径、验证负向场景 | 需求与实现 | README/GUIDE/单测 | 无 |

### 5.3 模块间交互

- `--request`：命令函数确认状态正确后调用令牌签发，拿到记录后只打印，不调用 `transition()`，也不写 `state.json`。
- `--confirm`：命令函数先兑换并校验令牌，再执行与 `--human` 相同的 Gate 检查与状态迁移；成功后才把令牌标记为已使用。
- 失败：任何校验失败都在 `transition()` 之前抛出 `SddError`，状态和 Gate 报告不变。

## 6. 数据模型

- 实体定义：运行期审批记录（JSON）：
  `schema`、`code_fingerprint`、`gate`、`spec`、`artifact`、`digest`、`spec_artifact`、`spec_digest`、`created_at`、`expires_at`、`ttl_seconds`、`used_at`、`used_by`。
- 数据库变更：不涉及
- 事务边界：令牌记录写入是单文件原子写；状态迁移仍由 `save_state()` 原子写。兑换成功先标记使用再保存状态，避免同一令牌被重复兑换。
- 迁移方案：不涉及；旧仓库没有审批目录时按需创建。

## 7. 接口契约

| 方法 | 路径 | 描述 | 归属AC |
|---|---|---|---|
| CLI | `sdd approve --spec <spec> --request [--ttl 30m] [--json]` | 签发 Spec 确认令牌 | AC-001-1；AC-001-3 |
| CLI | `sdd approve --spec <spec> --confirm <code> [--evidence ...] [--approver ...]` | 兑换 Spec 确认令牌 | AC-002-1；AC-002-2 |
| CLI | `sdd merge --spec <spec> --request [--ttl 30m] [--json]` | 签发交付确认令牌 | AC-001-2 |
| CLI | `sdd merge --spec <spec> --confirm <code> [--evidence ...] [--approver ...]` | 兑换交付确认令牌 | AC-003-1；AC-003-2 |

- 请求/响应结构：`--request --json` 返回 `ok`、`gate`、`spec`、`code`、`digest`、`expires_at`、`instruction`；`--confirm` 返回 `ok`、`gate`、`spec`、`state` 和下一步。
- 错误码：沿用 `SddError` 的退出码 2；错误信息必须包含具体原因（不存在/过期/已使用/用途不符/Spec 不符/摘要变化）。
- 兼容性：`--human` 保持原有参数和退出码；`--evidence` 在旧路径仍参与审批证据。
- 契约文件：不涉及。

## 8. 认证、授权、幂等与安全

- 认证：口令是唯一兑换凭证，由 `secrets.choice()` 从去除 `0/O/1/I/L` 的字符集生成 8 位短码。
- 授权：只有收到人类消息中的口令后，Agent 才能执行 `--confirm`；CLI 仍拒绝没有 `--human` 或合法 `--confirm` 的调用。
- 幂等：同一个令牌只能成功一次；重复兑换返回“已使用”。摘要变化后旧令牌永久不可用。
- 敏感数据：令牌专用字段只保存 SHA-256 指纹；运行期记录不进入 Git；历史中的 `evidence` 保留人类确认原话或确认语义。
- 审计：历史记录 `actor=human`、`channel=chat`、`approver`、`evidence`、`digest`、`code_fingerprint`、`gate` 和时间；`state.approvals` 同步记录。

## 9. 关键决策ADR

- 引用：`docs/specs/SPEC-REQ-012/adrs/` / 无需新增ADR
- 判断依据：本设计只在现有单状态机上增加输入通道，不改变阶段、Gate 或责任边界；令牌是运行期数据，不需要新的领域实体或外部服务。

## 10. 非功能需求设计

- 性能设计：签发/兑换只做一次目录创建和单文件读写，不调用网络；Gate 检查仍只在兑换成功后执行。
- 可用性设计：错误信息给出下一步（重新 `--request`、检查 `--spec`、确认当前工件版本）；旧 `--human` 始终可用。
- 可观测性：状态历史、审批记录和 Gate 报告保留确认时间、审批人、摘要与指纹；不新增日志文件。

## 11. 依赖与风险

| 风险/依赖 | 影响 | 缓解措施 | 负责人 |
|---|---|---|---|
| 口令被旁观者看到 | 他人可抢先兑换 | 默认 30 分钟、单次使用、摘要绑定；兑换后失效 | 需求开发者 |
| 令牌记录误入 Git | 泄露未使用口令 | `.sdd/` 与 `.sdd/runtime/approvals/` 双重忽略，测试验证 | 平台团队 |
| 并发兑换 | 重复推进状态 | 使用独占锁文件串行化兑换，并二次检查 `used_at` | 实现者 |
| 摘要变化导致兑换失败 | 用户需重新确认 | 错误提示重新 `--request`，不自动放宽校验 | 实现者 |
| Agent 误把口令当自动批准 | 违反人工 Gate | 入口模板明确“必须等人类回复”；CLI 仍校验口令 | 实现者 |

## 12. 回滚方案

- 触发条件：新入口导致旧 `--human` 回归失败，或 Gate 审计字段缺失。
- 回滚步骤：回退本次提交；保留 `--human` 原路径；运行全量单测和 `check --all --stage ci --check-git`。
- 数据恢复：运行期口令记录不影响状态，可直接删除 `.sdd/runtime/approvals/`；已完成的审批仍以 `state.json` 和 Git 历史为准。

## 13. 验收标准

- [x] 技术方案覆盖全部适用 FR 和 AC。
- [x] 接口契约已检查格式、引用和项目约束。
- [x] 数据模型、迁移和回滚方案完整或已明确不涉及。
- [x] 认证、授权、幂等、敏感数据和审计方案完整。
- [x] 风险、缓解措施和回滚方案已明确。

## 14. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-05T22:15:13+08:00 | 1.0.0 | 初始版本 | SDD Agent |
