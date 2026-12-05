# feat(upgrade): 为旧版本初始化的项目提供一次性升级路径

Closes #69

## Spec

- Spec：`SPEC-REQ-010`（`docs/specs/SPEC-REQ-010/spec.md`）
- 工作项：`SDD-GH-069`
- Issue：https://github.com/RyanBrainNew/sdd-kit/issues/69
- 设计：`docs/specs/SPEC-REQ-010/design.md`
- 验证：`docs/specs/SPEC-REQ-010/verification.md`

## Spec Items

- `FR-001` 版本方向判定（AC-001-1～AC-001-4）
- `FR-002` 核心与 hooks 刷新（AC-002-1～AC-002-4）
- `FR-003` 配置迁移（AC-003-1～AC-003-3）
- `FR-004` AGENTS 托管块重排（AC-004-1～AC-004-2）
- `FR-005` Agent 入口刷新（AC-005-1～AC-005-3）
- `FR-006` Dry-run 与变更范围（AC-006-1～AC-006-3）
- `FR-007` 接入自检、文档与发布一致性（AC-007-1～AC-007-3）

## Change Summary

- 新增与 `init` 并列的 `sdd upgrade`：只处理已初始化仓库，比较目标
  `sdd/VERSION` 与 CLI 版本；低版本升级、同版本幂等退出、高版本拒绝。
- `--dry-run` 按文件列出计划动作，不创建目录、不写文件；实测 `git status` 前后一致。
- 覆盖 `sdd/` 核心与 `.githooks/`（补齐 `pre-push`），通过新核心 init 刷新 hooks
  和 `core.hooksPath`，最后重建 `sdd/manifest.json`。
- 保留 `docs/specs/**`、`sdd/reports/**`、`.sdd/runtime/**`、`sdd/context/**` 与业务文件；
  `sdd/config.json` 递归只补缺失键，保留 `project`、`test_commands` 和自定义字段。
- 复用 `merge_managed_block` 把 AGENTS 托管块移到首行，保留块外用户内容。
- 复用 `install_skills` 按已有 agent 目录和宿主环境刷新 skill/命令入口，用户改过的托管块保持原样。
- 补 README、GUIDE 的升级章节（含 dry-run 与回滚建议），版本 bump 到 `0.14.7`。
- 主要代码：`sdd/bootstrap.py`、`sdd/cli.py`、`sdd/launcher.py`、`sdd/doctor.py`、
  `tests/test_upgrade.py`。

## AC Verification

| AC | 测试/证据 | 结果 |
|---|---|---|
| AC-001-1 / AC-001-2 / AC-001-3 / AC-001-4 | `UpgradeCliTest#test_upgrade_legacy_workspace`、`test_second_upgrade_is_idempotent`、`test_reject_newer_repository`、`test_reject_uninitialized_target` | PASS |
| AC-002-1 / AC-002-2 / AC-002-3 / AC-002-4 | `test_upgrade_adds_new_core_modules`、`test_upgrade_refreshes_hooks`、`test_upgrade_preserves_specs_reports_runtime`、`test_second_upgrade_is_idempotent` | PASS |
| AC-003-1 / AC-003-2 / AC-003-3 | `test_upgrade_preserves_config_user_values`、`test_upgrade_merges_nested_defaults`、`test_dry_run_changes_nothing` | PASS |
| AC-004-1 / AC-004-2 | `test_upgrade_moves_agents_block_to_top`、`test_second_upgrade_is_idempotent` | PASS |
| AC-005-1 / AC-005-2 / AC-005-3 | `test_upgrade_refreshes_existing_agent_entry`、`test_upgrade_installs_env_detected_agent`、`test_upgrade_preserves_user_modified_entry` | PASS |
| AC-006-1 / AC-006-2 / AC-006-3 | `test_dry_run_changes_nothing`、`test_upgrade_does_not_touch_business_files`、`test_upgrade_creates_prd_index_and_gitignore` | PASS |
| AC-007-1 / AC-007-2 / AC-007-3 | `test_upgraded_workspace_passes_doctor`、`UpgradeDocumentationTest#test_upgrade_documented`、`GateBoundaryTests#test_release_metadata_and_ci_contract` | PASS |

门禁结果：

- `python -m unittest discover -s tests -v`：`Ran 460 tests in 713.556s` / `OK (skipped=3)`
- `python -m sdd verify --spec SPEC-REQ-010 --json`：`SPEC-REQ-010 verify passed`
- `python -m sdd verify-core` / `verify-agent`：均通过
- `python -m sdd check --all --stage ci --check-git`：`ok=true`，全部 Spec 40/40 pass

## 0.11.2 Fixture 实测

最小夹具构造：`sdd/VERSION=0.11.2`，无 `sdd/doctor.py`、`sdd/skills.py`，AGENTS 托管块在
第 46 行，`.githooks/` 只有 `pre-commit`/`commit-msg`，config 无 `commit_msg_mode`，
另放 `app/main.py` 业务文件。升级前：

```text
VERSION=0.11.2
doctor.py=False skills.py=False
hooks=commit-msg,pre-commit
AGENTS managed block line=46
config keys=prd_mode,test_commands,exclude_dirs,prd_index,test_globs,project,require_commit_sha,spec_root,require_approver,report_root,sdd_level,require_artifact_hash,require_prd_index
business sha256=E1089236D7C8C7D95B2328863BE70A388BE2FA39323B906C4C77D4E2FACB6642
```

`sdd upgrade --dry-run`：`ok=true`，`from_version=0.11.2`，`to_version=0.14.7`，
actions 列出 `sdd/doctor.py`、`sdd/skills.py`、`.githooks/pre-push` 等计划路径；
dry-run 前后 `git status` 均为空且 `status equal=True`。

真实升级后：

```text
ok=true, from_version=0.11.2, to_version=0.14.7
verify-core=true, verify-agent=true
VERSION=0.14.7
doctor.py=True skills.py=True
hooks=commit-msg,pre-commit,pre-push
AGENTS managed block line=1
config project=mind-tree-demo test_commands=python -m unittest discover -s tests -v commit_msg_mode=strict
business sha256=E1089236D7C8C7D95B2328863BE70A388BE2FA39323B906C4C77D4E2FACB6642 unchanged=True
doctor: 9 checks, 0 error(s), 1 warning(s)
second upgrade: latest=true, actions=[]
```

升级后 `git status` 只出现 `sdd/`、`AGENTS.md`、`.githooks/`、`.gitignore` 和
`docs/prd-index.md`，业务文件未变。

## Rollback

- 升级前先提交或 stash 当前改动。
- 回滚：`git restore sdd .githooks AGENTS.md .gitignore docs/prd-index.md`；若已提交，
  revert 升级提交后重跑 `python -m sdd manifest --write`、`verify-core`、`verify-agent`
  和 `check --all --stage ci --check-git`。
