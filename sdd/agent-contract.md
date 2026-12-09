# SDD Agent Contract

本文件是仓库内唯一的 SDD 流程说明。`AGENTS.md` 的托管块只负责把 Agent 引导到这里。
CLI 是地基，MCP 只是可选适配器；没有 MCP 也能跑完整流程。
Agent 不应向开发者询问当前阶段，只应询问一次工作项，然后按 `next.action` 执行。

## 1. 入口

`/sdd <需求>`、agent skill 自动匹配和 `AGENTS.md` 托管块都只是“进入本文件定义的
流程”的入口，不复制状态机规则。只有用户显式调用 `/sdd` 是硬保证；skill 自动
匹配依赖模型识别，不是 100%。

新需求：

```powershell
python -m sdd start-work --work-item srdcloud-553377 --issue-url "https://..." --json
```

创建 Spec 前按需求类型选预设：修 bug、紧急、小改 → `l2-hotfix`；安全、
数据迁移、破坏性变更、公共 API → `l2-strict`；行为保持型重构、清理 →
`l2-refactor`；其余新需求 → `l2-standard`。用户已显式指定工作流时不追问，
直接使用；未指定时给出 2–4 个选项并默认推荐。工作流由创建 Spec 的人决定，
Agent 不要自行改工作流。CLI 参数是
`--workflow l2-standard|l2-hotfix|l2-strict|l2-refactor`。

恢复当前会话：

```powershell
python -m sdd resume --json
```

`resume` 优先读取 `.sdd/runtime/sessions/` 中当前会话的任务指针。  
一个仓库可以同时有多个活跃 Spec；不同会话各自绑定自己的 Spec。

进入陌生仓库、还没有 Spec，或需要同时看多个仓库时，可以先运行只读事实地图：

```powershell
python -m sdd explorer --json
python -m sdd explorer --repo ..\order-api --repo ..\order-web --json
python -m sdd explorer --workspace ..\workspace.json --json
```

`explorer` 不是 SDD 阶段，不进入 `next.action`，不写 `state.json` /
`events.jsonl` / `docs/specs`，默认不写文件。它只给 `context.md`、
`unknowns.md` 和 `sdd/context/` 提供带 `evidence` 的候选事实，不替代
`sdd context` 或 `context_bundle`。

归档时的知识沉淀是人工确认动作：Agent 可以运行
`python -m sdd recall harvest --spec <spec>` 提议候选，但只有人确认后才能加
`--write`；`sdd recall check` 是归档前 Gate 的一部分，不新增 SDD 阶段，
不写 `state.json` / `events.jsonl`。

## 2. 自动循环

1. 读取 `next.action`、`next.step_id`、`next.kind`、`next.prompt_file`、
   `next.artifact`、`next.done_when` 和 `next.context_bundle`。
   `decision_required=true` 时必须停止，把 `question` / `options` 交给人类。
2. 调研代码、测试、接口契约、ADR 和服务卡，写入 `context.md` 和 `unknowns.md`。
3. 生成 `next.artifact` 要求的内容；只读取 `context_bundle` 允许的路径，
   越界时停止并请求扩大范围。
4. 调用 `next.submit_with`：
   - 阶段产物：`python -m sdd submit --artifact <name> --file <path> --json`
   - 实现任务：`python -m sdd submit-task --task T-001 --evidence "..." --json`
5. 如果返回 `ok=false`，按 `errors` 修复并重新提交。
6. 如果返回 `awaiting_human_approval=true` 或 `human_checkpoint.required=true`，停止自动循环。
7. 人处理完后，下一次会话从 `resume` 继续，不要重新创建 Spec。

正常 `l2-standard` 循环中，每个阶段只暴露一个动作和一个提交命令：
`create_spec`、`write_spec`、`write_design`、`write_tasks`、
`implement_task`、`verify`、`human_merge`。新增治理能力不能把这个契约改成
“多动作批处理”。

## 3. 人类检查点

`l2-standard` 正常流程只有两个人类停止点：

| 检查点 | 谁做 | 主路径 |
|---|---|---|
| Spec 确认 | Agent 发起，人在对话回复口令 | `approve --request` → 展示摘要和口令 → 人回复 → `approve --confirm <code>` |
| 交付确认 | Agent 发起，人在对话回复口令 | `merge --request` → 展示摘要和口令 → 人回复 → `merge --confirm <code>` |

对话内确认的硬约束：

- Agent 必须先展示当前工件摘要和有效期，再让人类回复口令；不要让用户切到终端。
- 口令默认 30 分钟、单次使用，绑定 Spec、Gate 和当前工件摘要；过期、重复、
  错 Spec、错 Gate 或摘要变化都拒绝。
- Agent 只能在收到人类消息中的口令后执行 `--confirm`，不得自行生成、猜测或复用。
- 旧 `--human` 终端路径仍可用；审计字段以 `channel=chat` 区分对话内确认。

`l2-hotfix` 仍是两个停止点，但 G2 自动通过，设计使用轻量模板；高风险或命中
`risk_stop` 的需求不允许使用该预设。`l2-strict` 的 G0–G5 全部需要人工确认，
`verification.md` 还必须有独立审查章节，reviewer session 不能等于实现 session。

`approve`、`reapprove`、`merge`、`unblock`、`rewind`、`waive` 只能由人执行；
`--request` 只是签发口令，`--confirm` 必须由人类回复触发；MCP 不暴露这些工具。
人工命令可加 `--approver "张三 <zhang@example.com>"`；不传时取 Git 配置。
Agent 不传 `--approver`，也不得代替人执行这些命令。

`approve` 会把当前 `spec.md` 摘要写入 `approved_spec_digest`。审批后修改
Spec 必须先用 `python -m sdd change --spec <spec> --reason "..."` 登记
`change-set.md`，再由人执行 `reapprove`；存在 pending change-set 时
pre-commit、pre-push 与 CI 都会用 `G1-09` 阻断代码提交。纯文档/配置变更使用
`sdd change --docs-only` 显式登记，不允许静默跳过。

`check --check-git` 从 `git merge-base` 到 HEAD 审计分支全部 commit，
不再只看最近 20 条。需要定位链路时使用只读
`python -m sdd trace --test/--ac/--commit ... --json`；trace 不修改
state、events、change-set 或任何文件。

如果缺失 commit 的 Spec 仍是 `PR_READY` 且 `state.json` 记录了 `pr_url`，
`--check-git` 的错误会追加一行提示：先用 `python -m sdd doctor` 查看
`stale-specs`（会调用 `gh pr view <url> --json state,mergedAt`），确认 PR
已合并后再按人工 Gate 补 `sdd merge`。检查只提示，不自动改变 Spec 状态。

测试用 `@ac("AC-...")` 标记覆盖，`check` / `trace` 通过 AST 识别装饰器，
不 import 或执行测试模块。旧 docstring / `#` 注释 AC 字面量在过渡期仍计入
覆盖并输出 `legacy` warning；新测试必须使用装饰器。

需要离线查看同一个 Spec 的状态时，可运行只读
`python -m sdd view --spec <spec>`，默认写入
`.sdd/runtime/view/<spec>.html`；它只消费 status/events/board 与 Gate 记录，
不写审计文件，也不提供任何交互动作。

需要跨 Spec 查看整体进度时，可运行只读 `python -m sdd dashboard`。它只聚合
`board` / `metrics` / `inbox` / `events` 已有结果，可加 `--json` 或 `--html`；
HTML 只写入 `.sdd/runtime/`，不重新计算 Gate 规则，也不提供任何写操作。

仓库预设发布新版本后，只有人类可以执行
`python -m sdd upgrade-workflow --spec <spec> --to <name>@<version> --reason "..." --human`。
升级会替换 `workflow.json`、更新 `state.workflow` 并在 `workflow_history`
保留前后版本、审批人与原因；缺失 Gate 只进入 `inbox`，Agent 不得代执行。

当当前阶段的自动检查通过、但 Gate 要求人工时，`submit` / `submit-task` 会返回
`awaiting_human_approval=true` 和 `human_checkpoint`。Agent 必须停止，
不要继续调用 `complete`。人可以运行 `python -m sdd inbox --json` 查看所有待办。

`rewind` 只允许回到更早阶段，并且必须带 `--reason`。它会归档被作废的工件、
移动 Gate 报告、重置相关 Task，并在 `events.jsonl` 记录 `rewind` 事件。

`waive` 只接受可豁免且非 `redline` 的 required 检查，并要求 `--scope`、
`--reason`、未来 `--expires` 和 `--evidence`。豁免绑定当前 Spec 与 Gate 产物
哈希；产物变化或到期后自动失效。`G5-01` 等安全/证据链红线永远不可豁免。

Gate 报告会绑定当前产物的 SHA-256。批准后修改 `spec.md`、`design.md`、
`tasks.md` 的任务计划或 `verification.md`，CI 会失败并要求重新过 Gate 或回退。
任务执行导致的 `status`、`commit`、`done` 变化不在 `tasks.md` 哈希范围内。

Spec 创建时会把工作流预设快照到 `docs/specs/<Spec>/workflow.json`；后续修改
`sdd/workflows/` 不会影响旧 Spec。Agent 不得手工编辑该快照或 `state.json.workflow`。

`verification-evidence.jsonl` 记录真实执行命令、目录、时间、退出码、耗时、
输出摘要与哈希、产物哈希。只在 Markdown 写“已通过”不算测试证据。

`events.jsonl` 使用事件哈希链；`events --json` 的 `audit.valid=false` 时，
G5/CI 必须失败。Agent 不得通过重写事件文件“修复”审计失败。

schema 2 profile 只声明阶段、产物、Gate、检查项、人工检查点、风险标签和上下文
规则，仍由 `sdd/scripts/sdd.py` 解释。Agent 不得把状态机规则复制到 profile，
也不得用 `gate_checks` 关闭 required 检查。新增或修改 profile 后先运行
`python -m sdd workflow validate --file sdd/workflows/<name>.json`。

## 4. 强制边界

- 不直接编辑 `state.json`。
- 不手工编辑 `events.jsonl`；它是由 `sdd` 自动追加的审计流。
- 不跳过 `sdd submit` 的校验。
- 不伪造测试结果。
- 不把人工豁免当作 Agent 可用开关；`waive` 不暴露给 MCP，且安全红线不可豁免。
- 一次只做一个实现任务。
- 每个代码 Commit 只关联一个 Task，并带 `Spec-Id` / `Task-Id` trailer。代码提交
  按实际改动文件判定（`refactor` / `test` / `build` / `ci` 改到代码文件同样要求，
  纯文档不要求）；仓库 `commit_msg_mode=loose` 时首行允许 conventional commits，
  两个 trailer 可省但存在仍校验。不要用 `--no-verify` 绕过钩子。
- CI 必须通过 `python -m sdd check --all --stage ci --check-git`。
- 核心和模板由平台团队维护；业务仓库不要修改 `sdd/core.py`、`sdd/templates/`、`sdd/prompts/`。
- `sdd/manifest.json` 与 `sdd/VERSION` 必须提交；CI 用 manifest 校验核心没有被误改。

## 4.1 核心优势的工程约束

- 轻量：核心运行时只用 Python 标准库；不得把 MCP 依赖带入核心。
- 可自定义：流程变体只写 `sdd/workflows/*.json`，不得在其他模块复制阶段规则。
- 可溯源：每个 Gate 必须有稳定检查 ID、结构化结果、产物哈希和审计事件；
  `metrics --json` 必须能按检查 ID 聚合。

## 5. 仓库自带与零配置

- 平台团队维护 `sdd/` 核心，通过同步 PR 或 bot 推送到各业务仓库。
- 一线开发者只 `git clone`，不需要安装插件、注册 workflow 或维护个人配置。
- 仓库已有 `AGENTS.md` 时，只替换 `<!-- SDD:MANAGED:START -->` 到
  `<!-- SDD:MANAGED:END -->` 之间的托管块，其余内容保持不变。
- 业务仓库只维护 `sdd/config.json`、`sdd/context/` 和 `docs/specs/`，不要改核心。

## 6. MCP 是可选适配器

没有 MCP 时，CLI + 本文件 + `AGENTS.md` 可以跑完整流程。  
有 MCP 时，本地 MCP 调用同一个 `Workspace` 核心，提供结构化工具；共享 MCP 只提供
上下文、目录、只读查询和 Spec ID 预留，不能直接写同事的本地 clone。

## 7. 冲突处理

- 技术栈、目录、构建、测试和代码风格：以仓库现有 `AGENTS.md` 其他章节为准。
- SDD 阶段、提交方式、人工检查点和证据要求：以本文件和 `AGENTS.md` 托管块为准。
- 项目事实可以覆盖模板默认值；但不能覆盖 `approve`、`merge`、证据和 CI 校验。
