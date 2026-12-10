# SDD 执行手册（CLI-first）

本文件是业务仓库内的 SDD 操作说明。完整的接入、架构和模式说明见根目录 `README.md`。
外部 runner（自研 harness、CI job、调度器）的接入顺序、失败语义和人工边界见
[deploy/runner/CONTRACT.md](../deploy/runner/CONTRACT.md)。

一句话：

```text
开发者给一个工作项
  -> Agent 用 python -m sdd 自动循环
  -> 开发者只在 Spec 确认和交付确认时介入
  -> Agent 创建 PR，管理员审核合并
  -> CI 做最终硬校验
```

正常使用只有三步：安装 `sdd`、每个仓库执行一次 `sdd init`、在 Agent 提示时执行 `approve` / `merge`。其余由 Agent 按 `resume` 返回的 `next.action` 推进。

## 1. 人需要做的事

| 时机 | 人做什么 | 命令 |
|---|---|---|
| 仓库接入（平台团队，一次） | 执行 `sdd init`、补项目事实、配 CODEOWNERS | `sdd init`（可选 `--project` / `--test-command` / `--commit-msg-mode` / `--ci` / `--multi-repo` / `--no-skill`；源码目录用 `python -m sdd init --target ...`） |
| 每个需求 | 审 `spec.md` 并在对话里回复口令 | Agent 运行 `python -m sdd approve --spec <spec> --request --json`，人回复 `确认 <code>`，Agent 再执行 `--confirm <code>` |
| 审批后范围变化 | 审 change-set 并重新确认 Spec | `python -m sdd reapprove --spec <spec> --human --reason "..." --evidence "需求重新确认"` |
| 每个需求 | 在对话里确认交付 | Agent 运行 `python -m sdd merge --spec <spec> --request --json`，人回复口令，Agent 再执行 `--confirm <code>` |
| 每个需求 | 审 PR 并合并 | Agent 创建 PR；管理员按仓库规则审核合并 |
| 预设升级 | 确认版本与影响后升级工作流 | `python -m sdd upgrade-workflow --spec <spec> --to <name>@<version> --reason "..." --human` |

`approve`、`reapprove`、`merge`、`unblock` 的人工判断不得由 Agent 自主完成；
对话内确认必须等人类回复一次性口令，旧 `--human` 终端路径仍保留。
旧入口 `python bootstrap.py ...` 仍可用，但会打印弃用提示并调用同一实现。

`sdd init` 未传 `--test-command` 时会通过 explorer 的库调用探测测试命令：识别任意深度的 `package.json`（跳过 `node_modules` 等 exclude 目录），按 test → typecheck → lint → build 的优先级取命令；探测到就写入 `sdd/config.json` 并提示可用 `--test-command` 覆盖，探测不到才 warning。

`sdd/config.json` 的 `commit_msg_mode` 默认 `strict`；`strict` 按 commit 实际改动的文件判断代码提交（`git diff-tree`，含测试代码），代码提交必须带一个 `Task-Id`，纯文档提交不要求。既有仓库可执行 `sdd init --commit-msg-mode loose` 适配 `feat(nav): ...` 这类 conventional commits，`Spec-Id` / `Task-Id` 可省但存在仍校验。

检测到 `.claude/`、`.agents/`、`.codex/` 或 `.cursor/` 时，`sdd init` 还会生成
对应格式的 skill 与显式入口（如 `/sdd`）；`--no-skill` 可跳过。
重复执行只更新未被用户改动的托管块；用户改过的 skill 会保留。

Windows 一行安装（需要 Python 3.11+）：

```powershell
irm https://raw.githubusercontent.com/RyanBrainNew/sdd-kit/main/install.ps1 | iex
```

安装后直接在业务仓库执行 `sdd init`；安装脚本默认写入
`%LOCALAPPDATA%\sdd-kit` 并把 `bin\` 加入用户 `PATH`。

## 2. Agent 会话开始

所有命令在仓库根目录执行。

恢复当前会话：

```powershell
python -m sdd resume --json
```

新需求：

```powershell
python -m sdd start-work --work-item srdcloud-553377 --json
```

默认只返回 `work_order.next`、`prompt_file` 和必需状态，避免把无关上下文带进
对话；需要完整上下文时加 `--full`。DRAFT 阶段只注入与允许路径相关的上下文。

`resume` 的查找顺序：

1. `.sdd/runtime/sessions/` 中当前会话绑定的 Spec；
2. 当前 Git 分支名里的 `SPEC-XXX-NNN`；
3. 仓库只有一个活跃 Spec；
4. 都没有，才问一次。

Agent 不需要知道 `DRAFT`、`SPEC_READY` 等状态名，只读 `next.action`。

## 3. 自动循环

1. 读取 `next.action`、`next.step_id`、`next.kind`、`next.prompt_file`、
   `next.artifact`、`next.done_when` 和 `next.context_bundle`；
   `next.task_card` 存在时一并读取，其中包含按技术栈命中的补充片段；
   `decision_required=true` 时停止并把 `question` / `options` 交给人类；
2. 调研代码、测试、契约、ADR 和 `sdd/context/`；
3. 把事实写进当前 Spec 的 `context.md`，未决问题写进 `unknowns.md`；
4. 生成 `next.artifact`；
5. 用 `next.submit_with` 提交：
   - 阶段产物：`python -m sdd submit --artifact <name> --file <path> --json`
   - 实现任务：`python -m sdd submit-task --task T-xxx --evidence "..." --json`
6. `ok=false` 时按 `errors` 修复后重新提交；
7. `human_checkpoint.required=true` 时停止，等人处理。

不要直接编辑 `state.json`；不要跳过 `submit` 的校验。

## 4. 状态机与提交动作

```text
DRAFT
  -> SPEC_READY      人回复口令，Agent approve --confirm
  -> DESIGN_READY    submit design.md
  -> TASKS_READY     submit tasks.md
  -> IMPLEMENTING    自动开始
  -> VERIFYING       所有 Task 完成
  -> PR_READY        submit verification.md
  -> MERGED          人回复口令，Agent merge --confirm

任意状态 -> BLOCKED -> 人 unblock --human -> 原状态
```

| 状态 | Agent 做什么 | 提交方式 |
|---|---|---|
| `DRAFT` | 写 `spec.md` | `submit --artifact spec.md`，然后停 |
| `SPEC_READY` | 写 `design.md` | `submit --artifact design.md` |
| `DESIGN_READY` | 写 `tasks.md` | `submit --artifact tasks.md` |
| `TASKS_READY` | 无需操作 | 上一次 submit 自动进入 `IMPLEMENTING` |
| `IMPLEMENTING` | 一次做一个 Task | `submit-task --task T-xxx` |
| `VERIFYING` | 写 `verification.md` | `submit --artifact verification.md` |
| `PR_READY` | 生成 `PR_BODY.md`，等人确认交付 | `report`，然后停 |
| `MERGED` | 创建并登记 PR | `pr --url ...`，由管理员审核合并 |
| `BLOCKED` | 等人回答 | 人 `unblock --human` |

### 4.1 最小提交序列

`submit` / `submit-task` / `verify` / `complete` 会写 Spec 工件、`state.json`、
`events.jsonl` 和 `sdd/reports/<Spec>/gate*-report.md`。命令结束时会返回
`git_add` 与 `git_add_command`，照提示暂存即可；不要把 `.sdd/runtime/` 加入 Git。

```powershell
# 1. init 后首笔提交：仓库还没有 Spec，允许不带 Spec-Id
git add .gitignore .githooks docs sdd AGENTS.md
git commit -m "chore(sdd): bootstrap"

# 2. Spec 阶段：只提交 spec.md 与状态快照，不要求 design/tasks 同时暂存
git add docs/specs/SPEC-ORDER-001/spec.md docs/specs/SPEC-ORDER-001/state.json docs/prd-index.md
git commit -m "%srdcloud-553377 docs(spec): 订单取消" -m "Spec-Id: SPEC-ORDER-001"

# 3. 每个阶段命令结束后，按 git_add 提示暂存全部证据
git add <命令打印的路径>
git commit -m "feat(order): 取消未支付订单" -m "Spec-Id: SPEC-ORDER-001" -m "Task-Id: T-001"
```

`docs/specs/**/state.json` 与 `workflow.json` 会被 `.gitignore` 白名单显式保留，
评审 clone 后能看到状态机快照；`.sdd/runtime/` 仍然不入库。

## 5. 常用命令

```powershell
# 恢复 / 开始
python -m sdd resume --json
python -m sdd start-work --work-item srdcloud-553377 --title "订单取消" --domain ORDER --json
python -m sdd start-work --work-item srdcloud-553377 --title "紧急修复" --workflow l2-hotfix --risk medium --json
python -m sdd start-work --work-item srdcloud-553377 --title "存量重构" --workflow l2-refactor --risk medium --json

# 查看
python -m sdd dashboard
python -m sdd dashboard --json
python -m sdd dashboard --html --no-detail
python -m sdd board
python -m sdd inbox --stale-days 7
python -m sdd metrics --json
python -m sdd events --spec SPEC-ORDER-001 --json
python -m sdd view --spec SPEC-ORDER-001
python -m sdd explorer --json
python -m sdd explorer --repo ..\order-api --repo ..\order-web --json
python -m sdd explorer --workspace ..\workspace.json --deep --out explorer.md
python -m sdd current --json
python -m sdd status --json
python -m sdd next --json
python -m sdd check --spec SPEC-ORDER-001 --stage spec --json
python -m sdd workflow validate --file sdd/workflows/l2-refactor.json --json

# 提交阶段产物
python -m sdd submit --spec SPEC-ORDER-001 --artifact spec.md --file docs/specs/SPEC-ORDER-001/spec.md --json

# 提交实现任务（自动 start + complete）
python -m sdd submit-task --spec SPEC-ORDER-001 --task T-001 --commit abc1234 --evidence "pytest: 3 passed" --json

# 只读追溯：test / AC / commit -> Spec -> 审批 -> change-set -> 证据
python -m sdd trace --ac AC-001-1 --json
python -m sdd trace --commit abc1234 --json

# 对话内确认（Agent 执行 request，收到人类口令后执行 confirm）
python -m sdd approve --spec SPEC-ORDER-001 --request --json
python -m sdd approve --spec SPEC-ORDER-001 --confirm 7K2M-9QX4 --evidence "需求已确认"
python -m sdd reapprove --spec SPEC-ORDER-001 --human --reason "AC 调整" --evidence "需求重新确认"
python -m sdd upgrade-workflow --spec SPEC-ORDER-001 --to l2-standard@2 --reason "统一到新门禁" --human
python -m sdd merge --spec SPEC-ORDER-001 --request --json
python -m sdd merge --spec SPEC-ORDER-001 --confirm 9QX4-7K2M --evidence "交付已确认"
python -m sdd unblock --spec SPEC-ORDER-001 --human --evidence "产品已确认"
python -m sdd rewind --spec SPEC-ORDER-001 --to SPEC_READY --reason "设计遗漏" --human
python -m sdd waive --spec SPEC-ORDER-001 --check G5-09 --scope verification --reason "纯文档变更" --expires-at 2026-12-31 --evidence "docs-only" --human

# 旧 --human 终端路径仍可用
python -m sdd approve --spec SPEC-ORDER-001 --human --evidence "需求已确认"
python -m sdd merge --spec SPEC-ORDER-001 --human --evidence "交付已确认"

# 报告与 PR
python -m sdd report --spec SPEC-ORDER-001 --json
python -m sdd pr --spec SPEC-ORDER-001 --url "https://example.invalid/pr/1"

# 核心与 AGENTS 校验
python -m sdd verify-core
python -m sdd verify-agent
python -m sdd check --all --stage ci --check-git

# 多仓 M-01：repos.yaml 六条规则 + Change-Set
python -m sdd repos check --json
```

测试用 `from sdd.testing import ac` 的 `@ac("AC-...")` 装饰器标记覆盖；可一次传
多个 AC 或叠加。`check` / `trace` 只做 AST 扫描，不 import 测试模块。旧测试的
docstring / `#` 注释 AC 字面量仍可用，但会输出 `legacy` warning；迁移与 AST
识别规则见 `docs/GUIDE.md` 的“测试与 AC 标记”。

`explorer`（别名 `explore`）是只读观察，不参与阶段和 Gate：默认扫描当前目录，
`--repo` 可重复或 `--workspace` 读取 JSON 多仓清单；不写 `state.json` /
`events.jsonl`，默认不写文件，只有 `--out` 写报告。每条技术栈、入口、测试、
契约和关系事实都带仓库相对 `evidence`；`--deep` 才会额外读取入口和契约文件。
它不替代 `sdd context` 或 `context_bundle`。

文本工件按 LF 规范化后计算哈希；校验兼容历史 CRLF 哈希，正文变化仍会阻断。
`--check-git` 只要求未合并 Spec 的最近提交带 `Spec-Id` trailer；已 `MERGED`
的历史 Spec 以 `state.json` 审计记录为准，不受 20 个提交窗口限制。

`dashboard` 是跨 Spec 的只读总览，默认输出终端摘要；`--json` 输出稳定结构，
`--html` 生成离线单文件看板并默认附带每个 Spec 的 `sdd view` 详情页。
`--out` 只能指向 `.sdd/runtime/` 下，`--no-detail` 可关闭详情页，`--since`
透传给 `metrics`，`--open` 使用标准库 `webbrowser` 打开。看板不计算 Gate 规则，
也不提供审批或写操作。

工作流预设包括 `l2-standard`、`l2-hotfix`、`l2-strict` 三个 schema 1 预设，
以及 schema 2 的 `l2-refactor`。Spec 创建时会把
`sdd/workflows/<name>.json` 快照到 `docs/specs/<Spec>/workflow.json`；之后仓库
预设升级不会改变旧 Spec，需要切换时由人执行 `upgrade-workflow`。`l2-strict` 的 G0–G5 全部需要人工，且验证报告必须有
独立审查；`l2-hotfix` 使用轻量设计并拒绝高风险；`l2-refactor` 只通过声明式
JSON 增加行为保持、回归证据和回滚要求，不复制状态机规则。

schema 2 profile 仍由 `sdd/scripts/sdd.py` 解释，只声明数据，不支持任意 DAG 或
脚本。新增或修改后先校验：

```powershell
python -m sdd workflow validate --file sdd/workflows/l2-refactor.json
```

`context_bundle` 只读，包含当前 Task、关联 FR/AC、设计章节、契约、项目约束、
Review overlay、Fix Pattern、允许路径和排除项。Agent 不得静默扩大范围。

`metrics --json` 提供按检查 ID 的通过/告警/阻断/豁免统计，以及质量回流指标。
`events --json` 的 `audit` 字段会验证事件哈希链；不要手工编辑 `events.jsonl`。
人工豁免只允许用于非安全红线，必须带范围、原因、审批人、到期时间和证据。
`--scope` 是精确上下文匹配：`spec`、`design`、`tasks`、`verification`、`ci`
或 `task:T-001`；`spec` 不再代表整个 Spec。需要跨阶段时必须显式写明多个范围。

## 6. MCP（可选）

没有 MCP，CLI 能跑完整流程。有 MCP 时，它只是把同一套能力包装成工具：

| 工具 | 用途 |
|---|---|
| `sdd_session` | 恢复当前会话 |
| `sdd_start_work` | 提交一个工作项，建/恢复 Spec |
| `sdd_submit_artifact` | 提交阶段产物并自动推进 |
| `sdd_submit_task` | 自动 start + complete 一个 Task |
| `sdd_status` / `sdd_next` / `sdd_check` | 读取状态和校验 |
| `sdd_board` | 查看 Spec、Task 状态和进度 |
| `sdd_inbox` | 只读查看等待人工处理的事项 |
| `sdd_events` | 查看 Spec 的 append-only 审计事件流 |
| `sdd_context` / `sdd_read_artifact` | 读取上下文和工件 |
| `sdd_report` / `sdd_pr` / `sdd_verify` | 报告、PR、验证 |

不提供 `approve`、`reapprove`、`merge`、`unblock`、`rewind`、`waive`。

本地 MCP：

```powershell
python -m pip install -r sdd/mcp/requirements.txt
python -m sdd.mcp.server --root . --transport stdio
```

共享 MCP 只做上下文、项目目录、Spec ID 预留和只读查询，不能直接写同事本地 clone。

## 7. 人类检查清单

Spec 确认时看：

- 工作项 ID 是否正确；
- In/Out of Scope 是否可判定；
- 每条 AC 是否可测试；
- 是否有未解决的 `[NEEDS CLARIFICATION]`。

PR 审核时看：

- `PR_BODY.md` 是否含 `Context` / `Implementation` / `Testing` / `How to Verify`，
  以及 Spec 文件、Spec Item 和 AC 验证清单；
- 每条 AC 是否有测试或证据；
- `verification-evidence.jsonl` 的命令、退出码和输出哈希是否真实；
- 中高风险变更是否有独立 Review，阻断 finding 是否已关闭；
- `events.jsonl` 的审计链是否有效；
- 人工豁免是否限范围、有到期时间且不属于安全红线；
- 是否有未解释的 diff；
- CI 的 `verify-core` / `verify-agent` / `check` 是否通过；
- 高风险变更是否有对应 Gate 记录。

## 8. 多微服务上下文

进入陌生仓库或一组微服务时，先跑只读事实地图，再读人工维护的上下文：

```powershell
python -m sdd explorer --workspace ..\workspace.json --json
```

Agent 在写 Spec/Design 前先读：

- `sdd/context/services.yaml`：服务目录、负责人、依赖、测试/启动命令；
- `sdd/context/services/*.md`：服务卡；
- `sdd/context/contracts/`：OpenAPI、protobuf、事件 schema；
- `sdd/context/adr/`：仍然约束代码的 ADR；
- `sdd/context/glossary.md`：领域术语；
- `docs/specs/<id>/context.md` 和 `unknowns.md`：本需求背景和未决问题。

只记录仍会影响下一次改动的事实，不要搬历史流水账。

## 9. 出问题怎么办

| 现象 | 处理 |
|---|---|
| 多个活跃 Spec | 用会话指针、分支名或 `--spec` 明确 |
| 还有 TODO/占位符 | 补完工件，不要删检查 |
| 有 `[NEEDS CLARIFICATION]` | 停下问一个具体问题 |
| Hook 不生效 | `git config core.hooksPath .githooks` |
| pre-push 被阻断 | 按输出修复 `python -m sdd check --all --stage ci --check-git`；不要用 `--no-verify` 绕过 |
| `hooks.log` 不存在 | 执行一次提交或推送触发 hook；仍为空时用 `sdd doctor` 检查 hooks 是否实际生效 |
| commit-msg 拒绝既有格式 | 确认是否应加 trailer；既有约定可执行 `sdd init --commit-msg-mode loose`，不要用 `--no-verify` |
| 测试命令为空 | 重新执行 `sdd init`（不传 `--test-command`）让 explorer 探测，或手动配置 `sdd/config.json` 的 `test_commands` |
| Agent 想改 `state.json` | 拒绝；改用 `submit` / `submit-task` / `block` |
| Agent 想 approve/reapprove/merge | 拒绝；这是人类动作 |
| `verify-core` 失败 | 恢复平台发布版本，或由平台团队重新生成 manifest |
