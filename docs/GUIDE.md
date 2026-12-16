# SDD Kit 完整指南

> 本文是 SDD Kit 的完整指南，覆盖接入、架构、命令、MCP 与问答。
> 项目首页见 [README](../README.md)，架构取舍见 [ARCHITECTURE.md](../ARCHITECTURE.md)。
> 文中文件路径默认相对仓库根目录。当前版本 0.15.12。

---

把公司 SDD-L2 要求做成**仓库自带的默认开发路径**：

- 平台团队维护一份 `sdd/` 核心，仓库接入一次，之后开发者 `git clone` 即用；
- 任何能读仓库文件、能执行 shell 的 Agent 都能接入，不绑定 Kiro、Cursor 或某个 IDE；
- 开发者只说一次工作项，Agent 按 `next.action` 自动调研、写工件、推进阶段；
- 正常流程只有两个人类检查点：**Spec 确认**和 **交付确认**；PR 审核合并仍走仓库原有流程；
- 可选命名工作流预设：`l2-standard`、`l2-hotfix`、`l2-strict`、`l2-refactor`，Spec 创建时固定版本；
- MCP 是可选适配器；没有 MCP，`AGENTS.md + CLI + Git Hook + CI` 也能跑完整流程。

当前版本：`0.15.12`。官方 P0–P5 / G0–G5 映射见
[标准符合性基线](STANDARD-CONFORMANCE.md)。

---

## 1. 三条硬约束

这套东西不是为了“再做一个 AIDLC”，而是用最低摩擦满足三个约束：

| 约束 | 做法 |
|---|---|
| **所有 Agent/IDE 都能接入** | 规则和状态都在仓库里，统一走 `python -m sdd`，不依赖 IDE 插件 |
| **开发者零初始化** | 平台团队一次性 `sdd init`；开发者只 clone，不注册 workflow、不装个人插件 |
| **流程必须能被强制** | Git Hook + CI 校验，不靠 Agent 自觉；人保留 `approve` / `merge` 两个开关 |

对应到公司 SDD 要求，真正要保证的只有五件事：

1. 需求可追溯到工作项和 Spec；
2. 每条 AC 可测试、有执行路径；
3. Spec → Design → Tasks → 实现 → 验证不能跳步；
4. Gate 报告、测试证据、commit trailer、PR 正文都在 Git 里；
5. 人只在需求确认和最终合并两个高价值节点介入。

工具只负责让这五件事自动执行，不把流程复制到每个人的个人配置里。

---

## 2. 先回答几个关键问题

### 2.1 “仓库自带”是怎么个自带法？谁来让它自带？

**平台团队**维护一个 `sdd-kit` 源仓库（就是本目录），业务仓库不直接改核心。

接入时由平台团队执行一次：

```powershell
python -m sdd init --target "D:\repos\order-api"
```

安装 console script 后，也可以在业务仓库直接执行 `sdd init`。`--project`、`--test-command`、`--ci` 都是可选项；未传 `--test-command` 时，`sdd init` 会通过 explorer 的库调用探测测试命令，探测到就写入 `sdd/config.json`，探测不到才 warning。探测覆盖任意深度的 `package.json`（如 `app/`、`web/`、`frontend/`），跳过 `node_modules`、`dist`、`build`、`.venv` 等 exclude 目录；每个 `package.json` 的脚本按 test → typecheck → lint → build 的优先级选验证命令。`sdd init` 会做这些事：

测试命令探测发生在两个时点：`sdd init` 未传 `--test-command` 时探测一次；`sdd verify` 发现 `config.test_commands` 为空时，会用同一个 explorer 库函数再探测一次。`verify` 命中后把命令写回 `sdd/config.json` 并继续验证；两次都探测不到时，`verify` 非零退出，列出 `test_globs` 扫描范围和 `sdd init --test-command "<cmd>"` 示例。手动覆盖随时可用 `sdd init --test-command "..."`，或直接编辑 `sdd/config.json` 的 `test_commands`；G5 仍要求非空命令，不会因为探测失败而放宽。

1. 新仓库复制 `sdd/` 核心；已接入仓库默认只补齐缺失文件；
2. 保留业务仓库已有的 `sdd/config.json` 项目配置；
3. 把 SDD 托管块合并进 `AGENTS.md`，**不覆盖**原有规则；
4. 写入 `sdd/manifest.json`（核心文件哈希）；
5. 更新 `.gitignore`，忽略 `.sdd/runtime/` 和 Spec ID 分配锁；
6. 安装 `.githooks/`（`pre-commit`、`commit-msg`、`pre-push`）和 CI 模板；
7. 自动运行 `verify-core` / `verify-agent`，失败时非零退出。

重复执行 `sdd init` 是幂等的。`--force` 只刷新核心，保留 `docs/specs/`、
`sdd/context/`、`sdd/config.json` 以及已有 hooks/CI。旧入口
`python bootstrap.py --target <repo>` 仍然可用，但会打印弃用提示。

之后开发者只需要：

```powershell
git clone <repo>
cd <repo>
python -m sdd resume --json
```

不需要初始化，不需要注册 workflow，不需要安装任何个人工具。
仓库根目录的 `AGENTS.md` 会包含一段 `SDD:MANAGED` 托管块，标题是
“SDD Agent 执行协议”；Agent 读到它后会先执行 `python -m sdd resume --json`，
再按返回的 `next.action` 自动推进，不需要人告诉它当前阶段。

### 2.1.1 升级已接入的项目

旧版初始化的仓库不再需要手删 `sdd/` 重装。先看计划，再执行升级：

```powershell
sdd upgrade --dry-run --json
sdd upgrade
```

升级只接受低于当前 CLI 的仓库版本：同版本直接提示已是最新并退出 0，仓库版本更高会拒绝。
成功升级会覆盖 `sdd/` 核心与 `.githooks/`（含 `pre-push`），保留 `docs/specs/`、
`sdd/reports/`、`.sdd/runtime/` 和 `sdd/context/`；`sdd/config.json` 只补缺失字段，
`project`、`test_commands` 等用户值不变；AGENTS 托管块移到首行，已检测目录或宿主环境
命中的 agent 入口会刷新，用户改过的入口托管块保持原样。

升级会覆盖 hooks 和核心文件，执行前先提交或 stash 当前业务改动。回滚建议：
`git restore sdd .githooks AGENTS.md .gitignore docs/prd-index.md`；若已提交，revert
升级提交后运行 `sdd manifest --write`，再跑 `verify-core`、`verify-agent` 和
`check --all --stage ci --check-git`。推广步骤见 [ADOPTION.md](../ADOPTION.md)。

业务仓库的 `sdd/config.json`、`sdd/context/`、`docs/specs/` 归业务团队维护；`sdd/` 其余核心归平台团队维护。

### 2.2 “通用 CLI”是什么？

就是仓库根目录下的：

```powershell
python -m sdd <command>
```

它是一个**只依赖 Python 标准库**的仓库内 CLI，入口是 `sdd/cli.py`，底层状态机是 `sdd/scripts/sdd.py`。它不调用大模型，不绑定 IDE，只做：

- 会话和 Spec 绑定；
- 状态推进与工件校验；
- 自动执行 `submit` / `submit-task`；
- 返回 `next.action` 和人类检查点。

任何 Agent 只要能执行 shell，就能用它；不能执行 shell 的 Agent，至少能读 `AGENTS.md` 和 `sdd/agent-contract.md`，再通过 MCP 或人工执行同样的命令。

### 2.3 MCP 里包含什么？没有 MCP 流程能跑吗？

**能跑。** 没有 MCP 时，完整路径是：

```text
AGENTS.md
  -> python -m sdd resume / start-work
  -> Agent 调研并写工件
  -> python -m sdd submit / submit-task
  -> 人 approve --human
  -> Agent 继续
  -> python -m sdd report
  -> 人 merge --human
  -> CI: verify-core / verify-agent / check
```

MCP 只是把同一套 CLI 能力包装成结构化工具，方便 Agent 调用：

| MCP 工具 | 作用 |
|---|---|
| `sdd_health` / `sdd_list_projects` | 查看 server 和项目 |
| `sdd_session` | 恢复当前会话绑定的需求 |
| `sdd_start_work` | 提交一个工作项，自动建/恢复 Spec |
| `sdd_submit_artifact` | 提交阶段产物，校验后自动推进 |
| `sdd_submit_task` | 自动 start + complete 一个实现任务 |
| `sdd_status` / `sdd_next` / `sdd_check` | 读取状态、下一步、校验结果 |
| `sdd_list_specs` | 列出所有 Spec |
| `sdd_board` | 看所有 Spec 的 Task 状态、进度和下一步（文本/JSON 看板） |
| `sdd_inbox` | 只读列出等待人工处理的事项，不执行任何动作 |
| `sdd_events` | 读取某个 Spec 的 append-only 审计事件流 |
| `sdd_reserve_spec_id` / `sdd_create_spec` | 并行开发时分配 Spec ID、创建 Spec |
| `sdd_verify` / `sdd_report` / `sdd_pr` | 验证、生成 PR 正文、记录 PR |
| `sdd_block` | 记录阻塞 |
| `sdd_read_artifact` / `sdd_context` | 读取工件、服务卡、契约、ADR |

**故意不提供** `approve`、`merge`、`unblock`、`rewind`、`waive`。这些永远由人执行。

初期建议只用 CLI；等需要统一版本、统一上下文、统一审计入口时，再部署一个共享 MCP server。

### 2.4 已有 `AGENTS.md` 怎么办？以哪个为准？

**不要覆盖。** 只维护一个托管块：

```text
<!-- SDD:MANAGED:START -->
... SDD 入口、自动循环、人类检查点 ...
<!-- SDD:MANAGED:END -->
```

`python -m sdd sync-agent` 只替换这两个标记之间的内容，标记外的项目规则原样保留。

优先级如下：

| 内容 | 以谁为准 |
|---|---|
| 技术栈、目录、构建、测试、代码风格 | 仓库现有 `AGENTS.md` 其他章节 |
| SDD 入口、阶段推进、提交方式、人工检查点 | SDD 托管块 + `sdd/agent-contract.md` |
| 项目配置（spec_root、test_commands 等） | `sdd/config.json` |
| 底层状态机、Gate、校验规则 | `sdd/scripts/sdd.py` |
| 当前需求的范围、AC、设计 | `docs/specs/<Spec ID>/` |

两句话总结：

- **项目事实**听现有 `AGENTS.md`；
- **SDD 流程**听托管块和 `sdd/agent-contract.md`。

如果现有 `AGENTS.md` 里已经有“测试命令”“构建命令”，保留它，不要搬进 `sdd/config.json` 重复维护；`sdd/config.json` 只放 SDD 自己需要的配置。

### 2.5 MCP server 端和 local 端有什么不一样？

| 维度 | 本地 MCP（stdio） | 共享 MCP（HTTP + registry） |
|---|---|---|
| 运行位置 | 开发者电脑 | 公司服务器 |
| 能访问的代码 | 当前 clone | server 能访问的工作区 |
| 能写 `state.json` | 能，写当前分支 | 只能写 server 工作区，不能写同事本地 clone |
| 典型用途 | 本地开发、Agent 自动循环 | 项目目录、上下文、只读查询、Spec ID 预留 |
| 配置 | `--root . --transport stdio` | `--registry sdd-mcp.json --transport streamable-http` |

关键事实：**MCP server 只能操作它所在进程能访问到的文件系统。**

所以共享 MCP 不能“远程修改每个同事电脑上的 clone”。两种现实模式见第 8 节。

### 2.6 产物跟代码走，AI 误改了怎么办？用 submodule 吗？

默认**不用 submodule**，用“vendored core + manifest + CODEOWNERS + 同步 bot”：

| 机制 | 作用 |
|---|---|
| `sdd/manifest.json` | 记录受保护文件的 SHA-256 |
| `python -m sdd verify-core` | CI 检查核心是否被修改 |
| `sdd/VERSION` | 版本号，升级时一起变 |
| `CODEOWNERS` | `sdd/` 必须平台团队 review |
| 同步 bot | 平台发版后自动向业务仓库开升级 PR |
| `.gitignore` | 忽略 `.sdd/runtime/`、分配锁等本地产物 |

为什么不用 submodule 作为默认：

- 每个仓库都要多一步 `submodule update`，开发者体验差；
- Agent 容易把 submodule 当成普通目录改；
- Windows、CI、离线环境的 submodule 认证容易出问题；
- 版本 pin 分散在几十个仓库，反而更难统一升级。

如果公司强制要求 submodule，也可以：把 `sdd-core/` 作为 submodule，业务仓库只保留 `sdd/config.json`、`sdd/context/`、`sdd/manifest.json` 和适配入口。但这是备选，不是推荐默认。

---

## 3. 完整链路架构图

### 3.1 组件与职责

```mermaid
flowchart TB
  subgraph Platform["平台团队（一次维护）"]
    KIT["sdd-kit 源仓库<br/>核心 / 模板 / prompts / MCP"]
    BOT["发布与同步 bot"]
    SHARED["共享 MCP（可选）<br/>registry / context / Spec ID / 只读查询"]
  end

  subgraph Repo["业务仓库（仓库自带）"]
    AG["AGENTS.md<br/>托管块 + 项目原有规则"]
    CORE["sdd/ 核心<br/>VERSION + manifest"]
    SPEC["docs/specs/&lt;Spec ID&gt;/<br/>spec/design/tasks/verification"]
    CTX["sdd/context/<br/>服务卡 / 契约 / ADR / 术语"]
    HOOK[".githooks<br/>pre-commit / commit-msg"]
    CI["CI job<br/>verify-core / verify-agent / check"]
  end

  subgraph Local["开发者本地 / 任意 Agent"]
    AGENT["Codex / Claude / Cursor / dsh / 内部 Agent"]
    CLI["python -m sdd<br/>CLI-first 入口"]
    LMCP["本地 stdio MCP（可选）"]
  end

  KIT --> BOT
  BOT -->|"升级 PR：只更新 sdd/ 核心"| CORE
  AGENT --> AG
  AGENT -->|"shell"| CLI
  AGENT -.->|"MCP tools"| LMCP
  CLI --> CORE
  LMCP --> CORE
  CORE --> SPEC
  CORE --> CTX
  CLI --> SPEC
  HOOK --> CI
  CI --> CORE
  SHARED -.->|"上下文 / 目录 / Spec ID"| AGENT
```

### 3.2 一次需求的完整时序

```mermaid
sequenceDiagram
  autonumber
  participant Dev as 人（开发者/组长）
  participant Agent as 编码 Agent
  participant CLI as python -m sdd
  participant Repo as sdd/ + docs/specs
  participant CI as Git Hook / CI

  Dev->>Agent: 一个工作项（issue / 需求编号）
  Agent->>CLI: start-work --work-item ...
  CLI->>Repo: 建/恢复 Spec，绑定当前会话
  CLI-->>Agent: next.action = write_spec

  Agent->>Repo: 调研代码/契约/ADR，写 context.md、unknowns.md
  Agent->>CLI: submit --artifact spec.md
  CLI->>Repo: check --stage spec
  CLI-->>Agent: awaiting_human_approval = true

  Note over Dev,CLI: 人类检查点 1：审 spec.md，执行 approve --human
  Dev->>CLI: approve --spec ... --human

  Agent->>CLI: submit --artifact design.md
  CLI->>Repo: 校验并推进 DESIGN_READY
  Agent->>CLI: submit --artifact tasks.md
  CLI->>Repo: 校验并自动进入 IMPLEMENTING

  loop 每个 Task
    Agent->>CLI: submit-task --task T-xxx --evidence ...
    CLI->>Repo: 自动 start + complete，写测试证据
  end

  Agent->>CLI: submit --artifact verification.md
  CLI->>Repo: 执行 test_commands，校验 AC，进入 PR_READY
  Agent->>CLI: report
  CLI->>Repo: 生成 PR_BODY.md

  Note over Dev,CI: 人类检查点 2：确认交付，执行 merge --human；之后 Agent 创建 PR
  Dev->>CLI: merge --spec ... --human
  CI->>Repo: verify-core / verify-agent / check --all --stage ci --check-git
```

### 3.3 状态机

```text
DRAFT
  -> SPEC_READY            （人 approve --human）
  -> DESIGN_READY          （submit design.md）
  -> TASKS_READY           （submit tasks.md）
  -> IMPLEMENTING          （自动开始实现）
  -> VERIFYING             （所有 Task 完成）
  -> PR_READY              （submit verification.md）
  -> MERGED                （人 merge --human）

任意阶段 -> BLOCKED -> 原状态（人 unblock --human）
```

---

## 4. 人到底要做哪几步？

下面把“人”的动作单独列出来。除了这些，其他阶段由 Agent 和 CLI 自动推进。

### 4.1 平台团队：每个仓库一次

| 步骤 | 人做什么 | 命令/产物 |
|---|---|---|
| 1 | 选一个试点仓库 | 建议先选一个小型微服务或前端项目 |
| 2 | 执行初始化 | `sdd init`（默认探测测试命令；需要时再加 `--project` / `--test-command` / `--ci`） |
| 3 | 补项目事实 | 在 `AGENTS.md` 写技术栈、目录、代码风格；`sdd/config.json` 的 `test_commands` 已由 init 探测或手动覆盖 |
| 4 | 配 CODEOWNERS | `sdd/` 归平台团队 review |
| 5 | 开接入 PR | CI 通过后合并 |

### 4.2 开发者：每个需求一次

| 步骤 | 人做什么 | 说明 |
|---|---|---|
| 1 | 给一个工作项 | 例如“按 srdcloud-553377 做这次需求”，不需要说当前阶段 |
| 2 | 审 Spec | 看 `docs/specs/<Spec ID>/spec.md` 的范围、AC、未决问题 |
| 3 | 在对话内确认 Spec | Agent 展示范围摘要并运行 `approve --request`；你回复“确认 <口令>”，Agent 再执行 `approve --confirm <code>` |
| 3a | 审批后范围变化 | Agent 先 `python -m sdd change --spec <Spec ID> --reason "..."`；人审 change-set 后执行 `reapprove --human` |
| 4 | 在对话内确认交付 | 看 `PR_BODY.md`、AC 证据、diff、CI；Agent 运行 `merge --request`，你回复口令，Agent 再执行 `merge --confirm <code>` |
| 5 | 审 PR 并合并 | Agent 用 `PR_BODY.md` 创建 PR；管理员按仓库规则审核合并 |

**这就是正常流程的全部人工步骤。** 口令默认 30 分钟、单次有效，并绑定当前
`spec.md` / `PR_BODY.md` 摘要；重复、过期、Spec/Gate 不符或摘要变化都会被拒绝。
不要让用户切到终端；旧 `--human` 只是兼容路径。

### 4.3 例外：什么时候人会额外被打断？

| 场景 | 人做什么 |
|---|---|
| Spec 有 `[NEEDS CLARIFICATION]` | 回答一个具体业务问题，Agent 清除标记后继续 |
| 高风险变更命中 `security` / `data_migration` / `destructive_change` / `public_api_break` | 在对应 Gate 加 `--human` 确认 |
| Agent 连续失败 3 次 | 人介入排查；Agent 先 `sdd block` 记录原因 |
| 需要生产数据、密钥、外部系统权限 | 人提供或拒绝，Agent 不得绕过 |

### 4.4 Agent 不需要人做的事

- 不需要人告诉它“现在是什么阶段”；
- 不需要人手工调用 `next`；
- 不需要人逐步签字 Design、Tasks、每个 Task；
- 不需要人手工生成 Gate 报告；
- 不需要人手工拼 PR 正文。

Agent 只消费 `next.action`，产出后用 `next.submit_with` 提交；CLI 重新校验并返回下一步。

---

## 5. 快速接入（平台团队）

### 5.1 一条命令

Windows 上其他人可以先用 `irm` 安装 `sdd` 命令（需要 Python 3.11+，不需要 pip 或 Node）：

```powershell
irm https://raw.githubusercontent.com/RyanBrainNew/sdd-kit/main/install.ps1 | iex

cd D:\repos\order-api
sdd init
```

主路径只有 `sdd init`。它未传 `--test-command` 时会通过 explorer 的库调用探测测试命令：探测到就写入 `sdd/config.json`，并提示可用 `--test-command` 覆盖；探测不到才 warning。

安装脚本按以下顺序取源码：最新 GitHub Release 的 `sdd-kit.zip` →
`archive/refs/tags/v<VERSION>.zip`（`<VERSION>` 来自脚本内嵌版本或本地
`sdd/VERSION`）→ `archive/refs/heads/main.zip`。没有 Release 和对应 tag 时会
明确提示 `installing from main (unreleased)`；显式 `-Ref <tag|branch>` 时只下载
指定引用。默认安装到 `%LOCALAPPDATA%\sdd-kit`，并把 `bin\` 加入用户 `PATH`。
离线环境用 `-SourcePath` 指向 release 的 `sdd-kit.zip`：脚本会按 `.zip` 扩展名
或 ZIP 文件头识别，自动解压到临时目录、校验 `sdd/scripts/sdd.py` 后安装；也接受
已解压的目录。解压在 Windows PowerShell 5.1 和 pwsh 下都使用两参
`[IO.Compression.ZipFile]::ExtractToDirectory`，不依赖 `Expand-Archive -Force`：

```powershell
gh release download --repo RyanBrainNew/sdd-kit --pattern sdd-kit.zip
.\install.ps1 -SourcePath .\sdd-kit.zip -Force
# 或：.\install.ps1 -SourcePath .\sdd-kit -Force
```

所有 HTTP 下载都通过 `curl` / `curl.exe` 的 `--max-time` 做硬截止，覆盖响应头
和响应体；默认总预算 300 秒、单次尝试 60 秒。每次尝试都带 `--continue-at -`，
目标 zip 已存在时从已有长度发送 Range，请求失败不会删除部分文件；脚本重跑也会从
`%TEMP%\sdd-kit-download-cache` 中按 URL 哈希命名的缓存继续。只有 HTTP 404 或下载
完成后的 zip 校验失败会删除缓存。总预算可用 `-TimeoutSec <秒>` 或
`SDD_DOWNLOAD_TIMEOUT` 覆盖；单次尝试可用 `-AttemptTimeoutSec <秒>` 或
`SDD_DOWNLOAD_ATTEMPT_TIMEOUT` 覆盖。每个 URL 最多尝试 3 次，可用
`-MaxAttempts <1-5>` 或 `SDD_DOWNLOAD_ATTEMPTS` 覆盖。下载期间每 10 秒输出已下载
字节数；能解析到总大小时同时输出百分比。下载完成后用 `[IO.Compression.ZipFile]::OpenRead`
只读打开校验，坏包删除并非零退出。超时和连接重置会在预算内短退避重试，不会回退到
`main`。系统没有 curl 时请用 `-SourcePath` 离线安装。需要代理时用 `-Proxy <url>` 或设置 `SDD_PROXY`（优先于 `HTTPS_PROXY`），地址原样传给 curl `--proxy`。失败信息包含 URL、耗时、错误
类型、总预算和保留的部分文件路径，并提示检查代理/网络或下载 zip 后直接用
`-SourcePath .\sdd-kit.zip` 安装。

macOS / Linux 或不想安装 console script 时，在 sdd-kit 源码目录内执行：

```bash
git clone https://github.com/RyanBrainNew/sdd-kit
cd sdd-kit
python -m sdd init --target /path/to/repo
```

可选参数只在需要时加：

| 参数 | 什么时候需要 |
|---|---|
| `--project` | 目录名不是想要的项目 ID |
| `--test-command` | 探测不到，或要覆盖探测结果；可重复 |
| `--ci` | 需要生成 `none` / `github` / `gitlab` / `both` 模板 |
| `--commit-msg-mode` | 既有仓库沿用 conventional commits 时设为 `loose`；默认 `strict` |
| `--agents` | 仓库没有 agent 目录，或要显式指定入口；逗号分隔 `claude,agents,codex,cursor` |
| `--target` | 从 sdd-kit 源码目录初始化另一个仓库 |
| `--force` | 刷新核心，保留 `config.json`、`context/`、`docs/specs/` 和已有 hooks |
| `--dry-run` | 只输出计划动作，不写文件 |
| `--json` | 输出稳定 JSON，包含 mode/actions/notices/warnings/checks |
| `--no-hooks` / `--no-agent` | 不安装 `.githooks` / 不合并 `AGENTS.md` 托管块 |
| `--source` | 离线或指定核心来源 |

平台团队批量接入、试点选择与回滚见 [ADOPTION.md](../ADOPTION.md)。兼容入口 `python bootstrap.py --target <repo>` 调用同一实现并打印弃用提示。

### 5.2 提交信息模式

`sdd init` 会把 `commit_msg_mode` 写进 `sdd/config.json`，可选值：

- `strict`（默认）：首行必须是 `%<工作项ID> <type>(<scope>): <描述>`；必须且只能有一个 `Spec-Id` trailer。是否属于代码提交按**实际改动文件**判断：`git diff-tree` 命中代码文件（含 `tests/` 下的测试代码）时，必须且只能带一个 `Task-Id`；`refactor` / `test` / `build` / `ci` 改到代码文件同样适用，纯文档改动不要求。`docs` 类型仍禁止 `Task-Id`。
- `loose`：首行允许 `feat(nav): 修复导航` 这类 conventional commits，`%<工作项ID>` 前缀和 scope 都可省略；`Spec-Id`、`Task-Id` 可省略，但一旦出现仍会校验格式、Spec 目录、工作项一致性和 `tasks.md` 中的 Task。

切换模式用幂等的 `sdd init --commit-msg-mode loose`；不传时已有仓库保留原值，缺失视为 `strict`，不会擅自改变行为。`loose` 只放宽本地 `commit-msg` 钩子；CI 的 `--check-git` 仍要求未合并 Spec 的提交带 `Spec-Id`。

不要用 `git commit --no-verify` 绕过被拒绝的提交。它会同时跳过 SDD 的 pre-commit 和 commit-msg 检查，把格式错误、跨范围改动和缺失 trailer 留到 CI 或合并后才发现，审计链和需求溯源也会断。

### 5.2.1 Git hooks 与拦截记录

`sdd init` 在 `.githooks/` 安装三条 hook：

- `pre-commit`：检查暂存区里的 Spec 基础文件、重复版本文件、澄清标记、审批摘要和 change-set；
- `commit-msg`：检查首行格式、`Spec-Id` / `Task-Id` trailer、Spec 目录与工作项一致性；`strict` 模式下用 `git diff --cached --name-only` 判断暂存区是否含代码文件，有代码就要求一个 `Task-Id`；
- `pre-push`：推送前执行 `python -m sdd check --all --stage ci --check-git`，失败即阻断推送。它复用 CI 的工件/Gate 硬校验，不重复跑单测；单测仍由 `test_commands` 和 CI `test` job 负责，这样 pre-push 保持快速且与 CI 口径一致。

三条 hook 每次放行或拦截都会向 `.sdd/runtime/hooks.log` 追加一行 TSV：
时间、hook 名、`pass` / `block`、原因摘要。`.sdd/runtime/` 已在 `.gitignore` 内，
不上传版本库；这条本地日志就是 E-01 要求的“拦截记录”。`sdd doctor` 在 hooks 已安装
但日志不存在或为空时给 warning，提示可能从未触发或 hooks 实际未执行。

### 5.3 发版流程

`install.ps1` 的版本回退依赖已发布的 tag 和资产，发版按以下步骤：

1. 同步版本号：`sdd/VERSION`、`sdd/scripts/sdd.py` 的 `VERSION`、
   `pyproject.toml` 和 `install.ps1` 的 `$script:EmbeddedVersion` 必须一致。
2. 提交后打 tag 并推送：`git tag v0.15.12`、`git push origin v0.15.12`。
3. `v*` tag 触发 `.github/workflows/release.yml`；工作流用 `git archive` 打包
   `dist/sdd-kit.zip`，复制 `dist/install.ps1`，再 `gh release create` 发布。
4. 校验：`gh release view v0.15.12 --json assets` 应看到 `sdd-kit.zip` 和
   `install.ps1`；安装脚本会优先使用该 release 资产。

### 5.4 接入后检查

```powershell
python -m sdd doctor
python -m sdd --version
python -m sdd verify-core
python -m sdd verify-agent
python -m sdd check --all --stage ci --check-git
```

`sdd doctor` 是只读接入体检：用 `git ls-files` 确认 `sdd/` 真的入版本，用
`git show HEAD:AGENTS.md` 确认托管块已提交，再检查 `core.hooksPath` 下的
`pre-commit` / `commit-msg` / `pre-push`、hook 日志是否存在、
`config.test_commands`、`project` 是否为目录名兜底、
`sdd/VERSION` 与 manifest 版本是否一致、`PR_READY` Spec 的 PR 是否已经合并但未回写，
以及当前仓库应使用 `python -m sdd` 还是全局 `sdd`。`stale-specs` 会调用
`gh pr view <url> --json state,mergedAt`；`gh` 未安装、未登录或网络失败时只输出
warning，不会把离线环境误判为 error。每个失败项都附修复建议；error 非零退出，
warning 不影响退出码。加 `--json` 可获得稳定的
`checks[].id|status|message|fix` 字段。

如果当前仓库还没有 Spec，`check --all` 会跳过，不会一接入就红。

### 5.5 项目事实写在哪里

| 内容 | 位置 |
|---|---|
| 技术栈、目录、构建、测试、代码风格 | 现有 `AGENTS.md` 其他章节 |
| `test_commands`、`spec_root`、默认工作流、Gate 覆盖 | `sdd/config.json` |
| 服务卡、契约、ADR、术语 | `sdd/context/` |
| 当前需求范围、AC、设计 | `docs/specs/<Spec ID>/` |

0.7.0 新增两个默认关闭、`sdd init` 对新仓库默认开启的配置：

| 配置 | 作用 |
|---|---|
| `require_approver` | CI 要求 `state.json` 中至少有一条带有效审批人的记录；人工命令可加 `--approver` |
| `require_artifact_hash` | Gate 报告必须包含产物哈希；旧报告在升级期只告警 |

0.8.0 起支持 `workflow` 配置和命名预设；0.9.0 增加 Profile v2 与
`l2-refactor`。`sdd init` 对新仓库写入
`l2-standard`。需要项目级覆盖单个 Gate 时使用 `gate_overrides`，不要改预设文件。

不要编造项目事实。Agent 无法从仓库确认时，应先检查代码和配置；仍无法确认，再问一个具体问题。

### 5.6 工作流预设

工作流预设仍是仓库内的声明式 JSON，不允许任意 DAG、条件脚本或运行时插件。
每个 Spec 在创建时把预设快照写入 `docs/specs/<Spec>/workflow.json`，之后修改
`sdd/workflows/` 不会改变旧 Spec。

| 预设 | 适用场景 | 关键差异 |
|---|---|---|
| `l2-standard` | 默认 L2 需求 | G0 人工；G2 高风险时人工；其余自动 |
| `l2-hotfix` | 紧急修复，低/中风险 | 仍写 `design.md`，但使用轻量设计模板；G2 自动；高风险和 `risk_stop` 标签直接拒绝 |
| `l2-strict` | 安全、数据迁移、破坏性变更 | G0–G5 全部人工；`verification.md` 必须有独立审查，且 reviewer session 不能等于实现 session |
| `l2-refactor` | 行为保持型存量改造 | schema 2；保留全部阶段和人工检查点；强调改动边界、回归证据和可回滚；上下文纳入 `docs/knowledge/**` |

schema 2 profile 可以声明 `stages`、`artifacts`、`gates`、`required_gates`、
`gate_checks`、`human_checkpoints`、`risk_stop` 和 `context_rules`。校验规则：

- `stages` 必须是规范阶段的严格递增子序列，首 `DRAFT`、尾 `MERGED`；
  `IMPLEMENTING`、`VERIFYING` 不可省略，`approve_spec` / `confirm_delivery`
  仍分别绑定 `SPEC_READY` / `PR_READY`。
- 省略 `DESIGN_READY` 或 `TASKS_READY` 时，对应强制 Gate 必须保留在后续阶段的
  `required_gates` 中，引擎会在进入下一个已声明阶段时补齐。
- `gate_checks` 只能裁剪 advisory 检查，required 检查必须全部保留。
- `context_rules` 只接受仓库内相对 glob，拒绝绝对路径、`..`、`docs/specs/`
  和 `.sdd/`。

提交 profile 前先运行：

```powershell
python -m sdd workflow validate --file sdd/workflows/l2-refactor.json
```

```powershell
# 默认使用 config.json 的 workflow，当前是 l2-standard
python -m sdd start-work --work-item srdcloud-553377 --title "订单取消"

# 紧急修复
python -m sdd start-work --work-item srdcloud-553377 --title "订单取消" `
  --workflow l2-hotfix --risk medium

# 严格变更
python -m sdd new SPEC-PAY-002 --title "支付数据迁移" `
  --work-item srdcloud-600001 --workflow l2-strict --risk high `
  --risk-label data_migration

# 存量重构
python -m sdd start-work --work-item srdcloud-553377 --title "订单模块重构" `
  --workflow l2-refactor --risk medium

# 校验声明式 Profile
python -m sdd workflow validate --file sdd/workflows/l2-refactor.json --json
```

优先级是：`sdd/config.json.gate_overrides` > 旧版 `config.json.gates`（仅当整份
`gates` 已偏离标准默认）> 预设 `gates` > 代码默认值。旧 Spec 没有 `workflow`
字段时按 `l2-standard@1` 处理。
当前版本仍未提供 `upgrade-workflow` 命令；需要换预设时重新建 Spec 或等后续版本。

### 5.6 三层触发与 `/sdd` 入口

`sdd init` 会检测仓库已有的 agent 目录，也会从宿主环境变量识别 codex / claude /
cursor；按对应格式生成 skill 与显式入口。仓库没有目录时用
`sdd init --agents codex`（可逗号分隔多个）强制安装：

| 检测目录 | skill | 显式入口 |
|---|---|---|
| `.claude/` | `.claude/skills/sdd/SKILL.md` | `.claude/commands/sdd.md`（`/sdd`） |
| `.agents/` | `.agents/skills/sdd/SKILL.md` | `.agents/commands/sdd.md` |
| `.codex/` | `.codex/skills/sdd/SKILL.md` | `.codex/prompts/sdd.md`（`/sdd`） |
| `.cursor/` | `.cursor/rules/sdd.mdc` | `.cursor/commands/sdd.md` |

生成内容只做一件事：让 Agent 先运行 `python -m sdd resume --json`；有进行中的
Spec 就执行 `next.action`，没有 Spec 才进入选路。`--no-skill` 跳过这些文件。
所有文件都带 `<!-- SDD:MANAGED:START -->` / `<!-- SDD:MANAGED:END -->` 托管标记：
托管块内带模板哈希，重复 `sdd init` 只替换未被用户改动的块；用户改过块内容时
整份文件保留，块外内容也始终保留。没有标记的用户文件不会被改写。

为什么我的仓库没有 /sdd？没有目录、也没有命中环境变量时，init 会提示
“未检测到 agent 目录，未安装 /sdd”；按提示运行 `sdd init --agents codex`
（或 `claude,agents,codex,cursor` 中的任意组合）即可补装。

三层触发的确定性并不相同：

| 层 | 触发方式 | 确定性 |
|---|---|---|
| 1 | 用户显式调用 `/sdd <需求描述>` | **硬保证**：只要 agent 支持该入口，调用就一定进入流程 |
| 2 | skill 自动匹配“新增功能 / 修复 bug / 重构 / 某项改动该怎么做”类请求 | 高，但依赖模型识别，**不是硬保证** |
| 3 | `AGENTS.md` 托管块 | 兜底，最弱；agent 可能忽略 |

不要把它描述成“100% 无感”。只有第一层是硬保证；第二层能减少“忘了用 SDD”的
概率，但不能承诺每次都触发；第三层只是最后提醒。三层都不复制状态机规则，最终
都回到 `sdd resume --json` → `next.action`。

没有 Spec 时按需求类型选预设：

| 需求类型 | 推荐预设 |
|---|---|
| 修 bug、紧急、小改 | `l2-hotfix` |
| 安全、数据迁移、破坏性变更、公共 API | `l2-strict` |
| 行为保持型重构、清理 | `l2-refactor` |
| 其余新需求 | `l2-standard` |

触发器会给出 2–4 个选项并默认推荐；用户已显式指定工作流时不追问，直接使用。
CLI 等价写法是
`--workflow l2-standard|l2-hotfix|l2-strict|l2-refactor`；非法名称会报错并列出
仓库内可用的预设。选择结果写入该 Spec 的 `workflow.json` 快照。

三种真实用法：

1. **显式**：`/sdd 给订单导出加筛选`。这是唯一硬保证的入口。
2. **自然语言**：“帮我修个登录超时 bug”。期望 skill 自动匹配为 `l2-hotfix`，
   但模型可能不触发；没触发时补一句 `/sdd 用 hotfix 修登录超时`。
3. **已偏离流程**：先运行 `python -m sdd doctor` 做只读接入体检；再用
   `python -m sdd status --json` 和 `python -m sdd check --all --stage ci`
   找出没有按 `next.action` 推进的 Spec，最后回到
   `python -m sdd resume --json`。

### 5.7 测试与 AC 标记（T-03）

测试用装饰器声明覆盖的验收条件，而不是在注释里写编号：

```python
from sdd.testing import ac


class OrderTest(unittest.TestCase):
    @ac("AC-001-1", "AC-001-2")
    def test_cancel_pending_order(self):
        self.assertTrue(True)

    @ac("AC-002-1")
    @ac("AC-002-2")
    def test_reject_paid_order(self):
        self.assertTrue(True)
```

`sdd.testing.ac` 是空操作装饰器：只把 `__sdd_acs__` 元数据挂在函数上，不改变
测试运行行为。它可以一次传多个 AC，也可以叠加；`from sdd.testing import ac`
随 `sdd/` 核心一起复制，不需要额外依赖。

`check` / `trace` 只做 AST 扫描，不 import、不执行测试模块：

- 识别 `@ac("AC-...")`、`@sdd_ac("AC-...")`，也识别 `@sdd.testing.ac(...)`
  这类属性调用；
- 参数可以是字符串常量、列表/元组/集合，或 `ac=` / `acs=` / `id=` / `ids=`
  关键字；
- 只统计名称以 `test` 开头且函数体有可执行语句的函数；`pass` 或只有 docstring
  的空测试不计；
- Spec 中每个 AC 至少要有一个标记测试，否则 `check` 失败并列出缺失项；装饰器
  里的 AC 必须存在于任一 `spec.md`，否则失败；一个测试标多个 AC、多个测试标
  同一 AC 都通过。

**legacy 过渡期**：函数 docstring 或 `#` 注释里的 `[AC-...]` / `AC-...` 字面量
仍然能被识别并计入覆盖，但 `check` / `trace` 会输出 `warning` 并标记为
`legacy`。过渡期不阻断；新测试应直接使用装饰器。函数体普通字符串中的 AC 编号
（测试数据、Spec 片段）不算 legacy 标记。同一测试同时有装饰器和 legacy 字面量
时以装饰器为准，legacy 仍会告警。sdd-kit 自身已完成迁移，`check` 对自身为
0 legacy。

---

## 6. 一次需求的 CLI 全链路

以下命令都在仓库根目录执行。`--json` 方便 Agent 解析；人看时可以去掉。

### 6.1 开始或恢复

新需求：

```powershell
python -m sdd start-work `
  --work-item srdcloud-553377 `
  --issue-url "https://example.invalid/item/553377" `
  --title "订单取消" `
  --domain ORDER `
  --json
```

恢复当前会话：

```powershell
python -m sdd resume --json
```

`resume` 的查找顺序：

1. `.sdd/runtime/sessions/<session-hash>.json` 中当前会话绑定的 Spec；
2. 当前 Git 分支名里的 `SPEC-XXX-NNN`；
3. 如果仓库只有一个活跃 Spec，直接用；
4. 仍有多个，才问一次要恢复哪个。

所以“一个 Spec 一个分支”是推荐做法。

### 6.2 写 Spec 并提交

Agent 调研后写 `docs/specs/<Spec ID>/spec.md`，然后：

```powershell
python -m sdd submit --spec SPEC-ORDER-001 --artifact spec.md `
  --file docs/specs/SPEC-ORDER-001/spec.md --json
```

返回：

```json
{
  "ok": true,
  "awaiting_human_approval": true,
  "human_checkpoint": {
    "required": true,
    "type": "spec_approval",
    "command": "python -m sdd approve --spec SPEC-ORDER-001 --request --json",
    "confirm_command": "python -m sdd approve --spec SPEC-ORDER-001 --confirm <code> --evidence \"<用户原话>\"",
    "message": "展示摘要和口令有效期，收到人类回复后再执行 --confirm；不要让用户切到终端。"
  }
}
```

Agent 到这里必须停。

### 6.3 在对话内确认 Spec

```powershell
python -m sdd approve --spec SPEC-ORDER-001 --request --json
```

输出 `code`、`digest`、`expires_at` 和一行可直接发给用户的提示，例如
“请在对话里回复：确认 7K2M-9QX4（30 分钟内有效）”。人类回复后执行：

```powershell
python -m sdd approve --spec SPEC-ORDER-001 --confirm 7K2M-9QX4 `
  --evidence "范围没问题，可以继续"
```

这一步同时生成 G0/G1 报告；`state.history` 记录 `actor=human`、`channel=chat`、
`approver`、`evidence`、`digest` 和 `code_fingerprint`。没有 `--human` 或有效
`--confirm` 会被拒绝。旧终端路径 `approve --human` 仍可用。

### 6.4 自动完成 Design 和 Tasks

```powershell
python -m sdd submit --spec SPEC-ORDER-001 --artifact design.md `
  --file docs/specs/SPEC-ORDER-001/design.md --json

python -m sdd submit --spec SPEC-ORDER-001 --artifact tasks.md `
  --file docs/specs/SPEC-ORDER-001/tasks.md --json
```

提交 `tasks.md` 后自动进入 `IMPLEMENTING`，不需要再手工 `complete`。

### 6.5 逐 Task 实现

每个 Task：

```powershell
python -m sdd submit-task --spec SPEC-ORDER-001 --task T-001 `
  --commit abc1234 `
  --evidence "python -m pytest tests/test_order.py -q: 3 passed" `
  --json
```

`submit-task` 自动完成 `start` + `complete`。Agent 一次只做一个 Task，先写失败测试，再写最小实现。

### 6.6 验证并进入 PR_READY

```powershell
python -m sdd submit --spec SPEC-ORDER-001 --artifact verification.md `
  --file docs/specs/SPEC-ORDER-001/verification.md --json
```

默认会执行 `sdd/config.json` 的 `test_commands` 并追加证据。如果测试必须在别的环境跑，本地跑完后用 `--no-run-commands` 提交，但证据必须真实。

### 6.7 生成 PR 正文

```powershell
python -m sdd report --spec SPEC-ORDER-001 --json
```

`report` 写 `PR_BODY.md`。此时状态仍在 `PR_READY`，Agent 停下来等人工确认交付。

正文固定为四段：`Context`、`Implementation`、`Testing`、`How to Verify`。
生成口径如下：

- `Context` 只列 `spec.md` 的 Spec ID、Issue、范围、Spec 文件、AC/FR 和 `tasks.md` 的任务；
- `Implementation` 只转录 `design.md` 与 `spec.md` 的已有章节，缺失时写“信息不足”，不补推测；
- `Testing` 只采信 `verification-evidence.jsonl` 的命令、退出码、耗时和执行目录；
  `verification.md` 的文字声明不替代执行证据；
- `How to Verify` 给出已成功执行过的命令和逐条 AC 的测试定位，缺测试或证据时写“未验证”；
- 无 Spec、无 AC、无测试或无证据时保留对应小节并显式声明缺口；不写性能、稳定性、
  覆盖率或 TDD 这类没有执行证据的定性结论。

`PR_BODY.md` 仍保留 T-02 需要的 Spec 文件列表、Spec Item 列表和 AC 验证清单。

### 6.8 在对话内确认交付，随后创建 PR

```powershell
python -m sdd merge --spec SPEC-ORDER-001 --request --json
```

Agent 展示交付摘要、口令和有效期；人类回复后执行：

```powershell
python -m sdd merge --spec SPEC-ORDER-001 --confirm 7K2M-9QX4 `
  --evidence "交付已确认"
```

没有 `--human` 或有效 `--confirm` 会被拒绝。CLI 会再跑一次 CI 级校验；通过后
状态机进入 `MERGED`。旧终端路径 `merge --human` 仍可用。
之后 Agent 用 `PR_BODY.md` 创建 PR，并登记 URL：

```powershell
python -m sdd pr --spec SPEC-ORDER-001 --url "https://example.invalid/pr/1"
```

PR 的审核与合并由管理员在 GitHub 或 GitLab 按仓库规则完成。

### 6.9 证据绑定与审计

每次记录 Gate 时，CLI 会把绑定产物的 SHA-256 写进 Gate 报告和
`state.json.artifact_hashes`。`check --stage ci` 会重新计算并比对：

- G0/G1 绑定 `spec.md`；
- G2 绑定 `design.md`；
- G3/G4 绑定 `tasks.md` 的任务计划字段（状态和 commit 变化不算篡改）；
- G5 绑定 `verification.md`。

批准后如果文件被修改，CI 会报“已被修改；请重新执行对应 Gate 或 rewind”。

人工命令支持 `--approver "张三 <zhang@example.com>"`；不传时取
`git config user.name` / `user.email`。`--human` 只表示“这是人工动作”，
不提供身份认证；真正的硬控制仍是分支保护、CODEOWNERS 和 PR review。

G0–G5 的自动检查都有稳定 ID，并分为 `required`、`advisory` 和不可降级的
`redline`。required 失败阻断；advisory 失败只产生 WARN；只有允许豁免的
非红线 required 检查才能由人记录范围化豁免：

```powershell
python -m sdd waive --spec SPEC-ORDER-001 --check G4-02 `
  --scope "仅本 Spec 的历史证据缺口" `
  --reason "补偿控制已上线" `
  --expires 2026-12-31 `
  --evidence "监控与人工复核已启用" `
  --human --approver "张三 <zhang@example.com>"
```

豁免绑定检查 ID、Gate、Spec 和 Gate 产物哈希；到期或产物变化后自动失效。
`G5-01` 等安全/证据链红线永远不可豁免。`waive` 只在 CLI 暴露，MCP 不提供。

`events.jsonl` 从 0.7.0 起写入 `schema: 2`，新增 `role`、`session`、
`session_source`、`artifacts`、`approver` 等字段，并记录 `check_failed`
事件。0.9.0 起新事件带 `prev_sha256` / `event_sha256`，Gate 结果以
`gate_result` 事件记录结构化检查、状态、产物和下一步。旧事件保持原样，
读取时标记为 legacy；手工篡改会使 `events --json` 的 `audit.valid` 变为 false，
并使 G5/CI 失败。

### 6.10 待办、回退与指标

```powershell
# 所有等人处理的事项：DRAFT、PR_READY、BLOCKED、人工 Gate、长期无事件
python -m sdd inbox --json
python -m sdd inbox --stale-days 7

# 人工回退到更早阶段；只允许人执行
python -m sdd rewind --spec SPEC-ORDER-001 --to SPEC_READY `
  --reason "验证发现设计遗漏" --human --approver "张三 <zhang@example.com>"

# 只读指标：lead time、阶段耗时、返工、人工介入、Gate 失败、AC 覆盖、
# 按检查 ID 的 pass/warn/block/waived 统计、豁免率、逃逸缺陷、重开率、
# Gate 一次通过率
python -m sdd metrics --json
python -m sdd metrics --since 2026-11-01 --json

# 审计回放：每个迁移的事件哈希、actor、前后状态、证据、产物和下一步
python -m sdd events --spec SPEC-ORDER-001 --json
```

`inbox` 会把最新 Gate 报告中的 WARN/WAIVED 行作为 `warnings[]` 附到对应
Spec，并在没有其他人工事项时生成 `review_warning` 待办。`metrics --json` 的
`specs[].checks` 与 `aggregate.checks` 按检查 ID 输出各状态次数、通过率、
告警率、阻断率和豁免率；旧五列报告仍按 PASS/BLOCK 读取。

`rewind` 的规则：

- 只回到更早阶段，不能去未来；`MERGED` 和 `BLOCKED` 不能直接回退。
- 工件先复制到 `docs/specs/<Spec>/history/<时间戳>/`，原文件保留。
- 被作废的 Gate 报告移到 `sdd/reports/<Spec>/history/<时间戳>/`。
- `gates.md` 追加 `SUPERSEDED`，`state.json.reworks` 和 `events.jsonl` 记录原因与审批人。
- `--to DESIGN_READY` 保留已批准的 `design.md`，只作废 G3–G5；要重写设计，用 `--to SPEC_READY`。

需要只读可视化时运行：

```powershell
# 跨 Spec 总览：默认终端摘要，不写文件
python -m sdd dashboard

# 给 Agent / CI 消费的稳定 JSON
python -m sdd dashboard --json
python -m sdd dashboard --since 2026-11-01 --json

# 离线 HTML 看板和每个 Spec 的详情页
python -m sdd dashboard --html
python -m sdd dashboard --html --out .sdd/runtime/share/board.html --open

# 只生成看板，不生成详情页
python -m sdd dashboard --html --no-detail

# 单 Spec 深挖
python -m sdd view --spec SPEC-ORDER-001 `
  --out .sdd/runtime/view/SPEC-ORDER-001.html
```

`sdd dashboard` 只聚合 `board` / `metrics` / `inbox` / `events` 已有结果，不重新
计算 Gate 或状态迁移；默认 HTML 位于 `.sdd/runtime/dashboard/index.html`，详情页
位于 `.sdd/runtime/view/<spec>.html`。指定 `--out` 时，详情页写到输出文件同目录的
`view/` 下。`--out` 只能落在 `.sdd/runtime/`，所有派生文件都不进入 `docs/specs`；
`--no-color` 和重定向到非 TTY 时会关闭 ANSI，`--since` 原样传给 `metrics`。

`sdd view` 生成单文件 HTML，只读展示状态、Gate、证据和下一步；它不写
`state.json`，也不替代 `board` 的文本/JSON 输出。

### 6.11 进陌生仓库：只读事实地图

第一次进入一个仓库、还没有 Spec，或者要同时看一组微服务时，先运行：

```powershell
# 当前目录；默认只做文件清单和 manifest 解析
python -m sdd explorer --json

# 指定多个仓库；--repo 可重复
python -m sdd explorer --repo ..\order-api --repo ..\order-web --json

# 显式多仓清单：id、path、role、depends_on
python -m sdd explorer --workspace ..\workspace.json --json

# 需要读取入口/契约文件时加 --deep；需要留存报告时加 --out
python -m sdd explorer --workspace ..\workspace.json --deep --out explorer.md
```

多仓清单使用 JSON，相对路径按清单文件所在目录解析：

```json
{
  "version": 1,
  "repos": [
    {"id": "order-api", "path": "../order-api", "role": "service"},
    {
      "id": "order-web",
      "path": "../order-web",
      "role": "frontend",
      "depends_on": ["order-api"]
    }
  ]
}
```

`explorer` 是只读观察，不是 SDD 阶段，也不会出现在 `next.action` 里：

- 不要求目标仓库已接入 SDD，可在 `bootstrap.py` / `sdd init` 之前运行；
- 不写 `state.json`、`events.jsonl`、`docs/specs`，默认不写任何文件；
- 唯一的写操作是显式 `--out`；扩展名 `.json` 写 JSON，其他写 Markdown；
- 只访问显式给出的目录，不访问网络、不 clone、不执行 build/test/install；
- 不读 `.env`、`*.pem`、`*.key`、`credentials*`、`secrets*` 的内容，只记录存在性；
- 默认不跟随符号链接；单文件读取受 `--max-file-bytes` 限制，文件总数受 `--max-files` 限制；
- 每条技术栈、入口、测试、契约和关系事实都带 `evidence`（仓库相对路径），多仓时前缀 `repo_id/`；
- 输出按稳定规则排序，除 `generated_at` 外同一输入可复现。

`explorer` 的结果是候选事实，不替代 `sdd context` 或 `context_bundle`。把确认过的事实
手工写进 `sdd/context/` 或当前 Spec 的 `context.md`，未决问题写进 `unknowns.md`。

### 6.12 Task Card 按技术栈注入片段

进入 `IMPLEMENTING` 后，`next.context_bundle.stack_prompts` 会复用 explorer 的单次
探测结果，按主语言权重注入命中的片段；多栈命中最多取前 2 份，顺序稳定。可用配置关闭：

```json
{
  "router": {
    "stack_prompts": false
  }
}
```

默认 `true`。探测不到栈、片段文件缺失或关闭配置时，`stack_prompts` 为空数组，
现有 Task 行为和 `prompt_file` 不变，不报错。片段位于 `sdd/prompts/stacks/`，
当前覆盖 `python`、`node`、`java`、`dotnet`、`cpp`；单份超过 2400 字符会截断，
`truncated=true`，`next.task_card` 会额外标注。完整字段见
[CONTEXT-BUNDLE.md](CONTEXT-BUNDLE.md)。

### 6.13 多仓 M-01：`repos.yaml` 与 Change-Set

多仓项目用根目录的 `repos.yaml` 登记仓清单、拓扑、治理仓、契约引用、豁免留痕和
FEAT 映射。单仓项目不创建这个文件，M-01 整条不适用。

```powershell
python -m sdd init --multi-repo      # 生成模板与 FEAT-MAP 骨架
python -m sdd repos check --json     # 六条规则 + Change-Set
python -m sdd check --all --stage ci --check-git   # CI 同时校验 repos 与 Spec
python -m sdd doctor                 # 多仓结构但缺 repos.yaml -> warning
```

六条规则是：引用已登记、治理仓干净、契约不复制（SHA-256 比对）、PRD 单源、
FEAT 映射存在、编号前缀。跨多个已登记仓的批次 commit 必须带
`Change-Set: CS-<yyyy>-<seq>`，同一批次内 CS 号必须一致。

完整 schema、每条规则的判定方式和“8.2 豁免枚举待原文确认”的缺口见
[docs/MULTI-REPO.md](MULTI-REPO.md)。M-01 不新增 SDD 阶段，也不改变 G0–G5。

---

## 7. `AGENTS.md` 托管块与冲突规则

### 7.1 托管块

`sdd init` 和 `python -m sdd sync-agent` 只维护：

```text
<!-- SDD:MANAGED:START -->
...
<!-- SDD:MANAGED:END -->
```

已有 `AGENTS.md` 时：

- 托管块放在文件最前面，块内第一条是先 `resume`、必要时 `start-work`、
  Spec 确认前不改业务代码的硬规则；
- 已有块会原地更新并移到顶部，块外原文内容整体保留在块之后；
- 重复执行不会重复追加；
- `python -m sdd verify-agent` 检查托管块是否与 `sdd/agent-block.md` 一致；
- CI 会跑 `verify-agent`，防止有人手改托管块。

### 7.2 冲突时以谁为准

| 冲突点 | 以谁为准 |
|---|---|
| 测试命令 | 现有 `AGENTS.md`；`sdd/config.json` 只放 `test_commands` 给 CLI 执行 |
| 目录结构 | 现有 `AGENTS.md` |
| 代码风格 | 现有 `AGENTS.md` 和相邻代码 |
| 当前处于哪个 SDD 阶段 | `sdd/scripts/sdd.py` 的 `state.json`，Agent 不需要知道状态名 |
| 下一步做什么 | CLI 返回的 `next.action` |
| 人类检查点 | 托管块 + `sdd/agent-contract.md` |
| Spec/Design/Tasks 内容 | `docs/specs/<Spec ID>/` |

### 7.3 为什么不用 `AGENTS.sdd.md`

旧方案在已有 `AGENTS.md` 时生成 `AGENTS.sdd.md`，会导致两个文件并存、Agent 不知道读哪个。现在统一用一个托管块：

- 只有一个入口；
- 原有规则继续生效；
- 升级只替换块内内容；
- 不会产生“以哪个为准”的歧义。

---

## 8. 两种开发模式

### 8.1 模式 B：本地 clone + 本地 CLI/MCP（现在推荐）

```text
开发者电脑
  repo clone
    ├─ AGENTS.md
    ├─ sdd/                     # 仓库自带，跟分支走
    ├─ docs/specs/<id>/         # 当前分支的 Spec 和 state.json
    └─ python -m sdd            # 本地写状态

共享 MCP（可选）
  └─ 上下文 / 项目目录 / Spec ID 预留 / 只读查询
```

工作方式：

1. 每个开发者 `git clone`；
2. 直接 `python -m sdd resume` 或 `start-work`；
3. 状态写进当前工作区；
4. 工件跟代码一起 commit、push、开 PR；
5. CI 跑 `verify-core` / `verify-agent` / `check`；
6. 合并后 Spec 和 `state.json` 一起进主干。

优点：不改代码位置、每个开发者独立工作区、接入成本最低。  
代价：共享 MCP 不能替别人写本地文件，只能做上下文和只读查询。

### 8.2 模式 A：服务端工作区 + 共享 MCP（后期）

```text
服务端
  worktrees/
    order-api/SPEC-ORDER-001/   # 一个 Spec/任务一个 worktree
    order-api/SPEC-ORDER-002/
  shared MCP
    └─ 操作这些 worktree

开发者
  └─ 远程 IDE / Web IDE / Agent
```

工作方式：

1. 仓库放在服务端或共享盘；
2. 每个需求/任务开一个 git worktree；
3. 共享 MCP 按 `project + worktree` 操作；
4. 开发者在远程 IDE 或 Web 终端工作；
5. CI 和自动化 Agent 也在服务端执行。

优点：一个 server、一个版本、一个环境，适合统一治理和 issue 自动开发。  
代价：权限隔离、资源配额、secrets、worktree 生命周期管理都更重。

**共享工作区不等于所有人编辑同一个目录。** 必须一个 Spec/任务一个 worktree，否则 `state.json`、分支和工作区会互相踩。

### 8.3 混合模式

如果既想要“一个 server 统一版本”，又想保留本地开发：

- 共享 MCP 负责：项目目录、上下文、只读查询、Spec ID 预留、审计索引；
- 本地 CLI/MCP 负责：写 `state.json`、创建 Spec、推进阶段；
- 两边通过 Git 分支同步。

这是当前最现实的过渡形态。

---

## 9. 多微服务与历史知识没沉淀，怎么办？

AI 无法自动开发，通常不是模型不会写代码，而是缺少系统事实。`sdd/context/` 用来补这一层：

```text
sdd/context/
  services.yaml              # 服务目录、负责人、依赖、测试/启动命令
  services/*.md              # 每个服务一页卡
  contracts/                 # OpenAPI、protobuf、事件 schema
  adr/                       # 仍然约束代码的 ADR
  glossary.md                # 领域术语
docs/specs/<id>/context.md   # 本需求特有背景
docs/specs/<id>/unknowns.md  # 未决问题
```

Agent 在写 Spec/Design 前先读这些内容，把调研事实写进当前 Spec 的 `context.md`。
仓库还没有维护这些内容时，先跑 `python -m sdd explorer --json` 得到带证据的
候选事实和缺口；explorer 不会自动写入 `sdd/context/`。

最小启动顺序：

1. 先补 3–5 个最常改的服务卡；
2. 再补跨服务契约；
3. 再补仍然有效的 ADR；
4. 最后补术语表。

不要一开始追求“全量知识库”。只记录仍会影响下一次改动的事实，按需增长。

### 9.1 知识沉淀：`sdd recall`

`sdd/context/` 不只是服务卡和 ADR，还承载两类会改变下一次改动的知识：

- `conventions/`：跨 Spec 的技术约定，能写成 lint/Gate 的优先写成检查；
- `pitfalls/`：踩坑记录，必须同时写清触发条件、症状和正确做法。

业务规则仍只放 `docs/specs/` 和 FR/AC；context 条目只写一句话 + 指向 spec、PR、
commit 或 `retro YYYY-MM-DD` 的 `source`，禁止复制规则正文。`index.md` 由工具生成，不能手写；技能和流程
用法留在 `skills/`，不进 context。

三个命令：

```powershell
python -m sdd recall harvest --spec SPEC-ORDER-001          # 默认只打印候选
python -m sdd recall harvest --spec SPEC-ORDER-001 --write  # 人确认后落盘，按 id 幂等
python -m sdd recall check                                  # 校验 schema/source/stale/index
python -m sdd recall list                                   # 浏览条目
```

`harvest` 默认是纯规则提取：从 Spec delta、`gates.md` 失败行、`state.json` 的返工记录、
`review-findings.json` 和 Spec 约束里抽候选，不调用 LLM。`check` 会校验 front-matter、
`source` 是否可达，以及 `source` 指向的 Spec 在 `verified_at` 之后是否改过；改过就列入
`stale` 清单并以非零退出。`merge` 前的 CI Gate 会调用同一个 `check`，不通过不能归档。

真实 convention 样例（`sdd/context/conventions/CONV-0001-example.md`）：

```markdown
---
id: CONV-0001
type: convention
scope: ["sdd/scripts/sdd.py", "tests/test_sdd.py"]
source: SPEC-DEVTOOLS-002#FR-003
verified_at: 2026-11-29
status: active
supersedes: null
---

## context_bundle 只按 scope 注入

只把匹配当前 Task 路径的条目放进 `recall`，不注入整份 `index.md`。
**证据**：`sdd/scripts/sdd.py:5395`
**失效条件**：需要跨仓语义检索时重新评估。
```

真实 pitfall 样例（`sdd/context/pitfalls/PIT-0001-example.md`）：

```markdown
---
id: PIT-0001
type: pitfall
scope: ["sdd/scripts/sdd.py", "tests/test_evolution.py"]
source: SPEC-DEVTOOLS-002#AC-003-3
verified_at: 2026-11-29
status: active
supersedes: null
---

## 空 context_bundle 字段漂移

- 触发条件：给 empty_context_bundle() 增加字段，却只改任务态分支。
- 症状：没有当前 Task 时 bundle 缺少新字段，schema 断言失败。
- 正确做法：空态、任务态和测试断言一起改。

**证据**：`sdd/scripts/sdd.py:5038`
```

---

## 10. 核心保护与版本管理

### 10.1 受保护文件

`sdd/manifest.json` 记录以下内容的哈希：

```text
sdd/VERSION
sdd/__init__.py
sdd/__main__.py
sdd/agents.py
sdd/cli.py
sdd/core.py
sdd/launcher.py
sdd/agent-block.md
sdd/agent-contract.md
sdd/templates/
sdd/prompts/
sdd/ci/
sdd/mcp/
sdd/scripts/
```

CI 执行：

```powershell
python -m sdd verify-core
```

任何受保护文件被改，CI 直接失败。业务仓库要定制，只能改：

```text
sdd/config.json
sdd/context/
docs/specs/
docs/prd-index.md
```

### 10.2 版本升级

1. 平台团队在 `sdd-kit` 改核心；
2. 更新 `sdd/VERSION`；
3. 运行 `python -m sdd manifest --write`；
4. 跑全量测试；
5. 打 tag；
6. 同步 bot 向各仓库开 PR；
7. 业务仓库 CI 通过后合并。

业务仓库不要手工改 `sdd/manifest.json`。如果出现冲突，以平台发布的新 manifest 为准。

### 10.3 CODEOWNERS 示例

```text
# .github/CODEOWNERS
/sdd/                @platform-team
/sdd/config.json     @your-team
/sdd/context/        @your-team
/docs/specs/         @your-team
```

GitLab 用 `CODEOWNERS` 或 Approval Rules 实现同样效果。

---

## 11. CI 做什么

GitHub Actions 模板：

```yaml
- name: Validate SDD artifacts
  env:
    PYTHONPATH: .
  run: |
    python -m sdd verify-core
    python -m sdd verify-agent
    python -m sdd check --all --stage ci --check-git
```

GitLab 模板在 `sdd/ci/gitlab-ci.yml`，同样三步。

`check --all --stage ci --check-git` 会检查：

- Spec 章节、FR/AC 映射、AC 可测试性；
- 是否还有 `TODO`、`{{占位符}}`、`[NEEDS CLARIFICATION]`；
- 每个 AC 是否被 Task 覆盖；
- 每个 Task 是否有测试类和测试命令；
- 测试文件是否带 AC 标记；
- `verification.md` 是否覆盖全部 AC；
- G0–G5 报告是否齐备且没有失败项；
- `PR_BODY.md` 是否包含四段结构、Spec 文件、Spec Item 和 AC 验证清单；
- 最近提交是否带 `Spec-Id` trailer。

`.github/workflows/tests.yml` 另有一个与 `test` 并行的 `security` job，对 `sdd/`
跑 bandit，只把 HIGH 级别问题作为门禁：

```yaml
- name: Static security scan (high severity)
  run: bandit -c bandit.yaml -r sdd -lll
```

`bandit.yaml` 随仓库入库；当前只对固定 subprocess 调用登记了 B404 / B603 豁免，
理由写在配置注释里。本地复现同一门禁：

```powershell
python -m pip install "bandit==1.9.4"
bandit -c bandit.yaml -r sdd -lll
```

`tests.yml` 另有一个 `install-windows` job（`windows-latest`，push 和 PR 都运行），
只做 `install.ps1` 的端到端冒烟：用 `-SourcePath . -NoPath` 离线安装到
`RUNNER_TEMP\sdd-kit`，断言 `bin\sdd.cmd --version`、临时 git 仓库里的
`sdd init --dry-run` / `sdd init`（生成 `sdd/config.json`）和 `sdd doctor --json`。
它不覆盖 macOS/Linux 安装脚本，也不会访问 GitHub release 或 raw 下载。

这些检查不替代项目原有 test/build/security scan，原有 CI job 保持不动。

---

## 12. 与 AIDLC / Trellis / Matt skills 的关系

从第一性原理看，它们不在同一层：

| 方案 | 强项 | 缺什么 | 在本方案中的位置 |
|---|---|---|---|
| AIDLC | 强流程、强审计、完整证据链 | 初始化和日常操作重，vibecoding 体验差 | 高风险变更的 strict 模式参考 |
| Trellis | 任务记忆、会话绑定、接近无感 | 公司 Spec/Gate/trailer/CI 需另补 | 体验参考；本方案用会话指针 + 分支回退达到类似效果 |
| Matt skills | TDD、triage、review 等方法好 | 没有仓库状态机、Gate、CI 强制 | Agent 的方法层，嵌进 `sdd/prompts/` |
| 本 kit | 仓库自带、CLI-first、CI 硬校验、两个人工点 | 需要一次性接入和上下文补录 | L2 默认路径 |

结论：

- **Matt skills 不能直接满足 SDD**：它解决“Agent 怎么把活干好”，不解决“公司怎么证明活按流程干了”。
- **Trellis 不能直接满足 SDD**：它解决任务控制和上下文注入，不提供公司要求的工件、Gate 和 CI 校验。
- **AIDLC 能跑出 Trellis 的感觉，但要削掉它最有价值的审计仪式**；对 L2 来说不值得。
- 正确做法是：**Trellis 式的会话/任务控制 + 公司 SDD 的硬门禁 + CLI-first 的零配置接入**。

开源扫描里最接近的同类产品是 **Spec Kitty**。它已经有 `spec -> plan -> tasks -> next ->
review -> accept -> merge`、work package lane、worktree 隔离和 Charter/Doctrine，
控制面设计值得直接借鉴。但它仍需要项目级 `init`，公司的 6 个骨架、G0–G5、
commit trailer、PR 四要素、PRD index 和消费端 CI 校验也不在内建范围；截至
2026-11-14，其 gate 机制仍是 accepted design，当前 gate fault 还会 fail open。
所以它不是“装上就满足 L2”的替代品，详见 `LANDSCAPE.md` 的 Build vs Adopt 一节。

实际对照后，我们吸收了 Spec Kitty 控制面里成本最低、收益最直接的三点：

- `next` 增加稳定的 `step_id / kind / decision_required / question / options /
  prompt_file` 契约，Agent 不必自己猜当前步骤；
- 增加 `python -m sdd board` 和 `sdd_board`，直接看 Spec、Task 状态、进度、
  当前会话绑定和下一步；
- 增加每个 Spec 的 `events.jsonl` append-only 审计流，以及 `python -m sdd events`
  / `sdd_events`，记录每次状态迁移、Task 完成和人工检查点；它只是审计投影，
  不替代 `state.json` 和 `sdd.py` 的状态机。

暂不照搬它按 work package 自动计算 lane、创建 worktree 和执行 review/accept 的完整体系。
那套东西适合多 Agent 并行，但会显著增加 Git 和权限复杂度；等我们的并行 Agent 数量真的上来，
再作为独立适配层引入。

这也是本 kit 的设计：

```text
Matt 的方法
  + 公司 6 个骨架
  + 仓库状态机
  + 会话指针（类似 Trellis）
  + CI 硬校验
  + 两个人类检查点
```

更完整的取舍见 `ARCHITECTURE.md`，开源方案对照见 `LANDSCAPE.md`，推广步骤见 `ADOPTION.md`。

---

## 13. 目录结构

```text
AGENTS.md                     # 项目规则 + SDD 托管块
sdd/
  VERSION                     # 核心版本
  manifest.json               # 受保护文件哈希
  config.json                 # 业务仓库配置
  agent-block.md              # 写入 AGENTS.md 的托管块
  agent-contract.md           # SDD 详细契约
  core.py                     # Workspace 编排 + 会话指针
  cli.py                      # python -m sdd 入口
  launcher.py                 # 安装版入口解析与版本提示
  explorer.py                 # 只读单仓/多仓事实地图
  scripts/sdd.py              # 唯一状态机
  templates/                  # Spec/Design/Tasks/Verification/Gates
  prompts/                    # Agent 各阶段提示词
  context/                    # 服务卡、契约、ADR、术语
  hooks/                      # pre-commit / commit-msg / pre-push
  ci/                         # GitHub / GitLab 模板
  mcp/                        # 可选 MCP 适配器
docs/
  prd-index.md
  specs/
    SPEC-ORDER-001/
      spec.md
      design.md
      tasks.md
      verification.md
      gates.md
      decisions.md
      state.json
      PR_BODY.md
sdd/reports/
  SPEC-ORDER-001/
    gate0-report.md
    ...
    gate5-report.md
.sdd/runtime/sessions/        # 本地会话指针，已 gitignore
```

`deploy/` 和 `dsh/` 只留在 `sdd-kit` 源仓库，不复制到业务仓库。

---

## 14. 常见问题

### 14.1 多个活跃 Spec，`resume` 怎么知道是哪个？

按顺序：

1. 当前会话指针；
2. 当前分支名里的 `SPEC-XXX-NNN`；
3. 仓库只有一个活跃 Spec；
4. 以上都没有，才问一次。

推荐“一个 Spec 一个分支”。多人并行时用 `sdd_reserve_spec_id` 原子分配 ID。

### 14.2 `check` 报还有 TODO 或占位符

模板没填完。补完，不要删检查。

### 14.3 有 `[NEEDS CLARIFICATION]`

这是阻塞项。Agent 停下来问一个具体问题；人回答后清除标记，再 `approve`。

### 14.4 Hook 不生效

```powershell
git config core.hooksPath .githooks
```

Windows 下 Hook 由 Git Bash 执行。不要用 `--no-verify` 绕过。
如果仓库既有提交约定是 `feat(nav): ...`，先运行 `sdd init --commit-msg-mode loose` 并按需补 `Spec-Id`；`--no-verify` 会让所有 SDD 本地检查失效。

### 14.5 已有 `.gitlab-ci.yml`

不要覆盖。把 `sdd/ci/gitlab-ci.yml` 的 `sdd` job 合并进现有文件，保留原有 stage、image、cache 和测试 job。

### 14.6 `verify-core` 报核心被修改

说明有人改了 `sdd/` 受保护文件。恢复平台发布版本，或由平台团队评审后重新生成 manifest。业务定制请放在 `sdd/config.json`、`sdd/context/`、`docs/specs/`。

### 14.7 Agent 想改 `state.json`

拒绝。状态只能通过 `python -m sdd` 改变。

### 14.8 Agent 想 `approve` / `merge` / `unblock` / `rewind` / `waive`

拒绝。这些是人工动作，CLI 强制 `--human`，MCP 不暴露。

### 14.9 共享 MCP 能不能直接改我本地 clone？

不能。远端进程访问不到你电脑上的文件。共享 MCP 只做上下文、项目目录、Spec ID 预留和只读查询；写状态请用本地 CLI 或本地 stdio MCP。

### 14.10 装了新版却仍跑旧版

安装版入口通过 `sdd/launcher.py` 直接加载安装目录中的核心，不会把当前仓库的旧 `sdd/` 放在 `sys.path` 最前面。排查顺序：

1. 运行 `sdd --version`。如果还是旧版本，说明 PATH 指向升级前的 shim；重新执行一次安装脚本。
2. 运行 `sdd doctor`，`entry` 检查项会给出实际运行的版本和核心路径。
3. 如果版本已更新，但 stderr 出现“repository sdd/VERSION is …”，说明项目核心需要升级：运行 `sdd upgrade`（见 #69）。两边版本相同不会提示。
4. 需要临时运行仓库内核心时显式执行 `sdd --local ...` 或 `python -m sdd ...`；`sdd --kit ...` 可显式声明使用安装版。

### 14.11 PR 已合并但 Spec 没回写怎么办

`check --all --stage ci --check-git` 报“merge-base ... 之后没有 `Spec-Id:
<spec>` 的 commit”，但当前改动与这个 Spec 无关时，先怀疑那个 Spec 的 PR
已经合并、`state.json` 却还停在 `PR_READY`。

1. 运行 `python -m sdd doctor --json`，查看 `stale-specs`：
   - `error` 表示 `gh` 已确认 PR 合并，但 Spec 未回写；
   - `warning` 表示缺少 `pr_url`，或 `gh` 不可用/未登录/网络失败，无法自动验证。
2. 打开该 Spec 的 `docs/specs/<spec>/state.json` 和 `pr_url`，确认 PR 状态后补签：
   - 对话口令版：`python -m sdd merge --spec <spec> --request`，把返回的
     instruction 交给人类；收到 `确认 <code>` 后运行
     `python -m sdd merge --spec <spec> --confirm <code> --evidence "PR merged"`；
   - 人工终端版：`python -m sdd merge --spec <spec> --human --evidence "PR merged"`。
3. 补签后复跑 `python -m sdd check --all --stage ci --check-git`。不要改当前
   分支去补那个 Spec 的 commit，也不要放宽 `--check-git`。

`sdd doctor` 只检测和提示，不会自动改变 Spec 状态；`merge` 仍然是人工 Gate。

---

## 15. 自测

```powershell
$env:PYTHONIOENCODING='utf-8'
chcp 65001
python -m unittest discover -s tests -v
python -m sdd verify-core
python -m sdd verify-agent
python -m sdd check --all --stage ci --check-git
```

只跑 CLI 和 AGENTS 相关：

```powershell
python -m unittest -v tests.test_cli tests.test_agents tests.test_bootstrap tests.test_init
```

HTTP MCP 冒烟测试：

```powershell
python -m sdd.mcp.server --registry sdd-mcp.json `
  --transport streamable-http --host 127.0.0.1 --port 8765 --path /mcp
python sdd/mcp/smoke_client.py http://127.0.0.1:8765/mcp
```

---

## 16. 边界

- 不自动合并 PR；
- 不替人确认需求；
- 不伪造测试结果；
- 不保证官方认证；L2 强制路径的覆盖与缺口见
  [标准符合性基线](STANDARD-CONFORMANCE.md)；
- 高风险变更必须停下来找人；
- `sdd verify` 只有在能执行目标仓库测试时才有意义；
- 远端 MCP 不能直接修改开发者本地 clone；
- 历史项目知识仍需人工补录，工具只能降低补录成本。
