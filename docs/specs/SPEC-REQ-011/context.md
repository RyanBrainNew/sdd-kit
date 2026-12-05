# 需求上下文

- Work item: `SDD-GH-074`
- Issue: https://github.com/RyanBrainNew/sdd-kit/issues/74

## 原始需求

Issue #74：Spec 驱动的 PR 到达 `PR_READY` 后，CI 的 test job 因无法解析 merge-base
必红；同一命令在本地完整历史仓库通过。要求让 CI 具备可算 merge-base 的历史，
保持 `--check-git` 强度不变，并在工作流中注明完整历史的原因。

## 调研事实

- `.github/workflows/tests.yml` 的 test job 使用 `actions/checkout@v4`，未设置
  `fetch-depth`，默认浅克隆；check 步骤直接执行
  `python -m sdd check --all --stage ci --check-git`。
- `sdd/scripts/sdd.py` 的 `check_git()` 在 Spec 状态不是 `MERGED` 时调用
  `resolve_merge_base()`，依次尝试 `origin/main`、`main`、`master`；全部失败即返回
  `无法确定 merge-base；需要 origin/main、main 或 master 之一`。
- 当前环境原始 HEAD 与 `origin/main` 一致，均为 0.14.7 对应的 `985af50`；完整克隆下
  `origin/main` 存在，可复现本地通过。
- 仓库约束：修改受保护文件后必须升级 `sdd/VERSION` 并运行
  `python -m sdd manifest --write`；`sdd/manifest.json` 必须提交。
- PIT-0012 已记录同一问题：浅克隆下 `--check-git` 失败且非 `--json` 时输出不足，
  PR #72 的 test 3.11/3.12 均因此变红。
