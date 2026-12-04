# 无 agent 目录仓库安装 /sdd 入口设计文档（Design）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-009 |
| 关联Spec | `docs/specs/SPEC-REQ-009/spec.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-04 |
| 状态 | Draft |
| 评审人 | sdd-kit 平台维护者 |

## 2. 设计目标

- 核心问题：`sdd init` 只根据目标仓库中已存在的 agent 目录决定是否安装入口，
  Codex 等通常没有 `.codex/` 的环境装完没有 `/sdd`，且用户不知道原因。
- 设计范围：新增显式 `--agents` 参数；在无显式参数时增加宿主环境变量探测；
  未命中时输出可操作提示；保持现有托管块哈希、幂等和用户文件保护语义。
- 非设计范围：不新增 agent 类型，不改 `AGENTS.md` 托管块规则，不改状态机、
  Gate、审计和入口模板内容，不引入第三方依赖。

## 3. 方案概述

- 高层方案：`sdd/skills.py` 增加 agent 名称规范化、环境探测和显式列表解析；
  `install_skills` 从“只接受已存在目录”改为“接受显式列表或自动探测结果”，
  目录不存在时由 `_install_file` 的父目录创建逻辑创建。
- 关键决策：在 `init_repository` 入口处先校验 `--agents`，非法值立即失败，
  保证不会产生半安装；显式列表优先于环境探测；自动模式取“已存在目录 ∪ 环境命中”，
  两者都为空时由 bootstrap 追加 warning。
- 方案对比：
  - 方案 A（采用）：在现有 `skills.py` seam 上扩展，保持入口模板、哈希和幂等逻辑不变。
  - 方案 B（不采用）：在 bootstrap 内复制目录映射和安装逻辑，会形成第二套入口规则。
- 环境信号与 `sdd/core.py` 的会话来源保持一致，并补充常见别名：
  - codex：`CODEX_THREAD_ID`、`CODEX_SANDBOX`
  - claude：`CLAUDE_CODE_SESSION_ID`、`CLAUDECODE`、`CLAUDE_CODE_ENTRYPOINT`
  - cursor：`CURSOR_CONVERSATION_ID`、`CURSOR_TRACE_ID`
  - agents：没有稳定宿主环境变量，仅支持目录探测或显式指定。

## 4. Spec覆盖关系

| FR/AC | 设计章节/模块 | 实现方式 | 验证方式 |
|---|---|---|---|
| FR-001 / AC-001-1 | `skills.py` 显式列表安装 | `parse_agents("codex")` 返回 `.codex`，`install_skills` 创建两个文件 | `test_explicit_agents_installs_codex_without_directory` |
| FR-001 / AC-001-2 | `skills.py` 列表规范化 | 逗号分隔、去空白、去重，按 `AGENT_TARGETS` 顺序安装 | `test_explicit_agents_accepts_multiple_names_and_dedupes` |
| FR-001 / AC-001-3 | `skills.py` 显式优先 | 显式列表不包含的已存在目录不进入安装集合 | `test_explicit_agents_does_not_touch_unlisted_existing_agent` |
| FR-002 / AC-002-1 | `skills.py` 环境探测 | `CODEX_THREAD_ID` 命中 `.codex` | `test_codex_env_detected` |
| FR-002 / AC-002-2 | `skills.py` 环境探测 | Claude 环境变量命中 `.claude` | `test_claude_env_detected` |
| FR-002 / AC-002-3 | `skills.py` 环境探测 | Cursor 环境变量命中 `.cursor` | `test_cursor_env_detected` |
| FR-002 / AC-002-4 | `bootstrap.py` 无命中提示 | 自动模式无目录且无环境命中时追加 warning，退出码仍为 0 | `test_no_agent_env_prints_actionable_notice` |
| FR-002 / AC-002-5 | `skills.py` 环境探测 | 合并所有命中的 agent 并去重 | `test_multiple_env_signals_detected` |
| FR-003 / AC-003-1 | `skills.py` 参数校验 | 未知名称抛 `ValueError`，错误文本列出四个合法值 | `test_unknown_agent_errors_with_choices` |
| FR-003 / AC-003-2 | `skills.py` 参数校验 | 空串或仅分隔符抛 `ValueError` | `test_empty_agent_list_errors` |
| FR-003 / AC-003-3 | `skills.py` 名称规范化 | 小写化、去前后空白、兼容前导点 | `test_agent_names_are_normalized` |
| FR-003 / AC-003-4 | `bootstrap.py` 前置校验 | 解析失败在写核心和 skill 之前 `_fail` | `test_invalid_agents_write_nothing` |
| FR-004 / AC-004-1 | `skills.py` 哈希幂等 | 第二次 init 比对托管块，无变化不产生动作 | `test_explicit_agents_second_init_is_idempotent` |
| FR-004 / AC-004-2 | `skills.py` 托管块合并 | 继续使用 `merge_managed_file` 保留块外内容 | `test_second_init_keeps_user_edits_outside_managed_block` |
| FR-004 / AC-004-3 | `skills.py` 哈希校验 | 块哈希不匹配返回 preserved | `test_second_init_keeps_user_edit_inside_managed_block` |
| FR-004 / AC-004-4 | `skills.py` 用户文件保护 | 无托管标记返回 preserved | `test_init_preserves_unmarked_user_skill` |
| FR-005 / AC-005-1 | `README.md`、`docs/GUIDE.md` | 参数表和入口章节补充 `--agents` 用法 | `ReadmeTests#test_agents_option_documented`、`GuideTests#test_agents_option_documented` |
| FR-005 / AC-005-2 | `README.md`、`docs/GUIDE.md` | 增加“为什么我的仓库没有 /sdd”排障说明 | `ReadmeTests#test_missing_sdd_troubleshooting`、`GuideTests#test_missing_sdd_troubleshooting` |
| FR-005 / AC-005-3 | 版本与 manifest | 0.14.6，最后执行 `manifest --write` | `test_release_metadata_and_ci_contract`、`verify-core` |

## 5. 系统架构

### 5.1 架构图

```mermaid
flowchart LR
    CLI["sdd init / bootstrap shim"] --> ARGS["add_init_arguments --agents"]
    ARGS --> BOOT["bootstrap.init_repository"]
    BOOT --> PARSE["skills.parse_agents"]
    BOOT --> INSTALL["skills.install_skills"]
    INSTALL --> DETECT["skills.detect_agents"]
    DETECT --> DIRS["已存在 agent 目录"]
    DETECT --> ENV["宿主环境变量"]
    INSTALL --> FILE["_install_file 托管块合并"]
    FILE --> HASH["merge_managed_file 哈希判断"]
```

### 5.2 模块划分

| 模块/服务 | 职责 | 输入 | 输出 | 依赖 |
|---|---|---|---|---|
| `sdd/skills.py` | agent 名称解析、环境探测、入口安装 | target、env、显式列表 | 安装动作、preserved、warnings | `sdd/agents.py` 托管块标记 |
| `sdd/bootstrap.py` | init 参数、前置校验、payload 汇总 | argparse 参数 | init payload | `skills`、`agents`、`core` |
| `sdd/cli.py` | 注册 init 子命令并决定退出码 | CLI argv | JSON/text、0/1 | `bootstrap` |
| `tests/test_init.py` | CLI 与安装行为回归 | 临时仓库 | 断言 | `sdd` |
| `tests/test_site.py` | README/GUIDE 文档可发现性 | 文档文本 | 断言 | 无 |

### 5.3 模块间交互

1. `sdd/cli.py` 通过 `add_init_arguments` 把 `--agents` 放入 namespace。
2. `init_repository` 在目标校验后调用 `parse_agents`；失败直接返回 `ok=false`。
3. 未传 `--agents` 时，`install_skills(agents=None)` 调用 `detect_agents`，
   合并已存在目录和环境命中。
4. 传入显式列表时，`install_skills` 只处理该列表，不调用环境探测。
5. 安装结果回到 bootstrap；无任何 agent 时 bootstrap 追加 warning。

## 6. 数据模型

- 实体定义：agent 名称为 `claude|agents|codex|cursor`，内部映射到
  `AGENT_TARGETS` 的 `.claude|.agents|.codex|.cursor` 键。
- 数据库变更：不涉及。
- 事务边界：不涉及；安装按文件幂等写入。
- 迁移方案：不涉及。

## 7. 接口契约

| 方法 | 路径 | 描述 | 归属AC |
|---|---|---|---|
| CLI | `sdd init --agents <list>` | 逗号分隔 agent 列表，大小写不敏感 | AC-001-1、AC-003-3 |
| CLI | `sdd init` | 自动探测目录与环境变量 | AC-002-1 |
| Python | `skills.parse_agents(value)` | 返回内部目录键；非法值抛 `ValueError` | AC-003-1、AC-003-2 |
| Python | `skills.detect_agents(target, env=None)` | 返回已存在目录与环境命中的并集 | AC-002-5 |
| Python | `skills.install_skills(target, apply=True, agents=None)` | 安装入口并返回动作汇总 | AC-001-1、AC-004-1 |

- 请求/响应结构：init payload 保持 `ok/kind/mode/target/project/actions/
  warnings/notices/preserved/checks/errors/dry_run/next`。
- 错误码：参数错误统一 `ok=false`，CLI 退出码 1；无命中提示不改变退出码。
- 兼容性：不传 `--agents` 且无环境命中时，行为等同旧版但多一条 warning。
- 契约文件：不涉及。

## 8. 认证、授权、幂等与安全

- 认证：不涉及。
- 授权：不涉及；不新增人工动作。
- 幂等：同一参数重复 init 不重写未变化的托管块；哈希不匹配时 preserved。
- 敏感数据：不读取或输出环境变量值，只判断是否存在。
- 审计：不写 SDD 状态或事件；init 仅返回 actions/preserved/warnings。

## 9. 关键决策ADR

- 引用：`docs/specs/SPEC-REQ-009/decisions.md`
- 判断依据：在既有 `skills.py` seam 扩展，避免复制状态机或入口映射；环境变量只作
  安装提示，不作为 SDD 会话身份或 Gate 证据。

## 10. 非功能需求设计

- 性能设计：只遍历四个固定目录和少量环境变量，O(1) 级开销。
- 可用性设计：错误文本直接列出合法值；无命中提示给出可复制的 `--agents` 示例。
- 可观测性：init payload 的 `actions`、`preserved`、`warnings` 足以定位安装结果。

## 11. 依赖与风险

| 风险/依赖 | 影响 | 缓解措施 | 负责人 |
|---|---|---|---|
| 测试进程本身带有 `CODEX_THREAD_ID` 等变量 | 现有“只装检测目录”用例出现额外 agent | 测试 helper 默认清空 agent 环境变量，专项用例显式注入 | sdd-kit 平台维护者 |
| 不同 IDE 环境变量不统一 | 部分宿主仍需显式 `--agents` | 覆盖已知变量并在 warning 中给出显式命令 | sdd-kit 平台维护者 |
| 用户改动托管块 | 重新 init 可能覆盖用户内容 | 沿用 `merge_managed_file` 哈希校验，保留用户修改 | sdd-kit 平台维护者 |
| README 行数接近 320 上限 | 新文档可能触发站点测试失败 | 合并参数表行并控制 README 行数 | sdd-kit 平台维护者 |
| manifest 在代码修改前生成 | CI 哈希不一致 | 版本和代码改完后最后执行 `sdd manifest --write` | sdd-kit 平台维护者 |

## 12. 回滚方案

- 触发条件：新增探测导致非预期 agent 入口被创建，或文档/版本校验失败。
- 回滚步骤：revert 本 PR 的代码与文档提交，重新执行 `python -m sdd manifest --write`
  并跑 `verify-core`、`verify-agent`、`check --all --stage ci --check-git`。
- 数据恢复：不涉及；用户已生成的入口文件可保留或手动删除，不修改 SDD 状态。

## 13. 验收标准

- [x] 技术方案覆盖全部适用 FR 和 AC。
- [x] 接口契约已检查格式、引用和项目约束。
- [x] 数据模型、迁移和回滚方案完整或已明确不涉及。
- [x] 认证、授权、幂等、敏感数据和审计方案完整。
- [x] 风险、缓解措施和回滚方案已明确。

## 14. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-04 | 1.0.0 | 初始版本 | SDD Agent |
