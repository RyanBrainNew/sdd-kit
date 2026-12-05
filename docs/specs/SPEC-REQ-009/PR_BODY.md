# feat(init): 无 agent 目录仓库也能安装 /sdd 入口

Closes #70

## 背景

`sdd init` 之前只根据仓库里已经存在的 `.claude/.agents/.codex/.cursor` 目录安装
入口。Codex 用户通常没有 `.codex/`，在只有 `app/package.json` 的仓库执行 init
会成功探测到 `npm test`，但不会创建任何 `/sdd` 入口。

## Spec

- Spec：`docs/specs/SPEC-REQ-009/spec.md`
- Design：`docs/specs/SPEC-REQ-009/design.md`
- Tasks：`docs/specs/SPEC-REQ-009/tasks.md`
- Verification：`docs/specs/SPEC-REQ-009/verification.md`

## Spec Items

- FR-001 显式 agent 列表安装（AC-001-1、AC-001-2、AC-001-3）
- FR-002 环境探测与无命中提示（AC-002-1 至 AC-002-5）
- FR-003 参数校验（AC-003-1 至 AC-003-4）
- FR-004 幂等、哈希与用户文件保护（AC-004-1 至 AC-004-4）
- FR-005 文档与发布一致性（AC-005-1 至 AC-005-3）

## Change Summary

- 新增 `sdd init --agents <list>`，逗号分隔，支持 `claude,agents,codex,cursor`；
  目录不存在也会创建 skill 和命令入口。
- 未传 `--agents` 时，除已有目录外还会读取宿主环境变量：
  `CODEX_THREAD_ID` / `CODEX_SANDBOX`、Claude Code 的
  `CLAUDE_CODE_SESSION_ID` / `CLAUDECODE` / `CLAUDE_CODE_ENTRYPOINT`、
  Cursor 的 `CURSOR_CONVERSATION_ID` / `CURSOR_TRACE_ID`。
- 环境变量也没有命中时，init 退出码仍为 0，但输出明确提示：
  `未检测到 agent 目录，未安装 /sdd，可用 --agents 指定入口`。
- 非法名称、空列表或只有分隔符的列表返回退出码 1，并列出可选值。
- 保留现有托管块哈希与幂等语义：未改动的托管块可更新，用户改过的托管块保留，
  无标记的用户文件不覆盖。
- README 与 `docs/GUIDE.md` 补充 `--agents` 用法和“为什么我的仓库没有 /sdd”。
- 版本 bump 到 `0.14.6` 并重新生成 `sdd/manifest.json`。

## 实测输出

无 agent 目录、只有 `app/package.json` 的临时仓库，执行：

```powershell
sdd init --agents codex --project demo-agentless --no-hooks --json
```

关键结果：

```json
"actions": [
  {"action": "install-skill", "path": ".codex/skills/sdd/SKILL.md"},
  {"action": "install-command", "path": ".codex/prompts/sdd.md"}
],
"notices": ["探测到 npm test，可用 --test-command 覆盖"],
"checks": [
  {"name": "verify-core", "ok": true, "errors": []},
  {"name": "verify-agent", "ok": true, "errors": []}
]
```

未传 `--agents` 且清空 agent 环境变量的仓库：

```json
"warnings": [
  "未检测到 agent 目录，未安装 /sdd，可用 --agents 指定入口（可选值：claude, agents, codex, cursor）"
]
```

## AC Verification

全部 19 条 AC 已由 `docs/specs/SPEC-REQ-009/verification.md` 逐条映射到实际测试；
新增单测覆盖显式安装、环境命中、无命中提示、非法名称、空列表、幂等与用户文件保护。

## 验证

- `python -m unittest discover -s tests -v`：442 tests，OK（skipped=3）
- `python -m sdd verify-core`：通过
- `python -m sdd verify-agent`：通过
- `python -m sdd verify --spec SPEC-REQ-009 --json`：通过
- `python -m sdd check --all --stage ci --check-git`：通过
- 新增单测覆盖显式安装、环境命中、无命中提示、非法名称、空列表、幂等与用户文件保护

## 交付

- Spec：`docs/specs/SPEC-REQ-009/`
- 设计：`docs/specs/SPEC-REQ-009/design.md`
- 验证：`docs/specs/SPEC-REQ-009/verification.md`
