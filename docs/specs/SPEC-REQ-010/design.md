# 为旧版本初始化的项目提供一次性升级路径设计文档（Design）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-010 |
| 关联Spec | `docs/specs/SPEC-REQ-010/spec.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05 |
| 状态 | Draft |
| 评审人 | sdd-kit 平台维护者 |

## 2. 设计目标

- 核心问题：旧仓库的核心、hooks、配置、AGENTS 托管块和 agent 入口都停留在安装时的版本；
  现有 `init` 在 repair 模式只补缺失文件，`--force` 又不覆盖已存在 hooks，用户只能手删。
- 设计范围：新增 `sdd upgrade` 子命令，复用现有 init、托管块、入口安装、manifest 和
  doctor 能力，完成版本判定、核心覆盖、hooks 刷新、配置补齐、AGENTS 置顶、入口更新、
  dry-run 和变更范围约束。
- 非设计范围：不改状态机、Gate、审批、审计和 workflow 预设；不下载网络包；不删除
  当前核心不存在的历史文件；不自动提交或合并。

## 3. 方案概述

- 高层方案：在 `sdd/bootstrap.py` 增加 `upgrade_repository`，由 `sdd/cli.py` 注册
  `upgrade` 子命令。升级流程按“版本判定 → 计划差异 → 写核心 → 合并 config →
  重排 AGENTS → 刷新 hooks/布局 → 更新入口 → 更新忽略规则 → 重建 manifest →
  自检”执行。
- 关键决策：采用独立 `sdd upgrade`，而不是 `sdd init --upgrade`。原因：
  1. `init` 的语义是“安装或修复”，repair 模式默认不覆盖已有文件；把 destructive 的
     全量核心刷新塞进 init 会让 `--force` 与 `--upgrade` 的组合语义含糊。
  2. 独立命令可以强制版本方向规则：同版本直接成功退出，高版本拒绝，低版本才写盘。
  3. dry-run 输出可以按文件列出差异，而 init 的动作以步骤聚合，不适合升级审计。
- 方案对比：
  - 方案 A（采用）：复用 bootstrap 的现有 helper，新增 upgrade 编排层。
  - 方案 B（不采用）：`init --upgrade` 复用 repair + force；需要额外参数区分“修复”
    和“跨版本覆盖”，且无法自然表达“同版本幂等退出”。
  - 方案 C（不采用）：手删 `sdd/` 后重装；会丢失用户配置和未提交状态，风险高。
- 版本判定：读取目标 `sdd/VERSION` 与 CLI `__version__`，按三段数字比较。
  低版本执行，相同版本返回 `latest=true` 且无动作，高版本返回 `ok=false`。
- 核心选择：沿用 `_iter_core_files`，仍跳过 `config.json`、`manifest.json`、`reports`；
  升级场景额外跳过 `context`，避免覆盖团队知识。其余文件逐个比较后覆盖。
- hooks：核心覆盖后用新核心的 init 引擎带 `--force` 刷新三条 hooks，并设置
  `core.hooksPath=.githooks`；这同时复用 PRD 索引和布局创建逻辑。
- 配置：递归“只补缺失键”合并当前默认配置；已有标量、列表、对象值不覆盖；`project`
  为空时才用目录名兜底；`test_commands` 保留原值。
- AGENTS：复制新 `agent-block.md` 后调用 `sync_agents`，即 `merge_managed_block`，
  托管块置顶并保留用户内容。
- 入口：调用 `install_skills(target, apply=apply)`，自动使用已存在 agent 目录与宿主
  环境信号的并集，沿用托管块哈希的更新/保留语义。
- dry-run：所有计划通过只读比较生成，不创建目录、不写文件、不执行引擎 init；
  真实执行复用同一份计划结果。

## 4. Spec覆盖关系

| FR/AC | 设计章节/模块 | 实现方式 | 验证方式 |
|---|---|---|---|
| FR-001 / AC-001-1 | 版本判定 / `upgrade_repository` | 目标版本低于 CLI 时执行完整升级并写入新 VERSION | `test_upgrade_legacy_workspace` |
| FR-001 / AC-001-2 | 版本判定 | 相同版本提前返回 `latest=true`、`actions=[]` | `test_second_upgrade_is_idempotent` |
| FR-001 / AC-001-3 | 版本判定 | 目标版本更高时 `_fail`，错误包含双方版本 | `test_reject_newer_repository` |
| FR-001 / AC-001-4 | 目标校验 | 缺 VERSION/config 时提示改用 `sdd init` | `test_reject_uninitialized_target` |
| FR-002 / AC-002-1 | 核心覆盖 / manifest | `_iter_core_files` 差异计划 + `_apply_core_files` + `write_manifest` | `test_upgrade_adds_new_core_modules`、`verify_core` |
| FR-002 / AC-002-2 | hooks 刷新 | 新核心 init `--force` 覆盖三条 hooks 并 chmod | `test_upgrade_refreshes_hooks` |
| FR-002 / AC-002-3 | 保留范围 | 跳过 `reports`、`context`、`.sdd`，不遍历 docs/specs | `test_upgrade_preserves_specs_reports_runtime` |
| FR-002 / AC-002-4 | 幂等 | 第二次同版本提前返回，不进入写盘路径 | `test_second_upgrade_is_idempotent` |
| FR-003 / AC-003-1 | 配置迁移 | 递归补缺失默认键，保留 project/test_commands | `test_upgrade_preserves_config_user_values` |
| FR-003 / AC-003-2 | 配置迁移 | 已有对象递归合并，只补缺失嵌套键 | `test_upgrade_merges_nested_defaults` |
| FR-003 / AC-003-3 | dry-run | 配置只比较不写盘 | `test_dry_run_changes_nothing` |
| FR-004 / AC-004-1 | AGENTS 重排 | `sync_agents` → `merge_managed_block` 置顶 | `test_upgrade_moves_agents_block_to_top` |
| FR-004 / AC-004-2 | AGENTS 幂等 | 第二次升级提前返回，AGENTS 字节不变 | `test_second_upgrade_is_idempotent` |
| FR-005 / AC-005-1 | 入口刷新 | `install_skills(agents=None)` 探测已有目录 | `test_upgrade_refreshes_existing_agent_entry` |
| FR-005 / AC-005-2 | 入口刷新 | 环境变量命中时创建对应入口 | `test_upgrade_installs_env_detected_agent` |
| FR-005 / AC-005-3 | 入口保护 | 托管块哈希不匹配时 preserved | `test_upgrade_preserves_user_modified_entry` |
| FR-006 / AC-006-1 | dry-run | 只读计划，不创建目录或写文件 | `test_dry_run_changes_nothing` |
| FR-006 / AC-006-2 | 变更范围 | 业务文件不在任何写盘计划中 | `test_upgrade_does_not_touch_business_files` |
| FR-006 / AC-006-3 | 布局与忽略规则 | 引擎 init 创建 PRD 索引；`_gitignore_plan` 幂等追加 | `test_upgrade_creates_prd_index_and_gitignore` |
| FR-007 / AC-007-1 | 自检 | 升级后 commit 并运行 `run_doctor` | `test_upgraded_workspace_passes_doctor` |
| FR-007 / AC-007-2 | 文档 | README/GUIDE 增加升级章节 | `test_upgrade_documented` |
| FR-007 / AC-007-3 | 版本与 manifest | 0.14.7，最后执行 `manifest --write` | `test_release_metadata_and_ci_contract`、`verify-core`、CI |

## 5. 系统架构

### 5.1 架构图

```mermaid
flowchart LR
    CLI["sdd upgrade"] --> BOOT["bootstrap.upgrade_repository"]
    BOOT --> VER["版本判定"]
    VER -->|低版本| PLAN["差异计划"]
    VER -->|同版本| DONE["latest=true"]
    VER -->|高版本| FAIL["ok=false"]
    PLAN --> CORE["核心覆盖"]
    CORE --> CFG["config 递归补缺"]
    CORE --> AG["AGENTS 托管块置顶"]
    CORE --> ENG["引擎 init --force"]
    ENG --> HOOK[".githooks + PRD 索引"]
    BOOT --> SKILL["install_skills 目录/环境探测"]
    BOOT --> IGN[".gitignore"]
    BOOT --> MAN["write_manifest"]
    MAN --> CHECK["verify-core / verify-agent"]
```

### 5.2 模块划分

| 模块/服务 | 职责 | 输入 | 输出 | 依赖 |
|---|---|---|---|---|
| `sdd/bootstrap.py` | 升级编排、版本判定、差异计划、config 合并 | argparse 参数 | upgrade payload、写盘动作 | `core`、`agents`、`skills` |
| `sdd/cli.py` | 注册 `upgrade`、输出、退出码 | argv | JSON/text 与 0/1 | `bootstrap` |
| `sdd/scripts/sdd.py` | 引擎 init：布局、PRD、hooks、hooksPath | `init --force --hooks` | engine actions | 无 |
| `sdd/agents.py` | AGENTS 托管块置顶 | AGENTS 文本与块 | 新 AGENTS | 无 |
| `sdd/skills.py` | agent 入口安装与保留 | target、env | actions/preserved | `agents` 标记 |
| `sdd/core.py` | manifest 生成与核心校验 | 目标仓库 | manifest/errors | 无 |
| `tests/test_upgrade.py` | 升级行为与回归 | 旧版夹具 | 断言 | CLI、doctor |

### 5.3 模块间交互

1. CLI 解析 `sdd upgrade`，`upgrade_repository` 校验目标与核心存在性。
2. `upgrade_repository` 读取目标 VERSION，与 `sdd.__version__` 比较。
3. 低版本时生成核心差异列表；`--dry-run` 直接返回动作，不写盘。
4. 真实执行先覆盖核心，再递归合并 config。
5. 复制新 `agent-block.md` 后调用 `sync_agents`，把托管块移到首行。
6. 调用新核心 `sdd.py init --force --hooks --json`，刷新 hooks、PRD 索引和 hooksPath。
7. 调用 `install_skills` 更新入口；按 `.gitignore` 计划追加忽略项。
8. 最后 `write_manifest` 重建哈希清单，并执行 `verify_core` / `verify_agents`。

## 6. 数据模型

- 实体定义：版本是 `major.minor.patch` 字符串；配置是 JSON 对象；动作是
  `{action, path}`；preserved 是路径列表。
- 数据库变更：不涉及。
- 事务边界：不做跨文件原子事务；先完成全部计划和前置校验，写盘顺序保证核心先于
  引擎 init，manifest 最后生成。写盘失败返回 `ok=false`，不写 SDD 状态。
- 迁移方案：配置递归补缺失键；核心文件按当前 CLI 覆盖；不删除未知历史文件。

## 7. 接口契约

| 方法 | 路径 | 描述 | 归属AC |
|---|---|---|---|
| CLI | `sdd upgrade [--target <repo>] [--dry-run] [--json]` | 升级已初始化仓库 | AC-001-1、AC-006-1 |
| Python | `bootstrap.upgrade_repository(args)` | 返回 upgrade payload | AC-001-1 |
| Python | `bootstrap._merge_missing_defaults(existing, defaults)` | 递归补缺配置 | AC-003-1、AC-003-2 |
| 引擎 | `sdd.py init --force --hooks --json` | 刷新 hooks、PRD 与 hooksPath | AC-002-2、AC-006-3 |

- 请求/响应结构：`ok`、`kind=upgrade`、`target`、`from_version`、`to_version`、
  `latest`、`actions`、`preserved`、`warnings`、`checks`、`errors`、`dry_run`、`next`。
- 错误码：版本过高、未初始化、目标不可写、源核心不完整均返回 `ok=false`，CLI 退出 1；
  同版本成功退出 0。
- 兼容性：不改变 `sdd init` 参数和语义；不改变状态机与 MCP 暴露面。
- 契约文件：不涉及。

## 8. 认证、授权、幂等与安全

- 认证：不涉及。
- 授权：升级不是人工 Gate，不新增 `--human`；它只改仓库本地文件。
- 幂等：同版本直接返回；低版本完成升级后版本等于 CLI，再次执行无动作。
- 敏感数据：不读取用户配置值以外的秘密；不输出环境变量值。
- 审计：不写 `state.json` / `events.jsonl`；通过 `actions`、`preserved`、`warnings`
  和 Git diff 审计改动。

## 9. 关键决策ADR

- 引用：`docs/specs/SPEC-REQ-010/decisions.md`
- 判断依据：独立 upgrade 命令能清晰表达版本语义和 destructive 覆盖范围；复用现有
  bootstrap / agents / skills / manifest / engine init，避免第二套状态或入口规则。

## 10. 非功能需求设计

- 性能设计：只遍历当前核心文件和目标核心文件，文件数量固定；dry-run 与真实执行共用
  计划逻辑，不额外扫描业务代码。
- 可用性设计：错误信息包含双方版本和修复方向；dry-run 的 actions 直接给出路径。
- 可观测性：payload 同时提供 `from_version`、`to_version`、`latest`、动作和自检结果。

## 11. 依赖与风险

| 风险/依赖 | 影响 | 缓解措施 | 负责人 |
|---|---|---|---|
| 目标核心版本高于 CLI | 降级覆盖导致行为回退 | 升级前严格比较并拒绝高版本 | sdd-kit 平台维护者 |
| 引擎 init `--force` 覆盖本地 hooks | 用户自定义 hook 丢失 | 文档提示升级会覆盖 hooks，建议先备份；回滚用 Git 恢复 | sdd-kit 平台维护者 |
| 配置递归合并覆盖用户新键 | 用户配置丢失 | 只补缺失键，已有值不覆盖；专项测试 | sdd-kit 平台维护者 |
| 环境变量导致测试多装入口 | 测试不稳定 | 测试 helper 默认清理 agent 环境变量，专项用例显式注入 | sdd-kit 平台维护者 |
| manifest 早于最后代码修改生成 | CI 哈希失败 | 版本和代码全部完成后最后执行 `manifest --write` | sdd-kit 平台维护者 |
| 旧仓库未跟踪核心 | `doctor` core-tracked 报错 | 文档要求升级后审核并 `git add sdd AGENTS.md` 后提交 | sdd-kit 平台维护者 |

## 12. 回滚方案

- 触发条件：升级覆盖了不应改的文件、doctor 失败或版本方向判断错误。
- 回滚步骤：使用 Git 恢复升级前的 `sdd/`、`.githooks/`、`AGENTS.md`、`.gitignore`
  和 `docs/prd-index.md`；或 revert 对应提交后重新执行 `python -m sdd manifest --write`。
- 数据恢复：Spec、报告和 `.sdd/runtime` 不被升级修改，无需恢复；业务文件未被触碰。

## 13. 验收标准

- [x] 技术方案覆盖全部适用 FR 和 AC。
- [x] 接口契约已检查格式、引用和项目约束。
- [x] 数据模型、迁移和回滚方案完整或已明确不涉及。
- [x] 认证、授权、幂等、敏感数据和审计方案完整。
- [x] 风险、缓解措施和回滚方案已明确。

## 14. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-05 | 1.0.0 | 初始版本 | SDD Agent |
