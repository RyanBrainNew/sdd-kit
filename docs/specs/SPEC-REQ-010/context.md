# 需求上下文

- Work item: `SDD-GH-069`
- Issue: https://github.com/RyanBrainNew/sdd-kit/issues/69

## 原始需求

0.11.2 初始化的仓库缺 `doctor`、`skills`、`pre-push` 和新配置字段，AGENTS 托管块也不在
顶部；用户没有升级命令，只能手删 `sdd/` 重装。需要 `sdd upgrade` 在不触碰业务代码的前提下
一次性补齐，并保留 Spec、报告、运行产物和用户配置。

## 调研事实

- `sdd init` 在 repair 模式下默认只补缺失文件；`--force` 会刷新核心，但现有引擎 init
  不带 `--force`，因此不会覆盖已存在的 hooks。
- `sdd/bootstrap.py` 的 `_iter_core_files` 已排除 `config.json`、`manifest.json`、
  `reports`，并在目标已存在时保留 `context`；核心覆盖可复用这套选择逻辑。
- `merge_managed_block(existing, block)` 会把托管块放到最前并保留用户内容，已有测试覆盖。
- `install_skills(target, apply, agents=None)` 同时探测目标仓库 agent 目录与宿主环境变量，
  并按托管块哈希更新或保留入口。
- `sdd/scripts/sdd.py` 的 init 引擎负责创建 Spec/report 布局、PRD 索引、hooks 和
  `core.hooksPath`；带 `--force` 时会覆盖已有 hooks。
- `manifest_payload` / `write_manifest` 只覆盖受保护核心文件，不包含 config、reports。
- `sdd/doctor.py` 检查核心与托管块是否入 Git、三条 hooks、非空测试命令、版本一致和入口。
- 现有 issue #70 的实现已把 agent 入口安装抽到 `sdd/skills.py`，升级只需复用。
- `sdd/VERSION` 当前为 `0.14.6`；本次目标版本为 `0.14.7`。

## 最小旧版夹具

- `sdd/VERSION=0.11.2`，缺少 `sdd/doctor.py`、`sdd/skills.py`。
- AGENTS 托管块前有 45 行用户内容。
- `.githooks/` 只有 `pre-commit`、`commit-msg`。
- `sdd/config.json` 无 `commit_msg_mode`，有自定义 `project` 与 `test_commands`。
- 一个业务文件和一个 `docs/specs/**` 文件用于验证不被修改。
