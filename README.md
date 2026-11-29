<div align="center">

<img src="site/assets/logo.svg" alt="SDD Kit" width="420">

# 把 SDD 装进仓库

**SDD Kit 把 SDD-L2 的工件、Gate 和证据链做成仓库里的状态机，而不是一份需要人执行的规范。**
Agent 按 `next.action` 推进，CLI 在每次提交时校验，CI 做最终硬校验；人在 SDD 流程内只做两个决定：确认 Spec，确认交付。

[![tests](https://github.com/RyanBrainNew/sdd-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/RyanBrainNew/sdd-kit/actions/workflows/tests.yml)
![version](https://img.shields.io/badge/version-0.11.1-5ee7a8)
![python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![license](https://img.shields.io/badge/license-Apache--2.0-5ee7a8)
[![site](https://img.shields.io/badge/site-GitHub%20Pages-5ee7a8)](https://ryanbrainnew.github.io/sdd-kit/)

[官网](https://ryanbrainnew.github.io/sdd-kit/) · [完整指南](docs/GUIDE.md) · [架构](ARCHITECTURE.md) · [Agent 协议](sdd/agent-contract.md) · [Runner 契约](deploy/runner/CONTRACT.md) · [Issues](https://github.com/RyanBrainNew/sdd-kit/issues)

</div>

---

SDD 的核心不是写出一份规范，而是让规范在每次提交时都能被验证。SDD Kit 把阶段、工件、Gate 和证据收进仓库：

- **一个状态机。** 阶段、工件校验、Gate 和审计事件只在 `sdd/scripts/sdd.py` 定义；MCP、Hook、CI 都只是薄适配，没有 MCP 也能跑完整流程。
- **一条命令。** 每个仓库执行一次 `sdd init`，开发者 clone 即用；任何能执行 shell 的 Agent 都走 `python -m sdd`，不绑定 IDE。
- **两个人工检查点。** SDD 流程内只有 Spec 确认和交付确认，其余由 `next.action` 推进；PR 审核与合并仍按仓库原有规则完成。
- **证据随 Git。** Spec、Gate 报告、测试证据、审批记录和事件哈希链都随代码提交，可复查、可追溯。

## 60 秒演示

下面是临时 demo 仓库里的真实运行结果（命令带 `--json`；为节省版面把 JSON 压成单行，只保留关键字段，`...` 表示省略了 `context_bundle`、`session` 等输出）：

```console
$ python -m sdd resume --json
{ "project": "order-api", "specs": [], "action": "create_spec", "start_with": "sdd start-work" }
$ python -m sdd start-work --work-item DEMO-001 --json
{ "spec_id": "SPEC-REQ-001", ... "human_checkpoint": { "required": true,
  "command": "python -m sdd approve --spec SPEC-REQ-001 --human --evidence \"需求已确认\"" } }
$ python -m sdd submit --artifact spec.md --file docs/specs/SPEC-REQ-001/spec.md --json
{ "ok": true, "artifact": "spec.md", "awaiting_human_approval": true,
  "message": "spec 已通过检查。现在停在人类审批点；不要继续写 design，也不要调用 approve。" }
$ python -m sdd approve --spec SPEC-REQ-001 --human --evidence "需求已确认" --json
{ "ok": true, "spec": "SPEC-REQ-001", "stdout": "[sdd] SPEC-REQ-001 approved -> SPEC_READY" }
$ python -m sdd submit --artifact design.md --file docs/specs/SPEC-REQ-001/design.md --json
{ "ok": true, "stage": "design", "completed": true, ... "next": { "state": "DESIGN_READY", "action": "write_tasks" } }
$ python -m sdd submit --artifact tasks.md --file docs/specs/SPEC-REQ-001/tasks.md --json
{ "ok": true, "stage": "tasks", "completed": true, ... "next": { "state": "IMPLEMENTING", "task": "T-001" } }
$ python -m sdd submit-task --task T-001 --evidence "python -m unittest tests.test_orders.OrderPolicyTests -v -> 2 passed" --json
{ "ok": true, "task": "T-001", "completed": true, ... "next": { "state": "VERIFYING" } }
$ python -m sdd verify --json
{ "ok": true, "kind": "verify", "stdout": "[sdd] run: python -m unittest discover -s tests -v\n[sdd] SPEC-REQ-001 verify passed" }
$ python -m sdd merge --spec SPEC-REQ-001 --human --evidence "交付已确认" --json
{ "ok": true, "spec": "SPEC-REQ-001", "stdout": "[sdd] SPEC-REQ-001 -> MERGED (交付已确认；下一步创建 PR)" }
```

两次 `approve` / `merge` 由人在终端执行；Agent 到 `human_checkpoint.required=true` 就停。`python -m sdd view --spec <spec>` 的 Gate 记录与 Task 视图（只读 HTML 截图）：

![sdd view 生成的 Gate 与 Task 只读视图](docs/assets/sdd-view.png)

## 它怎么工作

```mermaid
flowchart LR
  D[DRAFT<br/>写 Spec] -->|submit| S[SPEC_READY]
  S -->|人 approve| DS[DESIGN_READY]
  DS -->|submit| T[TASKS_READY]
  T -->|逐 Task 实现| I[IMPLEMENTING]
  I -->|全部任务完成| V[VERIFYING]
  V -->|Gate 通过| P[PR_READY]
  P -->|人确认交付| M[MERGED]
  M -->|Agent 开 PR| R[管理员合并]

  classDef gate fill:#2b2110,stroke:#ffc46b,color:#ffc46b;
  class S,P gate;
```

Agent 每次会话先运行 `python -m sdd resume --json`，读取唯一的 `next.action`、`next.submit_with` 和 `next.human_checkpoint`。它不需要猜阶段，也不应该问开发者“现在是什么阶段”。

| 检查点 | 人执行 | 之后发生什么 |
|---|---|---|
| Spec 确认 | `python -m sdd approve --spec <spec> --human` | Agent 继续设计和拆任务 |
| 交付确认 | `python -m sdd merge --spec <spec> --human` | 状态机进入 `MERGED`；Agent 创建 PR，由管理员合并 |

> `merge` 是交付确认，不执行 Git 合并。PR 的审核与合并仍在 GitHub 完成。

工作流在创建 Spec 时固定，之后仓库预设升级不会改变旧 Spec：

| 预设 | 适用场景 | 关键差异 |
|---|---|---|
| `l2-standard` | 默认 L2 需求 | G0 人工；G2 仅高风险人工；其余自动 |
| `l2-hotfix` | 紧急修复，低/中风险 | 轻量设计；高风险和 `risk_stop` 标签直接拒绝 |
| `l2-strict` | 安全、迁移、破坏性变更 | G0–G5 全部人工；验证需要独立审查人 |
| `l2-refactor` | 行为保持型存量改造 | schema 2；强调改动边界、回归证据与可回滚 |

## 真实工件

不是格式说明，而是仓库里正在提交的审计面。完整文件见 [SPEC-DEVTOOLS-002](docs/specs/SPEC-DEVTOOLS-002/)。

```markdown
# spec.md
### FR-001 官方标准符合性与核心优势基线

- 用户场景：平台维护者、合规人员和业务团队在接入或审计前判断当前能力边界，不依赖口头说明。
- 验收条件：
  - AC-001-1：Given 标准符合性文档已生成，When 审阅任一官方 P0–P5 或 G0–G5 条目，Then 该条目包含实现状态、对应内部动作、证据类型、责任角色和缺口说明，且状态只取“已自动、已人工、部分实现、未实现”之一。【执行路径：本地单元测试 + 人工评审】

# tasks.md（列已压缩）
| Task ID | 任务描述 | 关联FR/AC | 单元测试类/方法 | 状态 |
|---|---|---|---|---|
| T-001 | 实现 FEAT 元数据、PRD 结构化追溯、G0/G1 独立检查项和稳定报告 | FR-001；FR-002；AC-001-3；…；AC-002-5 | `tests.test_evolution.TraceabilityTests#test_feat_and_prd_chain` | Done |

# gates.md
| Gate | State | Mode | Result | Evidence | At |
| --- | --- | --- | --- | --- | --- |
| G4 | VERIFYING | auto | PASS | T-001 至 T-010 全部完成；G4 复核通过；补充章节追加与 Python AST 测试扫描回归。 | 2026-11-23T14:06:52+08:00 |
| G5 | PR_READY | auto | PASS | 全量 138 项测试 136 通过、2 跳过；sdd verify 证据与 AC 覆盖通过；独立审查和事件链有效。 | 2026-11-23T14:14:49+08:00 |
```

## 快速开始

前置条件：Python 3.11+、Git；CI 可选（不装 CI 仍可本地校验）。所有命令在仓库根目录执行。

### 1. 平台团队：每个仓库接入一次

Windows 可先装 console script；不需要 pip、Node 或手动 clone：
```powershell
irm https://raw.githubusercontent.com/RyanBrainNew/sdd-kit/main/install.ps1 | iex

cd <repo>
sdd init --project order-api --test-command "python -m pytest -q" --ci gitlab
```
macOS / Linux 或不想安装时，从 sdd-kit checkout 执行同一实现：
```bash
git clone https://github.com/RyanBrainNew/sdd-kit
cd sdd-kit
python -m sdd init --target <repo> --project order-api --test-command "python -m pytest -q" --ci gitlab
```

`sdd init` 自动区分 install 与 repair：新仓库复制 `sdd/` 核心；已接入仓库默认只补齐缺失文件。
它会合并 `AGENTS.md` 托管块、写入 manifest、创建 `docs/` 布局与 `docs/prd-index.md`、安装 Git Hook 和 CI 模板，
最后运行 `verify-core` / `verify-agent`。已有 `AGENTS.md` 不会被覆盖，重复执行是幂等的。
`--dry-run` 只打印计划不写文件；`--json` 输出稳定字段；`--force` 只刷新核心，保留
`sdd/config.json`、`sdd/context/`、`docs/specs/` 和已有 hooks。旧入口
`python bootstrap.py --target <repo>` 仍可用，会打印弃用提示，调用同一实现。

### 2. 开发者：每次会话恢复
```powershell
git clone <repo>
cd <repo>
python -m sdd resume --json
```

没有当前需求时，只问一次工作项，然后运行 `python -m sdd start-work --work-item <id> --json`。

### 3. 把这段发给 Agent
> 在仓库根目录先运行 `python -m sdd resume --json`，按返回的 `next.action` 推进；不要问我 SDD 阶段，遇到 `human_checkpoint` 就停下，把要执行的命令给我。

### 4. 合并前：跑同一组校验
```powershell
python -m unittest discover -s tests -v
python -m sdd verify-core
python -m sdd verify-agent
python -m sdd check --all --stage ci --check-git
```

CI 执行同一组命令。核心被改、托管块漂移、工件缺失或证据不真实都会失败。

## 常用命令

完整命令见 [sdd/README.md](sdd/README.md)。`--json` 方便 Agent 解析；人看时可以去掉。

| 目的 | 命令 | 执行者 |
|---|---|---|
| 初始化 / 修复仓库 | `sdd init` | 平台团队 |
| 恢复 / 开始 | `sdd resume` · `sdd start-work` | Agent |
| 提交阶段工件 | `sdd submit --artifact spec.md\|design.md\|tasks.md --file <path>` | Agent |
| 完成一个任务 | `sdd submit-task --task T-xxx --evidence "..."` | Agent |
| 生成 PR 正文 | `sdd report` | Agent |
| 确认 Spec | `sdd approve --human` | 人 |
| 确认交付 | `sdd merge --human` | 人 |
| 预设升级 | `sdd upgrade-workflow --to <name>@<version> --human` | 人 |
| 范围变化 / 回退 / 解阻 / 豁免 | `sdd reapprove` · `sdd rewind` · `sdd unblock` · `sdd waive` | 人 |
| 校验 | `sdd check --all --stage ci` | CI |
| 观察与追溯 | `sdd dashboard` · `sdd board` · `sdd inbox` · `sdd metrics` · `sdd events` · `sdd trace` · `sdd view` · `sdd explorer` | 人 / Agent |

## 升级 sdd-kit 核心

平台团队升级时，只替换 `sdd/` 核心，不碰业务仓库的配置和审计工件：

```powershell
# 从新版本 checkout 执行；已安装 console script 时也可在业务仓库执行 sdd init --force
python -m sdd init --target <repo> --source <new-sdd-kit> --force
```

升级后按顺序运行 `python -m sdd manifest --write`、`python -m sdd verify-core`、
`python -m sdd verify-agent`、`python -m sdd check --all --stage ci --check-git`。
`sdd/config.json`、`sdd/context/` 和 `docs/specs/` 归业务团队维护，不能随核心覆盖；
旧 Spec 的 `workflow.json` 快照也不会被新预设改写。推广与回滚步骤见 [ADOPTION.md](ADOPTION.md)。

## 当前版本 0.11.1

0.11.1 补充 `retro YYYY-MM-DD` source 校验；0.11.0 新增知识沉淀层 `sdd recall harvest|check|list`：归档前从 spec、Gate、返工和
review 证据提取候选，`check` 校验 scope/source、标记 stale 条目并比对生成的
`sdd/context/index.md`；`resume` 的 `context_bundle` 按 scope 取 top-N。
0.10.0 的初始化、看板和 explorer 能力保持不变。

| 状态 | 内容 |
|---|---|
| 已交付 | [只读 HTML 视图 #1](https://github.com/RyanBrainNew/sdd-kit/issues/1) · [外部 Runner 契约 #2](https://github.com/RyanBrainNew/sdd-kit/issues/2) · [固定预设升级 #3](https://github.com/RyanBrainNew/sdd-kit/issues/3) · [治理闭环 #8](https://github.com/RyanBrainNew/sdd-kit/issues/8) · [统一初始化 #29](https://github.com/RyanBrainNew/sdd-kit/issues/29) · [只读仓库事实地图 #30](https://github.com/RyanBrainNew/sdd-kit/issues/30) · [总览看板 #31](https://github.com/RyanBrainNew/sdd-kit/issues/31) · [知识沉淀层 #36](https://github.com/RyanBrainNew/sdd-kit/issues/36) |
| 总纲 | [轻量、可自定义、全链路可溯源的执行内核 #7](https://github.com/RyanBrainNew/sdd-kit/issues/7) |

未开发能力不会出现在命令表里，也不会在站点上冒充已交付。

## 知识沉淀（sdd recall）
`harvest` 默认只输出候选，`--write` 才落盘且按 id 幂等；`check` 校验 front-matter/source、source 变更后标 stale 并比对生成索引，`list` 浏览条目。完整样例见 [convention](sdd/context/conventions/CONV-0001-example.md) 与 [pitfall](sdd/context/pitfalls/PIT-0001-example.md)，字段说明见 [sdd/context/README.md](sdd/context/README.md)。

## 文档

| 文档 | 内容 |
|---|---|
| [docs/GUIDE.md](docs/GUIDE.md) | 完整接入、架构、MCP、全部命令与 FAQ |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 设计取舍、模块边界与分阶段落地 |
| [ADOPTION.md](ADOPTION.md) | 从单仓库试点到多仓库推广 |
| [LANDSCAPE.md](LANDSCAPE.md) | 与 OpenSpec、Spec Kitty、Trellis 等方案的边界 |
| [docs/STANDARD-CONFORMANCE.md](docs/STANDARD-CONFORMANCE.md) | P0–P5 / G0–G5 的实现、证据与缺口 |
| [sdd/agent-contract.md](sdd/agent-contract.md) | Agent 自动循环与人类检查点契约 |
| [sdd/README.md](sdd/README.md) | 业务仓库内的执行手册 |
| [sdd/mcp/README.md](sdd/mcp/README.md) · [deploy/README.md](deploy/README.md) | 可选 MCP 适配器与共享部署 |
| [docs/GITHUB-ABOUT.md](docs/GITHUB-ABOUT.md) | 仓库 About 文案、Topics 与 Homepage |

## 仓库结构

```text
AGENTS.md                  # 项目规则 + SDD 托管块
bootstrap.py               # 兼容 shim；调用 sdd init 的同一实现
docs/                      # GUIDE、prd-index、specs/<Spec ID>/
sdd/                       # scripts/sdd.py（唯一状态机）、core/cli/dashboard、explorer、
                           # workflows、templates、prompts、context、reports、mcp
site/                      # GitHub Pages 官网
tests/                     # 单元、CLI、站点与集成测试
```

## 怎么看 docs/ 产物

`docs/` 是随代码提交的审计面，不是官网。入口是 `docs/prd-index.md`：先按工作项或 FEAT 找到 Spec ID，再进入 `docs/specs/<Spec ID>/`。

如果只看三份：`spec.md` 看范围，`gates.md` 看结论，`verification.md` 看证据。完整阅读顺序、角色视角和审计方法在 [GUIDE](docs/GUIDE.md)。

| 文件 | 回答什么问题 | 谁维护 |
|---|---|---|
| `spec.md` / `design.md` | 做什么、不做什么、怎么做、风险与回滚 | Agent 写，`sdd submit` 校验 |
| `tasks.md` | 怎么拆、每条 AC 由哪个 Task/测试覆盖 | Agent 写，CLI 校验 |
| `verification.md` | 每条 AC 怎么验、跑了什么命令、结果如何 | Agent 写，`sdd verify` 追加证据 |
| `gates.md` | G0–G5 是否通过、人工还是自动、证据和时间 | CLI 追加 |
| `context.md` / `unknowns.md` / `decisions.md` | 调研事实、未决问题、关键取舍 | Agent 维护 |
| `workflow.json` / `state.json` / `events.jsonl` | 固定的工作流、当前状态、审批与哈希链 | 只能由 CLI 写 |
| `verification-evidence.jsonl` / `PR_BODY.md` | 原始测试证据 / 生成的 PR 正文 | `sdd verify` / `sdd report` |

不想直接读 JSON 时，用 `python -m sdd dashboard` 看跨 Spec 总览，用 `python -m sdd view --spec <spec>` 看单 Spec 详情；`python -m sdd board` 看整体进度；`python -m sdd events --spec <spec>` 看审计链；`python -m sdd trace --test/--ac/--commit ...` 反查 test、AC、commit 到 Spec 的链路。

`gates.md` 是摘要；详细检查在 `sdd/reports/<Spec ID>/gateN-report.md`。不要手改
`state.json`、`events.jsonl`、`gates.md`、`workflow.json` 或 `verification-evidence.jsonl`。
`docs/` 只随代码提交，`site/` 才是公开发布的官网。

## 适合与不适合

**适合**

- 多个业务仓库，需要统一 L2 流程与审计证据
- 团队混用不同 Agent 或 IDE
- 已有 `AGENTS.md`，希望增量接入
- Git 与 CI 已是默认基础设施

**不适合**

- 单人一次性脚本，没有 Spec、Gate 或合并流程
- 没有 Git 或 CI，无法留下可校验证据
- 需要集中式 Web 审批台；当前只有 CLI 与 MCP
- 希望工具替代需求判断或代码评审

OpenSpec、Spec Kitty、Trellis 更偏“把 SDD 做成顺手的 Agent 工作流”；sdd-kit 额外把
公司 L2 的 Gate、证据链和 CI 硬校验放进仓库。它们可以叠用，不是替代关系；选型对照见
[LANDSCAPE.md](LANDSCAPE.md)。

## 开发

只使用 Python 标准库；MCP 依赖隔离在 `sdd/mcp/requirements.txt`。

```powershell
$env:PYTHONIOENCODING='utf-8'
python -m unittest discover -s tests -v
python -m sdd verify-core
python -m sdd verify-agent
python -m sdd check --all --stage ci --check-git
```

修改受保护文件后，更新 `sdd/VERSION` 并重新生成 manifest：

```powershell
python -m sdd manifest --write
```

`sdd/manifest.json` 与 `sdd/VERSION` 必须提交，不能加入 `.gitignore`。

贡献时先在 Issue 说明工作项与影响面，从 `main` 切分支并保持 diff 聚焦。修改核心需同步测试、README、`sdd/agent-contract.md` 和相关提示词；`approve`、`reapprove`、`merge`、`unblock`、`rewind`、`waive` 只能由人执行。

## 许可证

本项目采用 [Apache License 2.0](LICENSE)。允许商用、修改和分发；分发时需保留版权与许可声明，在修改过的文件中标注修改，并保留随附的 `NOTICE`（如有）。

Copyright 2026 RyanBrainNew

---

<div align="center">

**SDD Kit 0.11.1** · 把 SDD 装进仓库

</div>
