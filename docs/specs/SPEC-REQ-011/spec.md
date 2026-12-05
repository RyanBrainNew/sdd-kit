# CI 浅克隆导致 Spec PR 在 PR_READY 必红规格说明书（Spec）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-011 |
| 工作项 ID | SDD-GH-074 |
| FEAT ID | FEAT-013 |
| 原始需求来源 | https://github.com/RyanBrainNew/sdd-kit/issues/74 |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T19:15:06+08:00 |
| 状态 | Draft |
| 版本号 | 1.0.0 |
| 产品类型 | 传统产品 |
| 模板适配 | 核心骨架 |
| 关联人 | 产品负责人：待确认；技术负责人：待确认 |
| 原型版本 | 不涉及 |

## 2. 范围声明

- In-Scope：
  - 调整 CI `test` job 的检出与 Git 历史准备，使非 `MERGED` Spec 的 PR 能解析 merge-base。
  - 在同一工作流中保留说明完整历史必要性的注释，防止该配置被后续优化移除。
  - `check --check-git` 在无法解析 merge-base 时仍失败，但错误信息补充 CI 完整历史提示。
  - 为上述行为补充测试、文档和受保护文件版本/manifest 更新。
- Out-of-Scope：
  - 改变 merge-base 解析顺序，或新增 `SDD_BASE_REF` 等外部基准分支开关。
  - 放宽 `--check-git` 的校验强度，或允许缺少 merge-base 时静默通过。
  - 改变 `security` 与 `install.ps1 smoke` job 的检查内容。
  - 合并 PR、推送 `main`，或代替人工执行 `approve` / `merge`。

## 3. 业务上下文

### 3.1 干系人与角色

| 角色 | 诉求 | 使用场景 | 责任边界 |
|---|---|---|---|
| 需求开发者 | Spec PR 在人工确认交付前就能通过 CI 门禁 | 创建或更新 SDD Spec PR | 按 SDD 流程提交工件和代码，不绕过检查 |
| CI 维护者 | 门禁失败代表真实问题，而不是检出环境缺历史 | 维护 GitHub Actions 工作流 | 保证 test job 具备 merge-base 所需历史 |
| 评审者 | 看到可信的 CI 信号和可读的失败原因 | 评审 PR 和合并前判断 | 不代替管理员合并 PR |

### 3.2 业务流程

1. 开发者从主干切出分支并创建 Spec，提交未合并状态的工件与代码。
2. CI `test` job 检出代码，安装依赖并执行单元测试、核心校验和 `check --all --stage ci --check-git`。
3. `check_git` 需要以 `origin/main`、`main` 或 `master` 为基线计算 merge-base，并审计基线之后的提交。
4. CI 具备完整历史时，非 `MERGED` Spec 正常通过 Git 审计；缺少基线时仍明确失败。

### 3.3 业务规则

- BR-001：CI 检出环境必须提供足以计算 merge-base 的 Git 历史，不得通过业务代码降级规避审计。
- BR-002：无法确定基线属于环境错误，`--check-git` 必须继续返回失败。
- BR-003：受保护文件发生修改时，版本号和 manifest 必须在同一变更中保持一致。

## 4. 功能需求与验收条件

### FR-001 CI test job 提供完整 Git 历史

- 功能描述：`test` job 在检出后具备主干历史和可解析的远端主干引用，使非 `MERGED` Spec 的 PR 能计算 merge-base。
- 用户场景：开发者提交处于 `PR_READY` 的 Spec PR 时，CI 不需要人工先执行 merge 确认即可通过 Git 审计。
- 验收条件：
  - AC-001-1：Given `.github/workflows/tests.yml` 的 `test` job，When 解析 checkout 配置，Then checkout 使用 `fetch-depth: 0` 并在该配置附近包含说明完整历史必要性的注释。【执行路径：本地单元测试】
  - AC-001-2：Given 非 `MERGED` Spec 的 PR，When CI 执行 `check --all --stage ci --check-git`，Then 能找到 `origin/main`、`main` 或 `master` 之一并完成 merge-base 审计。【执行路径：CI 集成测试】

### FR-002 保持 --check-git 校验语义

- 功能描述：修复只补齐 CI 环境历史，不降低 Git 审计强度；本地完整仓库和缺少基线时的失败行为保持原样。
- 用户场景：评审者可以继续信任 `--check-git` 对提交 trailer、Spec 关联和范围审计的结果。
- 验收条件：
  - AC-002-1：Given 本地完整克隆且存在可解析基线，When 执行 `check --all --stage ci --check-git`，Then 结果与修复前一致并通过。【执行路径：本地单元测试 + 人工评审】
  - AC-002-2：Given 仓库没有任何可用主干引用，When 执行 `check --check-git`，Then 仍返回包含 merge-base 错误的非零失败，不得静默通过。【执行路径：本地单元测试】
  - AC-002-3：Given 仅有深度为 1 的克隆且没有远端主干引用，When 执行 `check --all --stage ci --check-git`，Then 以 merge-base 错误失败；补充完整主干历史后复跑通过。【执行路径：本地集成验证】

### FR-003 缺少基线时给出可操作提示

- 功能描述：`check_git` 的 merge-base 缺失错误补充 CI 需要完整历史的提示，减少把环境问题误判为业务回归。
- 用户场景：开发者查看 CI 日志时，可以直接从错误信息判断应先检查 checkout 历史配置。
- 验收条件：
  - AC-003-1：Given 仓库无法解析 merge-base，When 执行 `check --check-git`，Then 错误信息同时包含“无法确定 merge-base”和 `fetch-depth: 0` 的修复提示。【执行路径：本地单元测试】

### FR-004 受保护文件版本与 manifest 一致

- 功能描述：若本次修复修改状态机脚本等受保护文件，则同步升级版本并重新生成 manifest。
- 用户场景：发布与安装链路能准确标识包含本修复的版本，契约测试不会因哈希过期失败。
- 验收条件：
  - AC-004-1：Given 本次变更修改了受保护文件，When 检查版本与 manifest，Then `sdd/VERSION` 高于 0.14.7，且 manifest 中所有受保护文件哈希与工作区一致。【执行路径：本地单元测试】

### 4.1 UI规格（涉及前端UI时必填）

不涉及（如涉及，填写页面、交互、状态覆盖、响应式和原型登记）。

## 5. 边界与异常

| 场景类型 | 场景描述 | 关联FR/AC | 预期行为（错误码/降级策略/提示信息） |
|---|---|---|---|
| 边界场景 | `fetch-depth: 0` 后仍没有 `origin/main` 引用 | FR-001；AC-001-2 | 在 check 步骤前显式 `git fetch --no-tags origin main` 并建立远端引用；不降低检查强度 |
| 边界场景 | 本地完整仓库已有 `origin/main` | FR-002；AC-002-1 | 行为与修复前一致，不额外改变提交审计范围 |
| 异常场景 | 仓库完全没有 `origin/main`、`main` 或 `master` | FR-002；FR-003；AC-002-2；AC-003-1 | `check --check-git` 继续失败，并提示 CI 需完整历史及 `fetch-depth: 0` |
| 异常场景 | 受保护文件变更但版本或 manifest 未同步 | FR-004；AC-004-1 | 契约测试失败，禁止交付 |

## 6. 非功能需求

| 类型 | 要求 | 指标/验收方式 | 关联FR/AC |
|---|---|---|---|
| 性能 | 完整历史检出不得显著拖慢 test job | 以 PR CI 运行时长可接受为准 | FR-001；AC-001-2 |
| 安全 | 不新增写权限、不执行不受信任输入；security job 保持通过 | PR 的 security job 全绿 | FR-001；FR-002；AC-001-2 |
| 可用性 | 缺少基线时错误信息可操作 | 错误文案包含修复提示 | FR-003；AC-003-1 |

## 7. 外部接口

| 方法 | 路径 | 用途 | 归属AC |
|---|---|---|---|
| 不涉及 | 不涉及 | 不涉及 | 不涉及 |

- 请求/响应示例：涉及接口时填写，并遵循 `AGENTS.md` 的接口契约。
- 契约文件：`docs/specs/SPEC-REQ-011/api/`（按需）

## 8. 数据模型

- 核心实体定义：不涉及。本需求只调整 CI 检出环境和错误提示，不新增或修改业务数据实体。
- 数据流说明：不涉及。Git 历史仅作为只读审计输入，不写入持久化业务数据。

## 9. 约束与假设

- 技术约束：只使用 Python 标准库和现有 GitHub Actions 能力；CI 必须保留 `check --all --stage ci --check-git`。
- 业务约束：不改变 SDD 状态机语义，不接受通过放宽校验来让 PR 变绿。
- 假设条件：GitHub Actions checkout 在 `fetch-depth: 0` 后能够提供主干历史；若实测缺少 `origin/main`，则按边界场景显式 fetch。
- 假设条件：本次基线为 `origin/main` 的 0.14.7 版本；主干前进时先 rebase 再重跑门禁。

## 10. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-05T19:15:06+08:00 | 1.0.0 | 初始版本 | SDD Agent |

> 本文件原地修改，以 Git 历史作为物理版本、元数据版本号作为语义版本；禁止创建平行版本文件。

## 11. AI能力规格

不适用（传统产品）；AI 类产品按模板要求填写能力边界、模型版本和降级策略。

## 12. 上下文与知识规格

不涉及（涉及 RAG、知识库或上下文交互时填写）。

## 13. 统计性验收标准

不涉及（存在无法用确定性 AC 表达的 AI 质量要求时填写）。

## 14. AI安全合规

不适用（AI 类产品按项目安全要求填写提示注入防护、内容安全和数据合规）。

## 15. 成本与性能

不涉及（AI 类产品填写 Token 预算、时延和峰值要求）。

## 16. 运行监控与效果度量

不涉及（AI 类产品填写效果指标、看板和调用链溯源）。

## 17. 自主程度与人机分工

不适用（仅 AI 原生·L4 产品填写）。

## 18. Agent行为规格

不适用（仅 AI 原生·L4 产品填写）。

## 19. 审计与回放

不适用（仅 AI 原生·L4 产品填写）。

## 20. 多智能体协同

不涉及（仅涉及多智能体架构时填写）。

## 21. 自检清单（评审辅助，不作Gate依据）

- [ ] Spec ID 格式正确，并与目录名一致。
- [ ] 工作项 ID 存在且不含前导 `%`。
- [ ] In-Scope 和 Out-of-Scope 均已明确填写。
- [ ] FR/AC 编号唯一、稳定，每个 FR 至少包含一条 AC。
- [ ] 每条 AC 包含可判定的 Given/When/Then，并可映射到本地单元测试。
- [ ] 边界、异常、非功能需求、接口、数据模型和约束均已填写或明确不涉及。
- [ ] 残留澄清标记为 0。
- [ ] 变更历史已更新，未创建平行版本文件。
