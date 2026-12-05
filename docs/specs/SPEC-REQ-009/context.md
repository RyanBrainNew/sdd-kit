# 需求上下文

- Work item: `SDD-GH-070`
- Issue: https://github.com/RyanBrainNew/sdd-kit/issues/70

## 原始需求

没有 agent 目录的仓库（例如只有 `app/package.json`、没有 `.claude/.agents/.codex/.cursor`）
执行 `sdd init` 后，测试命令可以探测成功，但不会安装任何 `/sdd` 入口。Codex 用户通常
没有 `.codex/` 目录，因此需要允许显式指定 agent，并在没有检测结果时明确提示。

## 调研事实

- `sdd/skills.py` 的 `AGENT_TARGETS` 定义四种 agent 目录：`.claude`、`.agents`、
  `.codex`、`.cursor`，每种对应一个 skill 文件和一个命令入口。
- `detect_agents(target)` 只返回目标仓库中已经存在的 agent 目录。
- `install_skills(target, apply)` 只为 `detect_agents` 返回的目录写文件；当前没有
  显式 agent 参数，也没有“未检测到”提示。
- `sdd/bootstrap.py` 的 `add_init_arguments` 统一注册 `sdd init` 参数；
  `init_repository` 在 `--no-skill` 之外无条件调用 `install_skills`。
- `sdd/cli.py` 的 `main` 统一输出 init payload，退出码由 `payload["ok"]` 决定。
- `merge_managed_file` 按托管块哈希判断：块未改动则原地更新；块被用户改动则保留；
  无托管标记的文件视为用户文件，不覆盖。
- 现有测试 `tests/test_init.py` 已覆盖检测安装、幂等、用户编辑保留和 `--no-skill`。
- `sdd/VERSION` 当前为 `0.14.5`；`sdd/manifest.json` 由 `python -m sdd manifest --write`
  重新生成。
