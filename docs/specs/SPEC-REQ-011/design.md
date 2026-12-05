# CI 浅克隆导致 Spec PR 在 PR_READY 必红设计文档（Design Lite）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-011 |
| 关联Spec | `docs/specs/SPEC-REQ-011/spec.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T19:15:06+08:00 |
| 工作流 | l2-hotfix |

## 2. 根因

- 现象：带未合并 Spec 的 PR 到达 `PR_READY` 后，GitHub Actions 的 `test` job 在
  `Check SDD artifacts` 步骤失败；同一提交在本地完整克隆执行同一命令通过。
- 根因：`test` job 的 checkout 使用默认浅克隆，未拉取主干历史，也没有
  `origin/main` 远端引用。`check_git()` 对非 `MERGED` Spec 必须先解析
  `origin/main`、`main` 或 `master` 才能计算 merge-base，三个 ref 都缺失时按设计返回错误。
- 证据：Issue #74 记录了 PR #72 的 runs 47392297650、47392420224 均因此变红；
  PIT-0012 记录了 `--json` 输出 `无法确定 merge-base；需要 origin/main、main 或 master 之一`；
  本地完整仓库同命令 exit 0。

## 3. 修复策略

- 修复方案：
  1. 在 `test` job 的 `actions/checkout@v4` 上设置 `fetch-depth: 0`，并在配置旁加注释，
     说明 `--check-git` 需要 merge-base 历史，不能退回到浅克隆。
  2. 保持 merge-base 解析顺序和 `check_git()` 的失败条件不变；仅把缺基线的错误文案补充为
     “CI 需完整历史（checkout 设 fetch-depth: 0）”。
  3. 在 CI 契约测试中断言 test job 的 checkout 具备完整历史；在 Git 审计测试中断言错误
     文案包含修复提示。
  4. 因修改受保护文件 `sdd/scripts/sdd.py`，版本从 0.14.7 升至 0.14.8，同步
     `sdd/VERSION`、`sdd/__init__.py`、引擎 `VERSION`、`install.ps1`、`pyproject.toml`
     和发布文档，最后运行 `sdd manifest --write`。
- 备选方案：
  - 仅把 `resolve_merge_base()` 改成兼容 `FETCH_HEAD`：会把环境问题藏进状态机，
    且无法保证完整审计范围，不采用。
  - 新增 `SDD_BASE_REF` 环境变量：解决问题但扩大接口面，本 hotfix 不需要，不采用。
  - 只改错误文案：CI 仍会红，不能解决用户问题，不采用。
- 不修的影响：每个未到 `MERGED` 的 Spec PR 都要人工先提交交付状态才能变绿，
  CI 信号持续失真，评审者会把环境失败误判为代码回归。

## 4. 影响范围

| 模块/服务 | 影响 | 兼容性 | 回滚风险 |
|---|---|---|---|
| `.github/workflows/tests.yml` | `test` job 检出完整历史并保留说明注释 | 只影响 CI 检出，不改变检查命令 | 低；删除配置即可回滚，但问题会复现 |
| `sdd/scripts/sdd.py` | 缺 merge-base 时错误文案增加 CI 提示 | 失败条件和审计范围不变 | 低；文案改动可随版本回滚 |
| `tests/test_ci_contract.py`、`tests/test_trace.py` | 增加工作流契约和错误文案断言 | 只增强测试 | 低 |
| 版本与 manifest | 0.14.8 的版本、安装器和哈希清单同步 | 常规补丁版本，接口不变 | 低；整体 revert 后重生成 manifest |
| `security`、`install.ps1 smoke` | 不改 job 定义 | 预期行为不变 | 低 |

## 5. 接口契约与数据

- 接口契约：不新增 CLI 参数或 MCP 工具；`check --all --stage ci --check-git` 的命令行、
  退出码和 JSON 字段不变，仅缺 merge-base 的错误字符串增加提示。
- 数据变更：不涉及。Git 历史只作为只读审计输入。
- 兼容性：完整克隆、已有主干引用的仓库行为不变；缺少基线时仍失败。

## 6. 依赖与风险

| 风险/依赖 | 影响 | 缓解措施 | 负责人 |
|---|---|---|---|
| `fetch-depth: 0` 后 PR 检出仍无 `origin/main` | check 仍无法解析 merge-base | 在 PR 的 test job 日志中核对 `git rev-parse origin/main`；若缺失，在 check 步骤前显式 fetch 并建立 `refs/remotes/origin/main` | sdd-kit 平台维护者 |
| 完整历史增加检出耗时 | test job 变慢 | 仅 `test` job 需要完整历史；接受该成本，security 与 install smoke 保持默认检出 | sdd-kit 平台维护者 |
| 错误文案变更破坏既有断言 | 单测或下游日志匹配失败 | 保留“无法确定 merge-base”原句，只追加提示；同步更新测试 | sdd-kit 平台维护者 |
| 版本与 manifest 不同步 | CI 契约测试失败 | 所有代码修改完成后再升版本并执行 `sdd manifest --write`，提交前检查 diff | sdd-kit 平台维护者 |
| 主干在实现期间前进 | 分支落后，CI 结果不代表最新主干 | 推送前 fetch 并 rebase 到最新 `origin/main`，重跑全量门禁 | sdd-kit 平台维护者 |

## 7. 回滚方案

- 回滚条件：完整历史检出导致 CI 异常变慢或 checkout 失败，或诊断文案引起契约不兼容。
- 回滚步骤：revert 本 PR 的提交；若保留版本提交，则恢复 `sdd/scripts/sdd.py` 文案后
  重新执行 `python -m sdd manifest --write`；必要时移除 checkout 的 `fetch-depth` 配置。
- 数据回滚：不涉及持久化数据；测试与 Spec 工件随 Git 恢复。

## 8. Spec覆盖关系

| FR/AC | 设计章节/模块 | 实现方式 | 验证方式 |
|---|---|---|---|
| FR-001 / AC-001-1 | CI checkout | `fetch-depth: 0` + 原因注释 | `CiWorkflowTests#test_ci_workflow_checkout_has_full_history` |
| FR-001 / AC-001-2 | CI test job | PR CI 实际执行 `check --check-git` | PR 的 test 3.11/3.12 job |
| FR-002 / AC-002-1 | `check_git` | 不改解析顺序和审计逻辑 | 全量单测 + 本地完整仓库运行 |
| FR-002 / AC-002-2 | `check_git` | 缺基线仍返回错误 | `CommitAuditTests#test_missing_merge_base_reports_error` |
| FR-002 / AC-002-3 | 本地集成 | depth-1 克隆复现，fetch 后复跑 | PR 正文记录两条命令输出 |
| FR-003 / AC-003-1 | `check_git` 错误文案 | 追加 `fetch-depth: 0` 提示 | `CommitAuditTests#test_missing_merge_base_reports_error` |
| FR-004 / AC-004-1 | 版本与 manifest | 0.14.8 + `manifest --write` | `GateBoundaryTests#test_release_metadata_and_ci_contract`、`verify-core` |

## 9. 验收标准

| AC | 验证方式 | 证据 |
|---|---|---|
| AC-001-1 | 工作流契约测试 | checkout 配置包含 `fetch-depth: 0` 和原因注释 |
| AC-001-2 | PR CI | test 3.11/3.12 全绿 |
| AC-002-1 | 本地完整仓库 + 全量单测 | 与原行为一致 |
| AC-002-2 | 缺基线单测 | 仍返回 merge-base 错误 |
| AC-002-3 | 本地 depth-1 克隆 | fetch 前失败、fetch 后通过 |
| AC-003-1 | 错误文案断言 | 同时包含原错误和 `fetch-depth: 0` |
| AC-004-1 | 版本/manifest 测试 | 版本一致、哈希匹配 |
