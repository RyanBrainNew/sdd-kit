# SPEC-REQ-011 CI 浅克隆导致 Spec PR 在 PR_READY 必红

## Context

### SPEC-REQ-011 CI 浅克隆导致 Spec PR 在 PR_READY 必红

#### 关联与范围

- Spec ID：`SPEC-REQ-011`（`docs/specs/SPEC-REQ-011/state.json`）
- 工作项：`SDD-GH-074`（`docs/specs/SPEC-REQ-011/state.json`）
- Issue：`https://github.com/RyanBrainNew/sdd-kit/issues/74`（`docs/specs/SPEC-REQ-011/state.json`）
- In-Scope：（`docs/specs/SPEC-REQ-011/spec.md`）
- 调整 CI `test` job 的检出与 Git 历史准备，使非 `MERGED` Spec 的 PR 能解析 merge-base。（`docs/specs/SPEC-REQ-011/spec.md`）
- 在同一工作流中保留说明完整历史必要性的注释，防止该配置被后续优化移除。（`docs/specs/SPEC-REQ-011/spec.md`）
- `check --check-git` 在无法解析 merge-base 时仍失败，但错误信息补充 CI 完整历史提示。（`docs/specs/SPEC-REQ-011/spec.md`）
- 为上述行为补充测试、文档和受保护文件版本/manifest 更新。（`docs/specs/SPEC-REQ-011/spec.md`）
- Out-of-Scope：（`docs/specs/SPEC-REQ-011/spec.md`）
- 改变 merge-base 解析顺序，或新增 `SDD_BASE_REF` 等外部基准分支开关。（`docs/specs/SPEC-REQ-011/spec.md`）
- 放宽 `--check-git` 的校验强度，或允许缺少 merge-base 时静默通过。（`docs/specs/SPEC-REQ-011/spec.md`）
- 改变 `security` 与 `install.ps1 smoke` job 的检查内容。（`docs/specs/SPEC-REQ-011/spec.md`）
- 合并 PR、推送 `main`，或代替人工执行 `approve` / `merge`。（`docs/specs/SPEC-REQ-011/spec.md`）

#### Spec 文件

- `docs/specs/SPEC-REQ-011/spec.md`
- `docs/specs/SPEC-REQ-011/design.md`
- `docs/specs/SPEC-REQ-011/tasks.md`
- `docs/specs/SPEC-REQ-011/verification.md`
- `docs/specs/SPEC-REQ-011/gates.md`
- `docs/specs/SPEC-REQ-011/verification-evidence.jsonl`

#### Spec Item 列表

- AC-001-1：Given `.github/workflows/tests.yml` 的 `test` job，When 解析 checkout 配置，Then checkout 使用 `fetch-depth: 0` 并在该配置附近包含说明完整历史必要性的注释。
- AC-001-2：Given 非 `MERGED` Spec 的 PR，When CI 执行 `check --all --stage ci --check-git`，Then 能找到 `origin/main`、`main` 或 `master` 之一并完成 merge-base 审计。
- AC-002-1：Given 本地完整克隆且存在可解析基线，When 执行 `check --all --stage ci --check-git`，Then 结果与修复前一致并通过。
- AC-002-2：Given 仓库没有任何可用主干引用，When 执行 `check --check-git`，Then 仍返回包含 merge-base 错误的非零失败，不得静默通过。
- AC-002-3：Given 仅有深度为 1 的克隆且没有远端主干引用，When 执行 `check --all --stage ci --check-git`，Then 以 merge-base 错误失败；补充完整主干历史后复跑通过。
- AC-003-1：Given 仓库无法解析 merge-base，When 执行 `check --check-git`，Then 错误信息同时包含“无法确定 merge-base”和 `fetch-depth: 0` 的修复提示。
- AC-004-1：Given 本次变更修改了受保护文件，When 检查版本与 manifest，Then `sdd/VERSION` 高于 0.14.7，且 manifest 中所有受保护文件哈希与工作区一致。
- FR-001（`docs/specs/SPEC-REQ-011/spec.md`）
- FR-002（`docs/specs/SPEC-REQ-011/spec.md`）
- FR-003（`docs/specs/SPEC-REQ-011/spec.md`）
- FR-004（`docs/specs/SPEC-REQ-011/spec.md`）
- T-001 test job 检出完整历史，保留原因注释，并强化工作流契约测试（`docs/specs/SPEC-REQ-011/tasks.md`；状态 Done；Commit `d764037`）
- T-002 缺 merge-base 文案增加 CI 完整历史提示，并覆盖完整仓库、缺基线、depth-1 克隆行为（`docs/specs/SPEC-REQ-011/tasks.md`；状态 Done；Commit `100c514`）
- T-003 升版本到 0.14.8，同步版本引用、文档并重生成 manifest（`docs/specs/SPEC-REQ-011/tasks.md`；状态 Done；Commit `9c6912a`）

## Implementation

### 变更说明

- 信息不足：`docs/specs/SPEC-REQ-011/design.md` 缺少对应章节。

#### 关键决策

- 信息不足：`docs/specs/SPEC-REQ-011/design.md` 缺少对应章节。

#### 非目标与限制

- 改变 merge-base 解析顺序，或新增 `SDD_BASE_REF` 等外部基准分支开关。（`docs/specs/SPEC-REQ-011/spec.md`）
- 放宽 `--check-git` 的校验强度，或允许缺少 merge-base 时静默通过。（`docs/specs/SPEC-REQ-011/spec.md`）
- 改变 `security` 与 `install.ps1 smoke` job 的检查内容。（`docs/specs/SPEC-REQ-011/spec.md`）
- 合并 PR、推送 `main`，或代替人工执行 `approve` / `merge`。（`docs/specs/SPEC-REQ-011/spec.md`）

#### 风险与回滚

- 风险/依赖 / 影响 / 缓解措施 / 负责人（`docs/specs/SPEC-REQ-011/design.md`）
- `fetch-depth: 0` 后 PR 检出仍无 `origin/main` / check 仍无法解析 merge-base / 在 PR 的 test job 日志中核对 `git rev-parse origin/main`；若缺失，在 check 步骤前显式 fetch 并建立 `refs/remotes/origin/main` / sdd-kit 平台维护者（`docs/specs/SPEC-REQ-011/design.md`）
- 完整历史增加检出耗时 / test job 变慢 / 仅 `test` job 需要完整历史；接受该成本，security 与 install smoke 保持默认检出 / sdd-kit 平台维护者（`docs/specs/SPEC-REQ-011/design.md`）
- 错误文案变更破坏既有断言 / 单测或下游日志匹配失败 / 保留“无法确定 merge-base”原句，只追加提示；同步更新测试 / sdd-kit 平台维护者（`docs/specs/SPEC-REQ-011/design.md`）
- 版本与 manifest 不同步 / CI 契约测试失败 / 所有代码修改完成后再升版本并执行 `sdd manifest --write`，提交前检查 diff / sdd-kit 平台维护者（`docs/specs/SPEC-REQ-011/design.md`）
- 主干在实现期间前进 / 分支落后，CI 结果不代表最新主干 / 推送前 fetch 并 rebase 到最新 `origin/main`，重跑全量门禁 / sdd-kit 平台维护者（`docs/specs/SPEC-REQ-011/design.md`）
- 回滚条件：完整历史检出导致 CI 异常变慢或 checkout 失败，或诊断文案引起契约不兼容。（`docs/specs/SPEC-REQ-011/design.md`）
- 回滚步骤：revert 本 PR 的提交；若保留版本提交，则恢复 `sdd/scripts/sdd.py` 文案后（`docs/specs/SPEC-REQ-011/design.md`）
- 重新执行 `python -m sdd manifest --write`；必要时移除 checkout 的 `fetch-depth` 配置。（`docs/specs/SPEC-REQ-011/design.md`）
- 数据回滚：不涉及持久化数据；测试与 Spec 工件随 Git 恢复。（`docs/specs/SPEC-REQ-011/design.md`）

## Testing

### SPEC-REQ-011 执行证据

- 以下命令来自 `docs/specs/SPEC-REQ-011/verification-evidence.jsonl`（run_id：`20261205T202915101372-29592`，最近一次验证运行）。

| 命令 | 退出码 | 耗时(ms) | 完成时间 |
| --- | ---: | ---: | --- |
| `python -m unittest discover -s tests -v` | 0 | 794729 | 2026-12-05T20:42:29+08:00 |

#### 测试定位

- AC-001-1：`tests/test_dashboard.py::DashboardDataTests.test_json_groups_and_summary_match_existing_sources`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_governance.py::ApprovalBindingTests.test_approve_records_digest_and_gate_report`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_runner_contract.py::ContractDocumentTests.test_contract_has_required_phases`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_sdd.py::GateRegistryTests.test_registry_covers_all_gates`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_sdd.py::WorkflowProfileTests.test_valid_v2_profile`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_sdd.py::ArtifactHashTests.test_text_hash_is_line_ending_stable`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_site.py::SiteStructureTests.test_hero_contract`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_standard_conformance.py::StandardConformanceTests.test_all_entries_present`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_standard_conformance.py::StandardConformanceTests.test_status_values_allowed`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_trace.py::CommitAuditTests.test_early_bad_commit_is_found`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_upgrade_workflow.py::UpgradeWorkflowTests.test_upgrade_same_preset_version`（测试代码包含该 AC 标记）
- AC-001-1：`tests/test_view.py::ViewRenderTests.test_view_contains_all_sections`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_dashboard.py::DashboardDataTests.test_empty_terminal_is_clear_and_has_no_ansi`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_governance.py::ApprovalBindingTests.test_spec_change_blocks_until_reapprove`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_runner_contract.py::ContractDocumentTests.test_contract_maps_each_phase_to_cli`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_sdd.py::GateRegistryTests.test_invalid_registry_metadata_rejected`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_sdd.py::WorkflowProfileTests.test_unknown_fields_report_paths`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_sdd.py::ArtifactHashTests.test_check_ignores_line_ending_only_change`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_site.py::SiteStructureTests.test_required_sections`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_standard_conformance.py::StandardConformanceTests.test_all_entries_present`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_standard_conformance.py::StandardConformanceTests.test_status_values_allowed`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_trace.py::CommitAuditTests.test_early_bad_commit_is_found`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_upgrade_workflow.py::UpgradeWorkflowTests.test_reject_same_version`（测试代码包含该 AC 标记）
- AC-001-2：`tests/test_view.py::ViewRenderTests.test_view_default_output_path`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_dashboard.py::DashboardDataTests.test_corrupt_spec_is_skipped_with_warning`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_governance.py::ImpactTests.test_impact_lists_links_and_paths`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_runner_contract.py::ContractDocumentTests.test_contract_covers_result_states`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_sdd.py::GateClassificationTests.test_required_failure_blocks`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_sdd.py::FeatTraceTests.test_feat_metadata_must_match_index`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_sdd.py::WorkflowStageTests.test_skip_design_stage`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_sdd.py::ArtifactHashTests.test_check_accepts_legacy_crlf_hash`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_site.py::SiteInteractionTests.test_clipboard_feedback`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_trace.py::CommitAuditTests.test_early_bad_commit_is_found`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_upgrade_workflow.py::UpgradeAuditTests.test_upgrade_history_fields`（测试代码包含该 AC 标记）
- AC-002-1：`tests/test_view.py::ViewReadOnlyTests.test_view_does_not_change_audit_files`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_dashboard.py::DashboardDataTests.test_dashboard_does_not_import_state_machine_rules`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_governance.py::ImpactTests.test_impact_reports_missing_links`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_runner_contract.py::ContractDocumentTests.test_contract_forbids_human_actions`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_sdd.py::GateClassificationTests.test_advisory_failure_warns`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_sdd.py::FeatTraceTests.test_feat_metadata_must_match_index`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_sdd.py::WorkflowStageTests.test_gate_or_checkpoint_conflict_rejected`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_sdd.py::ArtifactHashTests.test_check_rejects_content_change_with_legacy_hash`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_site.py::SiteInteractionTests.test_no_js_content`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_trace.py::CommitAuditTests.test_docs_commit_with_task_id_blocks`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_trace.py::CommitAuditTests.test_missing_merge_base_reports_error`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_upgrade_workflow.py::UpgradeAuditTests.test_upgrade_keeps_artifacts`（测试代码包含该 AC 标记）
- AC-002-2：`tests/test_view.py::ViewTimelineTests.test_view_shows_rewind_event`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_ac_markers.py::AcMarkerTests.test_unknown_marker_fails`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_governance.py::ImpactTests.test_approval_required_combinations`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_runner_contract.py::ContractDocumentTests.test_contract_assigns_runtime_to_runner`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_sdd.py::GateClassificationTests.test_redline_cannot_be_waived`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_sdd.py::FeatTraceTests.test_duplicate_feat_is_blocked`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_sdd.py::WorkflowStageTests.test_invalid_stage_order_rejected`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_sdd.py::ArtifactHashTests.test_new_gate_hash_uses_lf`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_site.py::SiteStructureTests.test_accessibility_hooks`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_site.py::SiteInteractionTests.test_aria_hooks`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_trace.py::CommitAuditTests.test_clone_without_origin_main_recovers_after_fetch`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_upgrade_workflow.py::UpgradeAuditTests.test_failed_upgrade_keeps_snapshot`（测试代码包含该 AC 标记）
- AC-002-3：`tests/test_view.py::ViewBoundaryTests.test_view_does_not_import_state_machine_rules`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_ci_contract.py::CiWorkflowTests.test_ci_workflow_runs_sdd_checks`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_dashboard.py::DashboardHtmlTests.test_html_is_offline_escaped_and_detail_links_exist`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_governance.py::ChangeSetTests.test_change_writes_required_fields`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_runner_contract.py::EntryPointTests.test_readme_links_runner_contract`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_sdd.py::GateWaiverTests.test_waive_records_scope_and_approver`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_sdd.py::CheckRegistryTests.test_gate_reports_include_stable_ids`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_sdd.py::WorkflowRuntimeTests.test_gate_checks_filter_advisory`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_site.py::ReadmeTests.test_header`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_trace.py::CommitAuditTests.test_missing_merge_base_reports_error`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_trace.py::TraceTests.test_trace_by_test_ac_and_commit`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_trace.py::TraceTests.test_trace_warns_when_falling_back_to_legacy_literal`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_trace.py::TraceTests.test_trace_prefers_decorator_marker`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_upgrade_workflow.py::UpgradeGateTests.test_upgrade_records_pending_gates`（测试代码包含该 AC 标记）
- AC-003-1：`tests/test_view.py::ViewBoundaryTests.test_view_rejects_missing_spec_and_bad_out`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_cli.py::WorkflowCliTests.test_workflow_validate_json`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_dashboard.py::DashboardReadOnlyTests.test_dashboard_does_not_change_audit_artifacts`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_governance.py::GovernanceBoundaryTests.test_reapprove_is_cli_only_human_action`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_sdd.py::GateInboxMetricsTests.test_inbox_surfaces_gate_warnings`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_sdd.py::ContextBundleTests.test_task_step_returns_all_fields`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_site.py::GuideTests.test_all_sections`（测试代码包含该 AC 标记）
- AC-004-1：`tests/test_upgrade_workflow.py::UpgradeBoundaryTests.test_mcp_does_not_expose_upgrade`（测试代码包含该 AC 标记）

## How to Verify

### 前置条件与复现命令

- 工作目录：`C:/Users/Administrator.SC-202402081735/orca/workspaces/sdd-kit/sevengill`（`docs/specs/SPEC-REQ-011/verification-evidence.jsonl`）

```powershell
python -m unittest discover -s tests -v
```

- 预期：上述命令退出码为 `0`（`docs/specs/SPEC-REQ-011/verification-evidence.jsonl` 已记录）。

#### AC 验证清单

| AC | Spec 定义 | Task | 测试定位 | 验证结果/证据 |
| --- | --- | --- | --- | --- |
| AC-001-1 | Given `.github/workflows/tests.yml` 的 `test` job，When 解析 checkout 配置，Then checkout 使用 `fetch-depth: 0` 并在该配置附近包含说明完整历史必要性的注释。 | T-001（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_dashboard.py::DashboardDataTests.test_json_groups_and_summary_match_existing_sources`<br>`tests/test_governance.py::ApprovalBindingTests.test_approve_records_digest_and_gate_report`<br>`tests/test_runner_contract.py::ContractDocumentTests.test_contract_has_required_phases`<br>`tests/test_sdd.py::GateRegistryTests.test_registry_covers_all_gates`<br>`tests/test_sdd.py::WorkflowProfileTests.test_valid_v2_profile`<br>`tests/test_sdd.py::ArtifactHashTests.test_text_hash_is_line_ending_stable`<br>`tests/test_site.py::SiteStructureTests.test_hero_contract`<br>`tests/test_standard_conformance.py::StandardConformanceTests.test_all_entries_present`<br>`tests/test_standard_conformance.py::StandardConformanceTests.test_status_values_allowed`<br>`tests/test_trace.py::CommitAuditTests.test_early_bad_commit_is_found`<br>`tests/test_upgrade_workflow.py::UpgradeWorkflowTests.test_upgrade_same_preset_version`<br>`tests/test_view.py::ViewRenderTests.test_view_contains_all_sections` | 通过（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：`CiWorkflowTests#test_ci_workflow_runs_sdd_checks` 检查 `fetch-depth: 0` 与注释 |
| AC-001-2 | Given 非 `MERGED` Spec 的 PR，When CI 执行 `check --all --stage ci --check-git`，Then 能找到 `origin/main`、`main` 或 `master` 之一并完成 merge-base 审计。 | T-001（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_dashboard.py::DashboardDataTests.test_empty_terminal_is_clear_and_has_no_ansi`<br>`tests/test_governance.py::ApprovalBindingTests.test_spec_change_blocks_until_reapprove`<br>`tests/test_runner_contract.py::ContractDocumentTests.test_contract_maps_each_phase_to_cli`<br>`tests/test_sdd.py::GateRegistryTests.test_invalid_registry_metadata_rejected`<br>`tests/test_sdd.py::WorkflowProfileTests.test_unknown_fields_report_paths`<br>`tests/test_sdd.py::ArtifactHashTests.test_check_ignores_line_ending_only_change`<br>`tests/test_site.py::SiteStructureTests.test_required_sections`<br>`tests/test_standard_conformance.py::StandardConformanceTests.test_all_entries_present`<br>`tests/test_standard_conformance.py::StandardConformanceTests.test_status_values_allowed`<br>`tests/test_trace.py::CommitAuditTests.test_early_bad_commit_is_found`<br>`tests/test_upgrade_workflow.py::UpgradeWorkflowTests.test_reject_same_version`<br>`tests/test_view.py::ViewRenderTests.test_view_default_output_path` | 本地通过；PR CI 待验证（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：工作流契约测试；PR CI test 3.11/3.12 |
| AC-002-1 | Given 本地完整克隆且存在可解析基线，When 执行 `check --all --stage ci --check-git`，Then 结果与修复前一致并通过。 | T-002（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_dashboard.py::DashboardDataTests.test_corrupt_spec_is_skipped_with_warning`<br>`tests/test_governance.py::ImpactTests.test_impact_lists_links_and_paths`<br>`tests/test_runner_contract.py::ContractDocumentTests.test_contract_covers_result_states`<br>`tests/test_sdd.py::GateClassificationTests.test_required_failure_blocks`<br>`tests/test_sdd.py::FeatTraceTests.test_feat_metadata_must_match_index`<br>`tests/test_sdd.py::WorkflowStageTests.test_skip_design_stage`<br>`tests/test_sdd.py::ArtifactHashTests.test_check_accepts_legacy_crlf_hash`<br>`tests/test_site.py::SiteInteractionTests.test_clipboard_feedback`<br>`tests/test_trace.py::CommitAuditTests.test_early_bad_commit_is_found`<br>`tests/test_upgrade_workflow.py::UpgradeAuditTests.test_upgrade_history_fields`<br>`tests/test_view.py::ViewReadOnlyTests.test_view_does_not_change_audit_files` | 通过（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：`CommitAuditTests#test_merge_commit_is_skipped` 与全量测试 |
| AC-002-2 | Given 仓库没有任何可用主干引用，When 执行 `check --check-git`，Then 仍返回包含 merge-base 错误的非零失败，不得静默通过。 | T-002（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_dashboard.py::DashboardDataTests.test_dashboard_does_not_import_state_machine_rules`<br>`tests/test_governance.py::ImpactTests.test_impact_reports_missing_links`<br>`tests/test_runner_contract.py::ContractDocumentTests.test_contract_forbids_human_actions`<br>`tests/test_sdd.py::GateClassificationTests.test_advisory_failure_warns`<br>`tests/test_sdd.py::FeatTraceTests.test_feat_metadata_must_match_index`<br>`tests/test_sdd.py::WorkflowStageTests.test_gate_or_checkpoint_conflict_rejected`<br>`tests/test_sdd.py::ArtifactHashTests.test_check_rejects_content_change_with_legacy_hash`<br>`tests/test_site.py::SiteInteractionTests.test_no_js_content`<br>`tests/test_trace.py::CommitAuditTests.test_docs_commit_with_task_id_blocks`<br>`tests/test_trace.py::CommitAuditTests.test_missing_merge_base_reports_error`<br>`tests/test_upgrade_workflow.py::UpgradeAuditTests.test_upgrade_keeps_artifacts`<br>`tests/test_view.py::ViewTimelineTests.test_view_shows_rewind_event` | 通过（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：`CommitAuditTests#test_missing_merge_base_reports_error` |
| AC-002-3 | Given 仅有深度为 1 的克隆且没有远端主干引用，When 执行 `check --all --stage ci --check-git`，Then 以 merge-base 错误失败；补充完整主干历史后复跑通过。 | T-002（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_ac_markers.py::AcMarkerTests.test_unknown_marker_fails`<br>`tests/test_governance.py::ImpactTests.test_approval_required_combinations`<br>`tests/test_runner_contract.py::ContractDocumentTests.test_contract_assigns_runtime_to_runner`<br>`tests/test_sdd.py::GateClassificationTests.test_redline_cannot_be_waived`<br>`tests/test_sdd.py::FeatTraceTests.test_duplicate_feat_is_blocked`<br>`tests/test_sdd.py::WorkflowStageTests.test_invalid_stage_order_rejected`<br>`tests/test_sdd.py::ArtifactHashTests.test_new_gate_hash_uses_lf`<br>`tests/test_site.py::SiteStructureTests.test_accessibility_hooks`<br>`tests/test_site.py::SiteInteractionTests.test_aria_hooks`<br>`tests/test_trace.py::CommitAuditTests.test_clone_without_origin_main_recovers_after_fetch`<br>`tests/test_upgrade_workflow.py::UpgradeAuditTests.test_failed_upgrade_keeps_snapshot`<br>`tests/test_view.py::ViewBoundaryTests.test_view_does_not_import_state_machine_rules` | 通过（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：`CommitAuditTests#test_clone_without_origin_main_recovers_after_fetch` |
| AC-003-1 | Given 仓库无法解析 merge-base，When 执行 `check --check-git`，Then 错误信息同时包含“无法确定 merge-base”和 `fetch-depth: 0` 的修复提示。 | T-002（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_ci_contract.py::CiWorkflowTests.test_ci_workflow_runs_sdd_checks`<br>`tests/test_dashboard.py::DashboardHtmlTests.test_html_is_offline_escaped_and_detail_links_exist`<br>`tests/test_governance.py::ChangeSetTests.test_change_writes_required_fields`<br>`tests/test_runner_contract.py::EntryPointTests.test_readme_links_runner_contract`<br>`tests/test_sdd.py::GateWaiverTests.test_waive_records_scope_and_approver`<br>`tests/test_sdd.py::CheckRegistryTests.test_gate_reports_include_stable_ids`<br>`tests/test_sdd.py::WorkflowRuntimeTests.test_gate_checks_filter_advisory`<br>`tests/test_site.py::ReadmeTests.test_header`<br>`tests/test_trace.py::CommitAuditTests.test_missing_merge_base_reports_error`<br>`tests/test_trace.py::TraceTests.test_trace_by_test_ac_and_commit`<br>`tests/test_trace.py::TraceTests.test_trace_warns_when_falling_back_to_legacy_literal`<br>`tests/test_trace.py::TraceTests.test_trace_prefers_decorator_marker`<br>`tests/test_upgrade_workflow.py::UpgradeGateTests.test_upgrade_records_pending_gates`<br>`tests/test_view.py::ViewBoundaryTests.test_view_rejects_missing_spec_and_bad_out` | 通过（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：`CommitAuditTests#test_missing_merge_base_reports_error` 断言 `fetch-depth: 0` |
| AC-004-1 | Given 本次变更修改了受保护文件，When 检查版本与 manifest，Then `sdd/VERSION` 高于 0.14.7，且 manifest 中所有受保护文件哈希与工作区一致。 | T-003（`docs/specs/SPEC-REQ-011/tasks.md`） | `tests/test_cli.py::WorkflowCliTests.test_workflow_validate_json`<br>`tests/test_dashboard.py::DashboardReadOnlyTests.test_dashboard_does_not_change_audit_artifacts`<br>`tests/test_governance.py::GovernanceBoundaryTests.test_reapprove_is_cli_only_human_action`<br>`tests/test_sdd.py::GateInboxMetricsTests.test_inbox_surfaces_gate_warnings`<br>`tests/test_sdd.py::ContextBundleTests.test_task_step_returns_all_fields`<br>`tests/test_site.py::GuideTests.test_all_sections`<br>`tests/test_upgrade_workflow.py::UpgradeBoundaryTests.test_mcp_does_not_expose_upgrade` | 通过（`docs/specs/SPEC-REQ-011/verification.md` 声明）；证据：`GateBoundaryTests#test_release_metadata_and_ci_contract`、`verify-core` |

#### 证据文件

- `docs/specs/SPEC-REQ-011/verification.md`
- `docs/specs/SPEC-REQ-011/verification-evidence.jsonl`
- `docs/specs/SPEC-REQ-011/gates.md`
- `sdd/reports/SPEC-REQ-011/gate0-report.md`
- `sdd/reports/SPEC-REQ-011/gate1-report.md`
- `sdd/reports/SPEC-REQ-011/gate2-report.md`
- `sdd/reports/SPEC-REQ-011/gate3-report.md`
- `sdd/reports/SPEC-REQ-011/gate4-report.md`
- `sdd/reports/SPEC-REQ-011/gate5-report.md`
