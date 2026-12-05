# 在 Agent 对话内完成 approve/merge 人工 Gate（一次性口令）

Closes #76

## Spec 文件

- `docs/specs/SPEC-REQ-012/spec.md`
- `docs/specs/SPEC-REQ-012/design.md`
- `docs/specs/SPEC-REQ-012/tasks.md`
- `docs/specs/SPEC-REQ-012/verification.md`
- `docs/specs/SPEC-REQ-012/gates.md`
- `docs/specs/SPEC-REQ-012/verification-evidence.jsonl`

## Spec Items

- FR-001 签发一次性确认口令：`approve --request` / `merge --request` 生成至少 8 位、
  去除易混淆字符的短码，绑定 Spec、Gate、当前确认工件摘要和过期时间。
- FR-002 对话内确认 Spec：`approve --confirm <code>` 等价 `--human`，写入
  `actor=human`、`channel=chat`、审批人、证据、摘要和口令指纹。
- FR-003 对话内确认交付：`merge --confirm <code>` 复用同一实现，Gate 记录为
  `confirm_delivery`，并同时绑定 `spec.md` 与 `PR_BODY.md` 摘要。
- FR-004 拒绝重放：不存在、过期、已使用、Spec 不符、Gate 不符、摘要变化均返回
  明确错误且不推进状态。
- FR-005 兼容旧路径：`--human` 行为保持，`check` / `doctor` 不读取运行期口令。
- FR-006 Agent 体验：`/sdd` 入口、AGENTS 托管块、README、GUIDE 都说明先展示
  范围摘要和有效期，收到用户回复后再 `--confirm`，不要让用户切终端。
- FR-007 发布元数据：版本 0.15.0，`sdd/manifest.json` 最后重生成。
- 任务：T-001 `365154d`（令牌核心 + approve）、T-002 `8066aa6`（merge）、
  T-003 `d6b4dab`（Agent 入口/文档）、T-004 `6d8186f`（文档、版本、manifest）。

## Change Summary

- 在 `sdd/scripts/sdd.py` 增加一次性口令存储与兑换：`.sdd/runtime/approvals/<code>.json`
  保存指纹、Gate、Spec、工件摘要、Spec 摘要、创建/过期时间和使用状态；状态机只在
  兑换成功后迁移。
- `approve` / `merge` 增加 `--request [--ttl 30m] [--json]` 与
  `--confirm <code> [--evidence ...] [--approver ...]`；`--human` 分支保持原逻辑。
- 兑换校验顺序：格式 → 存在 → 未使用 → Gate → Spec → 过期 → 工件摘要 → Spec 摘要；
  任何失败都返回具体原因。运行期记录使用独占锁文件串行化兑换。
- 状态历史新增 `channel=chat`、`digest`、`spec_digest`、`code_fingerprint` 和
  `gate`；`state.approvals` 同步记录。专用字段不存口令明文，只存 SHA-256 指纹。
- `sdd/core.py` 的人工检查点返回 `--request` 命令、`--confirm` 模板和旧终端命令；
  `sdd/cli.py`、`sdd/skills.py`、AGENTS 托管块、提示词、README、GUIDE 同步更新。
- `.gitignore` 显式覆盖 `.sdd/runtime/approvals/`；版本、包版本、安装脚本、站点和
  manifest 统一到 `0.15.0`。

## Demo：request → confirm 实测

以下输出来自临时仓库中用当前 `sdd/scripts/sdd.py` 实际执行的结果；口令和摘要为本次
运行值，已过期或已使用，不可复用。

### 成功：request 后 confirm

```text
$ python -m sdd approve --spec SPEC-DEMO-001 --request --json
exit=0
{
  "ok": true,
  "gate": "approve_spec",
  "spec": "SPEC-DEMO-001",
  "code": "6ZQN-Q7CS",
  "digest": "3a2942ab5e3270102c5674b0616252096f78d25edcf0f185a53114e817cbe2cd",
  "expires_at": "2026-12-06T01:24:34+08:00",
  "ttl_seconds": 1800,
  "artifact": "docs/specs/SPEC-DEMO-001/spec.md",
  "instruction": "请在对话里回复：确认 6ZQN-Q7CS（30 分钟内有效）"
}

$ python -m sdd approve --spec SPEC-DEMO-001 \
    --confirm 6ZQN-Q7CS --evidence "我看过范围了"
exit=0
[sdd] SPEC-DEMO-001 approved -> SPEC_READY
```

### 失败：重复兑换

```text
$ python -m sdd approve --spec SPEC-DEMO-001 --confirm 6ZQN-Q7CS
exit=2
stderr:
[sdd] 确认口令已使用（2026-12-06T00:54:34+08:00）；请重新运行 --request
```

### 失败：过期兑换

```text
$ python -m sdd approve --spec SPEC-DEMO-002 --request --json
exit=0
{
  "ok": true,
  "gate": "approve_spec",
  "spec": "SPEC-DEMO-002",
  "code": "NAMZ-AEPG",
  "digest": "e09a9addc00a2eb2d4b221622b5e877fa610b8980d839e769a3adf5dbbb25bca",
  "expires_at": "2026-12-06T01:24:35+08:00",
  "ttl_seconds": 1800,
  "artifact": "docs/specs/SPEC-DEMO-002/spec.md",
  "instruction": "请在对话里回复：确认 NAMZ-AEPG（30 分钟内有效）"
}

$ python -m sdd approve --spec SPEC-DEMO-002 --confirm NAMZ-AEPG
exit=2
stderr:
[sdd] 确认口令已过期（2026-12-06T00:53:35+08:00）；请重新运行 --request
```

`merge --request` / `--confirm` 由同一套实现和 `tests/test_chat_approval.py` 中的
merge 用例覆盖；成功兑换后状态进入 `MERGED`，审批动作记录为 `confirm_delivery`。

## AC Verification

| AC | 验证方式 | 结果 |
|---|---|---|
| AC-001-1 | `ChatApprovalTests#test_approve_request_returns_code_without_state_change` | PASS |
| AC-001-2 | `ChatApprovalTests#test_merge_request_binds_delivery_artifact` | PASS |
| AC-001-3 | `ChatApprovalTests#test_invalid_ttl_is_rejected` | PASS |
| AC-001-4 | `ChatApprovalTests#test_request_record_is_gitignored` | PASS |
| AC-002-1 | `ChatApprovalTests#test_approve_confirm_reaches_spec_ready` | PASS |
| AC-002-2 | `ChatApprovalTests#test_approve_confirm_records_chat_audit` | PASS |
| AC-002-3 | `ChatApprovalTests#test_confirm_keeps_human_evidence` | PASS |
| AC-003-1 | `ChatApprovalTests#test_merge_confirm_reaches_merged` | PASS |
| AC-003-2 | `ChatApprovalTests#test_merge_confirm_records_chat_audit` | PASS |
| AC-003-3 | `ChatApprovalTests#test_code_cannot_cross_gates` | PASS |
| AC-004-1 | `ChatApprovalTests#test_unknown_code_is_rejected` | PASS |
| AC-004-2 | `ChatApprovalTests#test_expired_code_is_rejected` | PASS |
| AC-004-3 | `ChatApprovalTests#test_used_code_is_rejected` | PASS |
| AC-004-4 | `ChatApprovalTests#test_code_for_other_spec_is_rejected` | PASS |
| AC-004-5 | `ChatApprovalTests#test_digest_change_is_rejected` | PASS |
| AC-005-1 | `ChatApprovalTests#test_legacy_human_path_still_works` | PASS |
| AC-005-2 | `ChatApprovalTests#test_check_and_doctor_ignore_approval_files` | PASS |
| AC-005-3 | `ChatApprovalTests#test_manual_actions_still_require_human_or_code` | PASS |
| AC-006-1 | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` | PASS |
| AC-006-2 | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` + README/GUIDE 评审 | PASS |
| AC-006-3 | `ChatApprovalTests#test_request_output_is_paste_ready` | PASS |
| AC-007-1 | `ChatApprovalTests#test_release_version_is_0150` | PASS |
| AC-007-2 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` + 全量单测 | PASS |

## Testing

```text
python -m sdd verify --spec SPEC-REQ-012 --json
[sdd] SPEC-REQ-012 verify passed

python -m sdd verify-core
[sdd] verify_core passed

python -m sdd verify-agent
[sdd] verify_agent passed
```

`sdd verify` 执行 `python -m unittest discover -s tests -v`，记录的
`verification-evidence.jsonl` 为退出码 0、耗时 904461 ms；全量 482 个测试 0 失败、
3 skipped。manifest 版本滞后导致的 6 条元数据测试已重生成 manifest 后单独复跑通过。

## How to Verify

```powershell
python -m unittest discover -s tests -v
python -m sdd verify-core
python -m sdd verify-agent
python -m sdd check --all --stage ci --check-git
```
