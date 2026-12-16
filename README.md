<div align="center">

<img src="site/assets/logo.svg" alt="SDD Kit" width="420">

# 把 SDD 装进仓库

**SDD Kit 把 SDD-L2 的工件、Gate 和证据链做成仓库里的状态机，而不是一份需要人执行的规范。**
Agent 按 `next.action` 推进，CLI 在每次提交时校验，CI 做最终硬校验。人只在两个判断点回终端：确认 Spec，确认交付。

[![tests](https://github.com/RyanBrainNew/sdd-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/RyanBrainNew/sdd-kit/actions/workflows/tests.yml)
![version](https://img.shields.io/badge/version-0.15.12-5ee7a8)
![python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![license](https://img.shields.io/badge/license-Apache--2.0-5ee7a8)
[![site](https://img.shields.io/badge/site-GitHub%20Pages-5ee7a8)](https://ryanbrainnew.github.io/sdd-kit/)

[官网](https://ryanbrainnew.github.io/sdd-kit/) · [完整指南](docs/GUIDE.md) · [架构](ARCHITECTURE.md) · [Agent 协议](sdd/agent-contract.md) · [Runner 契约](deploy/runner/CONTRACT.md) · [Issues](https://github.com/RyanBrainNew/sdd-kit/issues)

</div>

---

SDD 的核心不是写出一份规范，而是让规范在每次提交时都能被验证。SDD Kit 把阶段、工件、Gate 和证据收进仓库：

- **一个状态机。** 阶段、工件校验、Gate 和审计事件只在 `sdd/scripts/sdd.py` 定义；MCP、Hook、CI 都只是薄适配，没有 MCP 也能跑完整流程。
- **一条命令。** 每个仓库执行一次 `sdd init`，开发者 clone 即用；任何能执行 shell 的 Agent 都走 `python -m sdd`，不绑定 IDE。
- **两个人工检查点。** SDD 流程内只有 Spec 确认和交付确认；Agent 发一次性口令，人只在对话里回复，其余由 `next.action` 推进。
- **证据随 Git。** Spec、Gate 报告、测试证据、审批记录和事件哈希链都随代码提交，可复查、可追溯。

## 人只做三件事

终端里只有三件事；其余都是与 Agent 的对话。

| 什么时候 | 人做什么 | 命令 |
|---|---|---|
| 安装（一次） | 安装 `sdd` 命令 | `irm https://raw.githubusercontent.com/RyanBrainNew/sdd-kit/main/install.ps1 \| iex` |
| 接入（每仓库一次） | 初始化仓库 | `sdd init` |
| 每个需求（两次） | 在对话里回复一次性口令 | Agent 运行 `sdd approve --request` / `sdd merge --request`，你回复“确认 <口令>” |

对话内确认是主路径：Agent 先展示范围摘要、口令和有效期，你回复口令后它才执行 `--confirm`；口令默认 30 分钟、单次有效，并绑定当前 `spec.md` / `PR_BODY.md` 摘要。旧 `sdd approve --human` / `sdd merge --human` 仍可用；MCP 不暴露人工动作，审计记录会区分 `channel=chat`。

## 60 秒演示

### ① 终端（一次）：安装并初始化
```powershell
irm https://raw.githubusercontent.com/RyanBrainNew/sdd-kit/main/install.ps1 | iex
cd <你的仓库>
sdd init
```
下载通过 `curl` / `curl.exe` 的 `--max-time` 做硬截止，覆盖响应头和响应体；默认总预算 300 秒、单次尝试 60 秒，重试和脚本重跑都用 `--continue-at -` 从已下载字节续传，不再从头下载。部分文件保留在临时缓存里，只有 404 或下载后 zip 校验失败才删除；每 10 秒打印已下载字节/百分比。可用 `-TimeoutSec` / `SDD_DOWNLOAD_TIMEOUT` 调整总预算，用 `-AttemptTimeoutSec` / `SDD_DOWNLOAD_ATTEMPT_TIMEOUT` 调整单次尝试；需要代理时用 `-Proxy <url>` 或 `SDD_PROXY`（优先于 `HTTPS_PROXY`），地址原样传给 curl `--proxy`。失败时按提示检查代理/网络，或下载 release 的 `sdd-kit.zip` 后直接用 `-SourcePath .\sdd-kit.zip` 离线安装（也接受解压后的目录）。`sdd init` 会自动探测测试命令（含 `app/` 等任意深度 `package.json`，按 test → typecheck → lint → build 兜底）；探测到就写进 `sdd/config.json`，可用 `--test-command` 覆盖。

### ② 对 Agent 说一句话
> 用 sdd 开始做订单导出功能

Agent 会运行 `python -m sdd resume --json`，和你确认需求、写 Spec，然后停在 Spec 确认。

### ③ 对话里回复口令（两次）
Agent 会展示范围摘要和类似“请在对话里回复：确认 7K2M-9QX4（30 分钟内有效）”的提示。你回复口令后，Agent 执行 `sdd approve --confirm` 或 `sdd merge --confirm`；确认交付后才用 `PR_BODY.md` 创建 PR，审核与合并仍由管理员完成。

旧终端路径仍兼容：
```powershell
sdd approve --spec SPEC-REQ-001 --human --evidence "需求已确认"
# Agent 继续设计、拆任务、实现、验证
sdd merge --spec SPEC-REQ-001 --human --evidence "交付已确认"
```

## 触发方式：显式 / 自动 / 兜底

`sdd init` 检测或按 `--agents` 指定 `.claude/.agents/.codex/.cursor` 并生成 skill 与 `/sdd` 入口（`--no-skill` 可跳过）；重复 init 只更新未被用户改动的托管块。

| 层 | 触发方式 | 确定性 |
|---|---|---|
| 1 | 显式 `/sdd <需求描述>` | 硬保证：用户主动调用就一定进入流程 |
| 2 | skill 自动匹配“新增功能 / 修复 bug / 重构”类请求 | 高，但依赖模型识别，不是硬保证 |
| 3 | `AGENTS.md` 托管块 | 兜底，最弱，Agent 可能忽略 |

只有第一层是硬保证；自然语言可能不触发，补 `/sdd ...`；不承诺“100% 无感”，三层都回到 `sdd resume --json` → `next.action`。选路见 [GUIDE](docs/GUIDE.md)。

## 快速开始

前置条件：Python 3.11+、Git。所有命令在仓库根目录执行。

主路径只有一条初始化命令：
```powershell
irm https://raw.githubusercontent.com/RyanBrainNew/sdd-kit/main/install.ps1 | iex
cd <你的仓库>
sdd init
```
`sdd init` 会复制或补齐 `sdd/` 核心、合并 `AGENTS.md` 托管块、写入 manifest、创建 `docs/` 布局、安装 hooks 和 CI 模板，最后运行 `verify-core` / `verify-agent`。重复执行是幂等的。

### 接入后怎么确认真的生效

在仓库根目录运行 `sdd doctor`。它只读检查 `sdd/` 是否已入 Git、`HEAD` 中的 `AGENTS.md` 是否含托管块、hooks 是否可用、`test_commands` 是否非空、版本是否一致以及入口是否可执行；`stale-specs` 还会核对 `PR_READY` Spec 的 PR 是否已经合并，漏回写时给出补签命令，`gh` 不可用时只降级为 warning。每个失败项都给出修复命令。任何 error 都会返回非零退出码，warning 不影响退出码。装了新版却仍跑旧版时：安装入口直接执行安装版的 `sdd/launcher.py`，不会再让当前仓库里的旧 `sdd/` 静默遮蔽已安装 CLI；若 `sdd --version` 仍是旧版本，说明 PATH 里还是升级前的 shim，重新执行安装命令即可；若版本已是新版但 stderr 提示“repository sdd/VERSION is …”，运行 `sdd upgrade` 升级项目核心（见 #69），两边版本相同不会提示；需要临时运行仓库内核心时显式执行 `sdd --local ...` 或 `python -m sdd ...`，`sdd --kit ...` 可显式声明使用安装版。

可选参数只在需要时加：

| 参数 | 什么时候需要 | 示例 |
|---|---|---|
| `--project` | 目录名不是想要的项目 ID | `sdd init --project order-api` |
| `--test-command` | 探测不到，或要覆盖探测结果 | `sdd init --test-command "python -m pytest -q"` |
| `--ci` | 需要生成 GitHub / GitLab CI 模板 | `sdd init --ci gitlab` |
| `--commit-msg-mode` | 既有仓库使用 `feat(nav): ...` 约定 | `sdd init --commit-msg-mode loose` |
| `--agents` | 仓库没有 agent 目录，或要指定入口 | `sdd init --agents codex,claude` |
| `--target` | 从 sdd-kit 源码目录初始化另一个仓库；macOS / Linux 未安装 console script 时 | `python -m sdd init --target <repo>` |
| 升级已接入仓库 | 先 dry-run 看计划；同版本幂等，高版本拒绝 | `sdd upgrade --dry-run` |
| `--dry-run` | 先看计划，不写文件 | `sdd init --dry-run` |
| `--json` | Agent 或脚本解析稳定字段 | `sdd init --json` |
| `--no-hooks` / `--no-agent` / `--no-skill` | 暂不安装 hooks / 不改 `AGENTS.md` / 不生成 skill 与入口 | `sdd init --no-hooks` |
| `--source` | 离线或指定核心来源 | `sdd init --source <kit>` |

为什么我的仓库没有 /sdd？没有 agent 目录时 init 会提示“未检测到 agent 目录，未安装 /sdd”；运行 `sdd init --agents codex`（可选 `claude,agents,codex,cursor`，逗号分隔）即可补装。

平台团队批量接入、试点选择和回滚步骤见 [ADOPTION.md](ADOPTION.md)。旧入口 `python bootstrap.py` 保留为兼容 shim，会打印弃用提示。Agent 每次会话从 `python -m sdd resume --json` 开始，读取 `next.action`；你不需要记 `DRAFT`、`SPEC_READY` 这些阶段名。

## 它是怎么做到的（证据链）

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

Agent 每次读取 `next.action`、`next.submit_with` 和 `next.human_checkpoint`；CLI 重新校验每次提交，不通过就按 `errors` 修复。到 `human_checkpoint.required=true` 必须停。

| 检查点 | 人做什么 | 之后发生什么 |
|---|---|---|
| Spec 确认 | 看摘要，回复 Agent 给出的一次性口令 | Agent 执行 `approve --confirm`，继续设计和拆任务 |
| 交付确认 | 看交付摘要，回复一次性口令 | Agent 执行 `merge --confirm`；状态进入 `MERGED`，再创建 PR |

> `merge` 是交付确认，不执行 Git 合并。

每次提交都会留下 `spec.md`、`design.md`、`tasks.md`、`verification.md`、`gates.md`；Gate 报告绑定产物哈希，`verification-evidence.jsonl` 记录测试命令、退出码和输出哈希，`events.jsonl` 是不可手工改写的哈希链。完整的 8 条 CLI transcript（含 `--json` 输出）见 [GUIDE §6](docs/GUIDE.md#6-一次需求的-cli-全链路)。只读查看用 `sdd dashboard`（跨 Spec）和 `sdd explorer`（仓库事实地图）。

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

- 验收条件：
  - AC-001-1：Given 标准符合性文档已生成，When 审阅任一 P0–P5 / G0–G5 条目，Then 该条目包含实现状态、对应内部动作、证据类型、责任角色和缺口说明。【执行路径：本地单元测试 + 人工评审】

# tasks.md（列已压缩）
| Task ID | 任务描述 | 关联FR/AC | 单元测试类/方法 | 状态 |
|---|---|---|---|---|
| T-001 | 实现 FEAT 元数据、PRD 追溯、G0/G1 检查项 | FR-001；AC-001-3 | `tests.test_evolution.TraceabilityTests#test_feat_and_prd_chain` | Done |

# gates.md
| Gate | State | Mode | Result | Evidence | At |
|---|---|---|---|---|---|
| G4 | VERIFYING | auto | PASS | T-001 至 T-010 全部完成；G4 复核通过。 | 2026-11-23T14:06:52+08:00 |
| G5 | PR_READY | auto | PASS | 全量 138 项测试 136 通过、2 跳过；证据与 AC 覆盖通过。 | 2026-11-23T14:14:49+08:00 |
```

`python -m sdd view --spec <spec>` 的 Gate 与 Task 只读视图：

![sdd view 生成的 Gate 与 Task 只读视图](docs/assets/sdd-view.png)

## 常用命令

完整命令与参数见 [sdd/README.md](sdd/README.md)。`--json` 方便 Agent 解析；人看时可以去掉。

### 人（Agent 会给出确切命令）
| 目的 | 命令 |
|---|---|
| 确认 Spec | Agent `sdd approve --spec <spec> --request`；人回复口令，Agent `--confirm <code>` |
| 确认交付 | Agent `sdd merge --spec <spec> --request`；人回复口令，Agent `--confirm <code>` |
| 旧终端路径 | `sdd approve --spec <spec> --human --evidence "需求已确认"` · `sdd merge --spec <spec> --human --evidence "交付已确认"` |
| 范围变化 / 回退 / 解阻 / 豁免 | `sdd reapprove` · `sdd rewind` · `sdd unblock` · `sdd waive`（全部 `--human`） |
| 预设升级 | `sdd upgrade-workflow --to <name>@<version> --human` |

`approve` / `merge` 是人工判断点，不是普通 CLI 步骤；Agent 代跑会破坏“谁在什么证据上批准了什么”的审计语义。

### Agent
| 目的 | 命令 |
|---|---|
| 恢复 / 开始 | `sdd resume` · `sdd start-work` |
| 提交阶段工件 | `sdd submit --artifact spec.md\|design.md\|tasks.md --file <path>` |
| 完成一个任务 | `sdd submit-task --task T-xxx --evidence "..."` |
| 验证 / 生成 PR 正文 | `sdd verify` · `sdd report` |
| 观察与追溯 | `sdd dashboard` · `sdd board` · `sdd inbox` · `sdd events` · `sdd trace` · `sdd view` · `sdd explorer` |

### CI
| 目的 | 命令 |
|---|---|
| 全量硬校验 | `sdd check --all --stage ci --check-git` |
| 接入完整性 / 核心 / 托管块 | `sdd doctor` · `sdd verify-core` · `sdd verify-agent` |

## 升级已接入的项目
旧版初始化的仓库直接执行 `sdd upgrade`：比较仓库与 CLI 版本后覆盖 `sdd/` 核心和三条 hooks，补齐 config 缺失字段，重排 AGENTS 托管块并刷新 agent 入口；`docs/specs/`、`sdd/reports/`、`.sdd/runtime/` 和用户配置保留。先 `sdd upgrade --dry-run` 看文件清单，再执行 `sdd upgrade`；同版本重复执行无改动，仓库版本更高会拒绝。

升级会覆盖 `.githooks/` 和核心文件，先提交或 stash 当前改动；回滚用 `git restore sdd .githooks AGENTS.md .gitignore docs/prd-index.md`，或 revert 升级提交后重跑 `sdd manifest --write`。推广步骤见 [ADOPTION.md](ADOPTION.md)。
## 当前版本 0.15.12
0.15.12 修复 #108：慢网安装改为断点续传。curl 下载使用 `--continue-at -`，超时/连接中断保留 `sdd-kit.zip` 并在下一轮从已有字节继续；默认总预算 300 秒、单次尝试 60 秒，可用 `-TimeoutSec` / `SDD_DOWNLOAD_TIMEOUT` 与 `-AttemptTimeoutSec` / `SDD_DOWNLOAD_ATTEMPT_TIMEOUT` 覆盖；每 10 秒输出字节和百分比；下载完成用 `ZipFile.OpenRead` 校验，坏包删除并报错；新增 PS 5.1/pwsh 双运行时 Range 慢速服务器回归。0.15.11 修复 #106：Windows PowerShell 5.1 下 `-SourcePath` zip 安装不再使用 `Expand-Archive -Force`（其内部三参 `ExtractToDirectory` 在 .NET Framework 4.x 不存在），两处解压统一改为两参 `[IO.Compression.ZipFile]::ExtractToDirectory`，先建目标目录、覆盖前清空；新增 powershell.exe 5.1 与 pwsh 双运行时 zip 安装回归。0.15.10 修复 #86：`install.ps1 -SourcePath` 现在直接接受 release 的 `sdd-kit.zip`（按 `.zip` 扩展名或 ZIP 文件头识别），自动解压到临时目录、校验 `sdd/scripts/sdd.py` 后走原有目录安装逻辑；失败时给出可执行提示并清理临时文件，传目录的行为保持不变。0.15.9 修复 Windows 控制台中文乱码与 `start-work` 输出过大：CLI 和 hook 启动时统一 UTF-8 输出，Windows hook 自动切到 65001；`start-work` 默认只返回 `work_order.next`、`prompt_file` 和必需状态，`--full` 才返回完整上下文，DRAFT 阶段只注入与允许路径相关的上下文。0.15.8 统一 CLI 输出与 JSON 信封：#95 修复 `check` 非 JSON 模式只打印空 `Spec/State/Next` 的问题，成功时输出 `check passed`，失败时逐条打印 errors 并返回非零；补齐 `sdd start` 兼容命令，让任务卡片里的 In Progress 步骤可以直接执行；`approve`、`submit-task`、`complete`、`resume` 统一返回 `{ok, spec, state, errors, next}`，空仓库 `resume` 同时提供 `next.action=create_spec`。0.15.7 修复三个自动生成物问题：PR_BODY 统一解析 `Out-of-Scope`，不再误报信息不足；`sdd verify` 自动填好 AC 覆盖表、结果和 Gate 5 结论，验证通过后可直接 `complete`；`next.done_when` 明确要求通过 `sdd submit`（内部执行 `sdd index`）同步 FEAT 映射。
0.15.6 补齐 PRD 追溯索引的 FEAT 链接片段校验：映射定位串里的 `#FEAT-xxx` 必须与同一行 FEAT 列精确相等，多个不同片段、渲染锚点（如 `#feat-001-用户登录`）、大小写或后缀不一致都会阻断并指出行号与原文；`source: repo` 模式还要求 `docs/prd.md` 存在对应 FEAT 标题或锚点，未写片段的行保持原行为。0.15.5 修复阶段化提交与证据入库：#92 允许 `sdd init` 后首笔不带 Spec-Id 的 bootstrap 提交，Spec 单文件提交不再要求 design/tasks 同时暂存，Tasks 阶段允许引用计划中的测试（测试定义改在 G4/verify 校验）；#93 在 `submit` / `verify` / `complete` 后打印需要 `git add` 的路径清单，并把 `docs/specs/**/state.json`、`workflow.json` 加入 Git 白名单。0.15.4 补齐代码提交与 Spec 联动校验：代码提交不再只看 commit type，而是按实际改动文件判断，`refactor` / `test` / `build` / `ci` 改到代码文件时同样要求且只允许一个 `Task-Id`，纯文档提交不误伤；CI 的 `--check-git` 在代码改动但 Spec 工件未动且无 `docs-only` 声明时阻断，并给出补 Spec 或登记无行为变更的具体命令。0.15.3 修复 Windows PowerShell 5.1 的 `-TimeoutSec` 只覆盖响应头、慢速响应体仍会挂起的问题：下载改用 `curl` 的 `--max-time` 强制总预算，并补充慢速 body 回归测试。0.15.2 修复 Windows 安装器默认下载路径在弱网下无限挂起：所有 HTTP 下载带 60 秒总超时和有限重试，失败时输出 URL、耗时、错误类型以及 `-SourcePath` / 代理网络提示，并清理临时文件；超时不会回退到 `main`。可用 `-TimeoutSec` / `SDD_DOWNLOAD_TIMEOUT` 和 `-MaxAttempts` / `SDD_DOWNLOAD_ATTEMPTS` 覆盖默认值。
0.15.1 新增 `sdd doctor` 的 `stale-specs` 检查：对 `PR_READY` 且记录了 `pr_url` 的 Spec 用 `gh` 核对 PR；已合并却未回写的给出对话口令与 `--human` 两种补签命令，`gh` 不可用/未登录/网络失败只降级 warning，不误报 error。`check --check-git` 的“没有 Spec-Id commit”报错也会提示先确认该 Spec 的 PR 是否已合并。0.15.0 新增 `approve` / `merge` 一次性口令：Agent 在人工 Gate 展示范围摘要、口令和有效期，人在对话里回复口令即可完成确认；口令绑定当前 `spec.md` / `PR_BODY.md` 摘要，默认 30 分钟、单次有效，过期、重复、错 Spec/Gate 或摘要变化都会拒绝，旧 `--human` 路径保留。0.14.8 修复 CI 浅克隆导致 Spec PR 在 `PR_READY` 必红：test job 检出完整历史以计算 merge-base，缺基线错误补充 `fetch-depth: 0` 提示，`--check-git` 的校验强度不变。0.14.7 新增 `sdd upgrade`：一次性升级 0.11.x/0.12.x 初始化的仓库，比较版本后覆盖核心与 hooks、补齐 config、重排 AGENTS 托管块并刷新 agent 入口，支持 `--dry-run`、同版本幂等和高版本拒绝。0.14.6 新增 `sdd init --agents`：无 agent 目录的仓库也能显式安装 skill 与 `/sdd` 入口；未传时按 `CODEX_THREAD_ID`、Claude Code、Cursor 环境变量探测，仍无命中则明确提示“未检测到 agent 目录，未安装 /sdd”并给出补装命令。0.14.5 修复安装版入口被仓库旧 `sdd/` 遮蔽：Windows、PowerShell 与 POSIX shim 统一通过 `sdd/launcher.py` 隔离 CWD、优先运行安装版，并在仓库 `sdd/VERSION` 不一致时向 stderr 输出一行升级提示；`sdd doctor` 同时报告实际运行版本与来源。0.14.4 新增测试 AC 装饰器：`from sdd.testing import ac`，`check` / `trace` 通过 AST 识别 `@ac("AC-...")` 并要求每个 AC 至少一条标记测试，旧注释/docstring 字面量保留为 legacy warning。0.14.3 补齐嵌入校验：`sdd init` 新增 `pre-push`，三条 hook 写 `.sdd/runtime/hooks.log` 拦截记录，`sdd doctor` 增加 `pre-push` 与日志提示，CI 增加并行 bandit security job。0.14.2 新增多仓 M-01：`repos.yaml` schema、`sdd repos check` 六条规则、跨仓 `Change-Set` trailer、`sdd init --multi-repo` 模板与 `sdd doctor` 多仓 warning。0.14.1 让 `sdd report` 生成四段式证据正文：命令只取自 `verification-evidence.jsonl`，缺 Spec、缺测试或缺证据时显式写“信息不足/未验证”，并保留 T-02 的 Spec 文件、Spec Item 和 AC 验证清单。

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
| [docs/MULTI-REPO.md](docs/MULTI-REPO.md) | 多仓 `repos.yaml` schema、M-01 六条规则与 Change-Set |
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
| `workflow.json` / `state.json` / `events.jsonl` | 固定的工作流、当前状态、审批与哈希链 | 只能由 CLI 写 |

详细检查在 `sdd/reports/<Spec ID>/gateN-report.md`。不要手改 `state.json`、`events.jsonl`、`gates.md`、`workflow.json` 或 `verification-evidence.jsonl`。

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

OpenSpec、Spec Kitty、Trellis 更偏“把 SDD 做成顺手的 Agent 工作流”；sdd-kit 额外把公司 L2 的 Gate、证据链和 CI 硬校验放进仓库。它们可以叠用，不是替代关系；选型对照见 [LANDSCAPE.md](LANDSCAPE.md)。

## 开发

只使用 Python 标准库；MCP 依赖隔离在 `sdd/mcp/requirements.txt`。

```powershell
$env:PYTHONIOENCODING='utf-8'
chcp 65001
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

## 许可证

本项目采用 [Apache License 2.0](LICENSE)。允许商用、修改和分发；分发时需保留版权与许可声明，在修改过的文件中标注修改，并保留随附的 `NOTICE`（如有）。

Copyright 2026 RyanBrainNew

---
<div align="center">

**SDD Kit 0.15.12** · 把 SDD 装进仓库

</div>
