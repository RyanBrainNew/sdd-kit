# 决策记录

> 记录实现过程中做出的关键取舍。没有就保持为空。

## Decisions

### D-001 使用独立 `sdd upgrade` 而不是 `sdd init --upgrade`

- 背景：`init` 的 repair 语义只补缺失文件，`--force` 已用于刷新核心但不覆盖 hooks；
  新增跨版本覆盖需要同时表达版本方向、dry-run 和文件级差异。
- 决策：新增独立 `sdd upgrade`，与 `init` 并列；内部复用 bootstrap 的 helper。
- 结果：同版本可以直接成功退出，高版本可以拒绝，低版本才执行覆盖；`init` 行为不变。

### D-002 核心只覆盖当前发布文件，不删除未知历史文件

- 背景：旧仓库可能包含团队自己的 `sdd/` 扩展文件，升级不应猜测其归属。
- 决策：覆盖当前 CLI 提供的核心文件，保留 config/context/reports；不删除其他文件。
- 结果：升级风险可控，但历史垃圾文件需要平台团队后续人工清理。

### D-003 hooks 采用覆盖而非保留

- 背景：旧 hooks 可能缺少 pre-push 或与当前 commit 规则不兼容。
- 决策：升级时用新核心模板覆盖三条 hooks，并设置 `core.hooksPath=.githooks`。
- 结果：升级后 hooks 行为一致；本地自定义 hook 应通过 Git 备份恢复或迁移。

## Blocked
