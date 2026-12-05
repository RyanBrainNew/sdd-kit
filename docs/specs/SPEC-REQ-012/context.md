# 需求上下文

- Work item: `SDD-GH-076`
- Issue: https://github.com/RyanBrainNew/sdd-kit/issues/76

## 原始需求

实现 GitHub issue #76 方案 B：approve/merge 新增 --request/--confirm 一次性口令，绑定 spec digest 与过期时间，保持 --human 旧路径；更新技能模板、AGENTS 托管块、README/GUIDE、测试与版本 0.15.0。

## 调研事实

- [x] 状态机入口在 `sdd/scripts/sdd.py`：`command_approve` 只接受 `DRAFT` 且强制
  `--human`，批准后写 `approved_spec_digest`、`approvals` 和 G0/G1 报告；
  `command_merge` 只接受 `PR_READY` 且强制 `--human`，确认后写 `confirm_delivery`
  审批并进入 `MERGED`。
- [x] `transition()` / `add_history()` 支持任意审计字段；现有历史已记录
  `actor`、`role`、`approver`、`session`、`source`，新增 `channel`、
  `code_fingerprint` 和 `digest` 不需要改阶段图。
- [x] 高层 `sdd/core.py` 通过子进程调用 `sdd.py`；`_human_checkpoint()` 为
  `DRAFT` / `PR_READY` 生成终端命令，`inbox` 也会列出人工检查点命令。
- [x] `/sdd` 入口正文来自 `sdd/skills.py` 的 `WORKFLOW_BODY`；AGENTS 托管块来自
  `sdd/agent-block.md`，由 `python -m sdd sync-agent` 合并，不能手改生成物。
- [x] 仓库 `.gitignore` 已忽略 `.sdd/`；审批记录放在 `.sdd/runtime/approvals/`
  属于运行期数据，不需要进入 Git。
- [x] 现有测试通过 `test_sdd`、`test_cli`、`test_governance` 覆盖
  `approve --human`、`merge --human`、审批摘要和状态历史；可直接扩展同构用例。
- [x] 受保护文件修改后必须更新 `sdd/VERSION`、`sdd/__init__.py`、`pyproject.toml`
  等版本位置，并最后执行 `python -m sdd manifest --write`。
