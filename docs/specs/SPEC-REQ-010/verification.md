# 为旧版本初始化的项目提供一次性升级路径验证报告

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-010 |
| 工作项 ID | SDD-GH-069 |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T08:42:48+08:00 |
| 验证时间 | 2026-12-05T17:44:24+08:00 |

## 2. 命令

- Command: `python -m unittest discover -s tests -v`
  - CWD: `C:/Users/Administrator.SC-202402081735/orca/workspaces/sdd-kit/horseshoe`
  - Exit: `0`
  - Result: `Ran 460 tests in 713.556s` / `OK (skipped=3)`
- Command: `python -m sdd verify --spec SPEC-REQ-010 --json`
  - CWD: same
  - Exit: `0`
  - Result: `[sdd] run: python -m unittest discover -s tests -v`；`[sdd] SPEC-REQ-010 verify passed`
- Command: `python -m sdd verify-core` / `python -m sdd verify-agent`
  - Exit: `0`
  - Result: both passed
- Command: `python -m sdd manifest --write`
  - Exit: `0`
  - Result: `wrote sdd/manifest.json (version 0.14.7, 67 files)`
- Command: 0.11.2 fixture `sdd upgrade --dry-run`, `sdd upgrade`, `sdd doctor`, second `sdd upgrade`
  - Exit: `0` (doctor `errors=0, warnings=1`)
  - Result: dry-run `git status` unchanged; upgrade `0.11.2 -> 0.14.7`; second run `latest=true, actions=[]`; business file sha256 unchanged

- Evidence recorded: Command: python -m unittest discover -s tests -v

### Command: python -m unittest discover -s tests -v

- At: 2026-12-05T17:44:24+08:00

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\horseshoe`
- Exit: `0`

- Head: `bec7e43b70fc`
- Plan-Hash: `sha256:edbdb3f03823668b4f5c411876e84c47d1be0fc5cc15e73c6c9a52e2c735b25f`
- At: `2026-12-05T17:44:24+08:00`

- Timed out: `false`

```text
[master (root-commit) 4d3669c] init
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpqafx9aic (project demo-service)
[sdd] install-core: sdd (87 files)
[sdd] write-config: sdd/config.json
[sdd] sync-agent: AGENTS.md
[sdd] install-skill: .codex/skills/sdd/SKILL.md
[sdd] install-command: .codex/prompts/sdd.md
[sdd] update-gitignore: .gitignore
[sdd] create-layout: docs
[sdd] create-layout: docs/specs
[sdd] create-layout: sdd/reports
[sdd] create-prd-index: docs/prd-index.md
[sdd] write-manifest: sdd/manifest.json
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpeogy_ll5 (project demo-service)
[sdd] install-core: sdd (87 files)
[sdd] write-config: sdd/config.json
[sdd] sync-agent: AGENTS.md
[sdd] install-skill: .codex/skills/sdd/SKILL.md
[sdd] install-command: .codex/prompts/sdd.md
[sdd] update-gitignore: .gitignore
[sdd] create-layout: docs
[sdd] create-layout: docs/specs
[sdd] create-layout: sdd/reports
[sdd] create-prd-index: docs/prd-index.md
[sdd] write-manifest: sdd/manifest.json
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpeogy_ll5 (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpyc96mvrs\order-api (project order-api)
[sdd] install-core: sdd (87 files)
[sdd] write-config: sdd/config.json
[sdd] sync-agent: AGENTS.md
[sdd] install-skill: .codex/skills/sdd/SKILL.md
[sdd] install-command: .codex/prompts/sdd.md
[sdd] update-gitignore: .gitignore
[sdd] create-layout: docs
[sdd] create-layout: docs/specs
[sdd] create-layout: sdd/reports
[sdd] create-prd-index: docs/prd-index.md
[sdd] write-manifest: sdd/manifest.json
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpnju6opjp (project demo-service)
[sdd] install-core: sdd (87 files)
[sdd] write-config: sdd/config.json
[sdd] sync-agent: AGENTS.md
[sdd] install-skill: .codex/skills/sdd/SKILL.md
[sdd] install-command: .codex/prompts/sdd.md
[sdd] update-gitignore: .gitignore
[sdd] create-layout: docs
[sdd] create-layout: docs/specs
[sdd] create-layout: sdd/reports
[sdd] create-prd-index: docs/prd-index.md
[sdd] write-manifest: sdd/manifest.json
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp7rqt377x (project custom-id)
[sdd] install-core: sdd (87 files)
[sdd] write-config: sdd/config.json
[sdd] sync-agent: AGENTS.md
[sdd] install-skill: .codex/skills/sdd/SKILL.md
[sdd] install-command: .codex/prompts/sdd.md
[sdd] update-gitignore: .gitignore
[sdd] create-layout: docs
[sdd] create-layout: docs/specs
[sdd] create-layout: sdd/reports
[sdd] create-prd-index: docs/prd-index.md
[sdd] write-manifest: sdd/manifest.json
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp7rqt377x (project custom-id)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp3lgb9gtj (project demo-service)
[sdd] install-core: sdd (87 files)
[sdd] write-config: sdd/config.json
[sdd] sync-agent: AGENTS.md
[sdd] install-skill: .codex/skills/sdd/SKILL.md
[sdd] install-command: .codex/prompts/sdd.md
[sdd] update-gitignore: .gitignore
[sdd] create-layout: docs
[sdd] create-layout: docs/specs
[sdd] create-layout: sdd/reports
[sdd] create-prd-index: docs/prd-index.md
[sdd] write-manifest: sdd/manifest.json
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp3lgb9gtj (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: test commands: make test (override with --test-command)
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
test_ast_scan_reads_markers_without_import (test_ac_markers.AcMarkerTests.test_ast_scan_reads_markers_without_import) ... ok
test_decorator_is_a_runtime_noop (test_ac_markers.AcMarkerTests.test_decorator_is_a_runtime_noop) ... ok
test_kit_tests_have_no_legacy_ac_literals (test_ac_markers.AcMarkerTests.test_kit_tests_have_no_legacy_ac_literals) ... ok
test_legacy_literal_still_covers_but_warns (test_ac_markers.AcMarkerTests.test_legacy_literal_still_covers_but_warns) ... ok
test_many_to_many_markers_pass (test_ac_markers.AcMarkerTests.test_many_to_many_markers_pass) ... ok
test_marker_takes_precedence_over_legacy_literal (test_ac_markers.AcMarkerTests.test_marker_takes_precedence_over_legacy_literal) ... ok
test_missing_ac_coverage_fails_and_lists_ac (test_ac_markers.AcMarkerTests.test_missing_ac_coverage_fails_and_lists_ac) ... ok
test_plain_string_content_is_not_a_legacy_tag (test_ac_markers.AcMarkerTests.test_plain_string_content_is_not_a_legacy_tag) ... ok
test_unknown_marker_fails (test_ac_markers.AcMarkerTests.test_unknown_marker_fails) ... ok
test_creates_agents_with_managed_block (test_agents.AgentsBlockTest.test_creates_agents_with_managed_block) ... ok
test_managed_block_starts_with_executable_rule (test_agents.AgentsBlockTest.test_managed_block_starts_with_executable_rule) ... ok
test_moves_existing_block_from_tail_to_top (test_agents.AgentsBlockTest.test_moves_existing_block_from_tail_to_top) ... ok
test_preserves_existing_rules_and_replaces_only_block (test_agents.AgentsBlockTest.test_preserves_existing_rules_and_replaces_only_block) ... ok
test_sync_is_idempotent (test_agents.AgentsBlockTest.test_sync_is_idempotent) ... ok
test_verify_detects_missing_or_tampered_block (test_agents.AgentsBlockTest.test_verify_detects_missing_or_tampered_block) ... ok
test_bootstrap_installs_core_and_local_mcp (test_bootstrap.BootstrapTest.test_bootstrap_installs_core_and_local_mcp) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
ok
test_bootstrap_is_idempotent_for_agents_block_and_manifest (test_bootstrap.BootstrapTest.test_bootstrap_is_idempotent_for_agents_block_and_manifest) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
[sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
ok
test_defaults_target_to_cwd_and_project_to_folder_name (test_bootstrap.BootstrapTest.test_defaults_target_to_cwd_and_project_to_folder_name) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
ok
test_existing_agents_keeps_project_rules_and_merges_managed_block (test_bootstrap.BootstrapTest.test_existing_agents_keeps_project_rules_and_merges_managed_block) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
ok
test_force_keeps_project_id_when_not_passed (test_bootstrap.BootstrapTest.test_force_keeps_project_id_when_not_passed) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
[sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
ok
test_force_preserves_existing_test_commands (test_bootstrap.BootstrapTest.test_force_preserves_existing_test_commands) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
[sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
ok
test_refuses_to_bootstrap_the_kit_source_repository (test_bootstrap.BootstrapTest.test_refuses_to_bootstrap_the_kit_source_repository) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
[sdd] target is inside the sdd-kit source repository; run sdd init from the project directory or pass a project path
[sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
[sdd] target is inside the sdd-kit source repository; run sdd init from the project directory or pass a project path
ok
test_ci_workflow_runs_sdd_checks (test_ci_contract.CiWorkflowTests.test_ci_workflow_runs_sdd_checks) ... ok
test_approve_is_rejected_without_human_flag (test_cli.CliTest.test_approve_is_rejected_without_human_flag) ... ok
test_branch_name_is_used_when_session_pointer_is_missing (test_cli.CliTest.test_branch_name_is_used_when_session_pointer_is_missing) ... ok
test_check_all_with_no_specs_is_ok (test_cli.CliTest.test_check_all_with_no_specs_is_ok) ... ok
test_events_are_append_only_and_board_marks_current_session (test_cli.CliTest.test_events_are_append_only_and_board_marks_current_session) ... ok
test_full_cli_loop_reaches_pr_ready (test_cli.CliTest.test_full_cli_loop_reaches_pr_ready) ... ok
test_start_work_accepts_workflow (test_cli.CliTest.test_start_work_accepts_workflow) ... ok
test_start_work_binds_session_and_resume_restores_it (test_cli.CliTest.test_start_work_binds_session_and_resume_restores_it) ... ok
test_start_work_rejects_unknown_workflow_and_lists_presets (test_cli.CliTest.test_start_work_rejects_unknown_workflow_and_lists_presets) ... ok
test_submit_wrong_stage_is_rejected (test_cli.CliTest.test_submit_wrong_stage_is_rejected) ... ok
test_two_sessions_keep_independent_current_specs (test_cli.CliTest.test_two_sessions_keep_independent_current_specs) ... ok
test_verify_command_is_exposed (test_cli.CliTest.test_verify_command_is_exposed) ... ok
test_verify_core_and_agent_detect_tampering (test_cli.CliTest.test_verify_core_and_agent_detect_tampering) ... ok
test_workflow_validate_errors (test_cli.WorkflowCliTests.test_workflow_validate_errors) ... ok
test_workflow_validate_json (test_cli.WorkflowCliTests.test_workflow_validate_json) ... ok
test_corrupt_spec_is_skipped_with_warning (test_dashboard.DashboardDataTests.test_corrupt_spec_is_skipped_with_warning) ... ok
test_dashboard_does_not_import_state_machine_rules (test_dashboard.DashboardDataTests.test_dashboard_does_not_import_state_machine_rules) ... ok
test_empty_terminal_is_clear_and_has_no_ansi (test_dashboard.DashboardDataTests.test_empty_terminal_is_clear_and_has_no_ansi) ... ok
test_json_groups_and_summary_match_existing_sources (test_dashboard.DashboardDataTests.test_json_groups_and_summary_match_existing_sources) ... ok
test_since_is_forwarded_to_metrics (test_dashboard.DashboardDataTests.test_since_is_forwarded_to_metrics) ... ok
test_bad_output_paths_and_json_conflict (test_dashboard.DashboardHtmlTests.test_bad_output_paths_and_json_conflict) ... ok
test_custom_out_places_details_in_sibling_view (test_dashboard.DashboardHtmlTests.test_custom_out_places_details_in_sibling_view) ... ok
test_html_is_offline_escaped_and_detail_links_exist (test_dashboard.DashboardHtmlTests.test_html_is_offline_escaped_and_detail_links_exist) ... ok
test_out_no_detail_and_open (test_dashboard.DashboardHtmlTests.test_out_no_detail_and_open) ... ok
test_dashboard_does_not_change_audit_artifacts (test_dashboard.DashboardReadOnlyTests.test_dashboard_does_not_change_audit_artifacts) ... ok
test_dashboard_release_metadata_and_docs (test_dashboard.DashboardReleaseMetadataTests.test_dashboard_release_metadata_and_docs) ... ok
test_empty_test_commands_is_an_error (test_doctor.DoctorTest.test_empty_test_commands_is_an_error) ... ok
test_healthy_workspace_passes (test_doctor.DoctorTest.test_healthy_workspace_passes) ... ok
test_managed_block_must_exist_in_head (test_doctor.DoctorTest.test_managed_block_must_exist_in_head) ... ok
test_missing_hook_log_warns_without_failing (test_doctor.DoctorTest.test_missing_hook_log_warns_without_failing) ... ok
test_missing_hooks_directory_is_an_error (test_doctor.DoctorTest.test_missing_hooks_directory_is_an_error) ... ok
test_missing_pre_push_is_an_error (test_doctor.DoctorTest.test_missing_pre_push_is_an_error) ... ok
test_project_fallback_warns_without_failing (test_doctor.DoctorTest.test_project_fallback_warns_without_failing) ... ok
test_suspicious_project_label_warns (test_doctor.DoctorTest.test_suspicious_project_label_warns) ... ok
test_untracked_core_is_an_error (test_doctor.DoctorTest.test_untracked_core_is_an_error) ... ok
test_version_mismatch_is_an_error (test_doctor.DoctorTest.test_version_mismatch_is_an_error) ... ok
test_context_bundle_schema (test_evolution.ContextBundleTests.test_context_bundle_schema) ... ok
test_context_empty_and_readonly (test_evolution.ContextBundleTests.test_context_empty_and_readonly) ... ok
test_context_patterns (test_evolution.ContextBundleTests.test_context_patterns)
适用 Fix Pattern 自动带入，未验证模式只作参考。 ... ok
test_context_scope_guard (test_evolution.ContextBundleTests.test_context_scope_guard)
超出允许范围时必须停止并扩大范围。 ... ok
test_agent_loop_and_version (test_evolution.DocsReleaseTests.test_agent_loop_and_version)
版本、manifest、全量验收与单动作协议。 ... ok
test_standard_and_core_advantage_docs (test_evolution.DocsReleaseTests.test_standard_and_core_advantage_docs) ... ok
test_append_to_section_preserves_existing_content (test_evolution.EvidenceTests.test_append_to_section_preserves_existing_content) ... ok
test_context_bundle_schema (test_evolution.EvidenceTests.test_context_bundle_schema) ... ok
test_context_empty_and_readonly (test_evolution.EvidenceTests.test_context_empty_and_readonly) ... ok
test_context_patterns (test_evolution.EvidenceTests.test_context_patterns)
适用 Fix Pattern 自动带入，未验证模式只作参考。 ... ok
test_context_scope_guard (test_evolution.EvidenceTests.test_context_scope_guard)
超出允许范围时必须停止并扩大范围。 ... ok
test_fake_test_and_ac_tag (test_evolution.EvidenceTests.test_fake_test_and_ac_tag)
注释或空测试中的 AC 标签不计为覆盖。 ... ok
test_scan_test_definitions_handles_multiline_strings (test_evolution.EvidenceTests.test_scan_test_definitions_handles_multiline_strings) ... ok
test_verify_records_and_g5_blocks (test_evolution.EvidenceTests.test_verify_records_and_g5_blocks)
非零退出码或未执行命令不能作为 PASS 证据。 ... ok
test_block_cannot_complete (test_evolution.GateRegistryTests.test_block_cannot_complete)
强制项失败时阻断状态迁移。 ... ok
test_registry_and_gate_output (test_evolution.GateRegistryTests.test_registry_and_gate_output)
Gate 注册表、报告分组与稳定检查 ID。 ... ok
test_conflict_blocks (test_evolution.KnowledgeTests.test_conflict_blocks)
未解决冲突阻断相关任务。 ... ok
test_context_bundle_schema (test_evolution.KnowledgeTests.test_context_bundle_schema) ... ok
test_context_empty_and_readonly (test_evolution.KnowledgeTests.test_context_empty_and_readonly) ... ok
test_context_patterns (test_evolution.KnowledgeTests.test_context_patterns)
适用 Fix Pattern 自动带入，未验证模式只作参考。 ... ok
test_context_scope_guard (test_evolution.KnowledgeTests.test_context_scope_guard)
超出允许范围时必须停止并扩大范围。 ... ok
test_knowledge_index_and_pattern (test_evolution.KnowledgeTests.test_knowledge_index_and_pattern)
知识记录与 Pattern 闭环。 ... ok
test_append_to_section_preserves_existing_content (test_evolution.MetricsTests.test_append_to_section_preserves_existing_content) ... ok
test_context_bundle_schema (test_evolution.MetricsTests.test_context_bundle_schema) ... ok
test_context_empty_and_readonly (test_evolution.MetricsTests.test_context_empty_and_readonly) ... ok
test_context_patterns (test_evolution.MetricsTests.test_context_patterns)
适用 Fix Pattern 自动带入，未验证模式只作参考。 ... ok
test_context_scope_guard (test_evolution.MetricsTests.test_context_scope_guard)
超出允许范围时必须停止并扩大范围。 ... ok
test_fake_test_and_ac_tag (test_evolution.MetricsTests.test_fake_test_and_ac_tag)
注释或空测试中的 AC 标签不计为覆盖。 ... ok
test_metrics_and_audit (test_evolution.MetricsTests.test_metrics_and_audit)
指标、审计回放与迁移事件。 ... ok
test_scan_test_definitions_handles_multiline_strings (test_evolution.MetricsTests.test_scan_test_definitions_handles_multiline_strings) ... ok
test_verify_records_and_g5_blocks (test_evolution.MetricsTests.test_verify_records_and_g5_blocks)
非零退出码或未执行命令不能作为 PASS 证据。 ... ok
test_omitted_or_empty_gate_checks_fall_back_to_full_gate (test_evolution.ProfileTests.test_omitted_or_empty_gate_checks_fall_back_to_full_gate) ... ok
test_profile_errors_and_snapshot (test_evolution.ProfileTests.test_profile_errors_and_snapshot)
安全必需检查不可移除，旧快照继续运行。 ... ok
test_profile_v2_and_refactor (test_evolution.ProfileTests.test_profile_v2_and_refactor)
旧 JSON 字段兼容与新 Profile 预设生效。 ... ok
test_overlays_and_review_policy (test_evolution.ReviewTests.test_overlays_and_review_policy)
overlay 选择、无 finding 声明与边界。 ... ok
test_review_findings_and_overlays (test_evolution.ReviewTests.test_review_findings_and_overlays)
finding 九字段校验与三类 overlay 结构。 ... ok
test_review_required (test_evolution.ReviewTests.test_review_required)
medium/high 风险强制独立 Review。 ... ok
test_feat_and_prd_chain (test_evolution.TraceabilityTests.test_feat_and_prd_chain) ... ok
test_g0_g1_separate (test_evolution.TraceabilityTests.test_g0_g1_separate) ... ok
test_orphans_and_duplicate_feat (test_evolution.TraceabilityTests.test_orphans_and_duplicate_feat) ... ok
test_expired_waiver_blocks_again (test_evolution.WaiverTests.test_expired_waiver_blocks_again) ... ok
test_security_redline (test_evolution.WaiverTests.test_security_redline)
安全红线检查拒绝人工豁免。 ... ok
test_spec_scope_does_not_cover_verification (test_evolution.WaiverTests.test_spec_scope_does_not_cover_verification) ... ok
test_warn_and_waiver_lifecycle (test_evolution.WaiverTests.test_warn_and_waiver_lifecycle)
warn、豁免字段、到期与范围。 ... ok
test_app_package_json_is_detected (test_explorer.ExplorerTest.test_app_package_json_is_detected) ... ok
test_bad_manifest_and_encoding_only_warn (test_explorer.ExplorerTest.test_bad_manifest_and_encoding_only_warn) ... ok
test_deep_reads_entry_and_contract_metadata (test_explorer.ExplorerTest.test_deep_reads_entry_and_contract_metadata) ... ok
test_defaults_to_current_directory (test_explorer.ExplorerTest.test_defaults_to_current_directory) ... ok
test_deterministic_except_generated_at_and_alias (test_explorer.ExplorerTest.test_deterministic_except_generated_at_and_alias) ... ok
test_frontend_package_json_is_detected (test_explorer.ExplorerTest.test_frontend_package_json_is_detec
... (truncated)
```

## 3. 结果

全部适用命令实际退出码为 0，全量单元测试 460 个用例通过，3 个用例按环境跳过。
`verify-core` 与 `verify-agent` 通过；`sdd doctor` 在 0.11.2 夹具升级后返回
9 checks、0 error、1 warning（warning 仅为尚无 hook 触发日志）。重复升级返回
`latest=true` 且 `actions=[]`；业务文件 `app/main.py` 升级前后 sha256 均为
`E1089236D7C8C7D95B2328863BE70A388BE2FA39323B906C4C77D4E2FACB6642`。

- Evidence recorded: Task T-001

- Evidence recorded: Task T-002

- Evidence recorded: Task T-003

- Evidence recorded: Task T-004

- Evidence recorded: Task T-005

### Task T-005

- At: 2026-12-05T17:31:59+08:00

python -m unittest discover -s tests -v: 460 tests OK (skipped=3); verify-core and verify-agent pass; 0.11.2 fixture upgrade -> doctor 9 checks 0 error, second run latest=true, business sha256 unchanged

### Task T-004

- At: 2026-12-05T17:00:43+08:00

python -m unittest tests.test_upgrade -v: 18 tests OK; README/GUIDE upgrade docs and launcher/doctor hints verified

### Task T-003

- At: 2026-12-05T16:56:31+08:00

python -m unittest tests.test_upgrade.UpgradeCliTest -v: 17 tests OK; agent directory/env detection and preserved user entry verified; verify-core and verify-agent pass

### Task T-002

- At: 2026-12-05T16:54:23+08:00

python -m unittest tests.test_upgrade.UpgradeCliTest.test_upgrade_refreshes_hooks tests.test_upgrade.UpgradeCliTest.test_upgrade_creates_prd_index_and_gitignore tests.test_upgrade.UpgradeCliTest.test_upgraded_workspace_passes_doctor -v: 3 tests OK; verify-core and verify-agent pass

### Task T-001

- At: 2026-12-05T16:51:14+08:00

python -m unittest tests.test_upgrade.UpgradeCliTest -v: 17 tests OK (6 skipped for T-002/T-003); upgrade version gate/core copy/config merge/AGENTS top/dry-run verified; verify-core and verify-agent pass

## 4. 未运行

无。MCP server 的 2 个用例因本机未安装 `mcp` SDK 跳过，属于既有环境跳过，
不影响本次 CLI 升级路径；其余测试全部执行。

## 5. AC 覆盖

| AC | 测试/证据 | 结果 |
|---|---|---|
| AC-001-1 | `UpgradeCliTest#test_upgrade_legacy_workspace`；fixture `0.11.2 -> 0.14.7` | PASS |
| AC-001-2 | `UpgradeCliTest#test_second_upgrade_is_idempotent`；第二次 `latest=true` | PASS |
| AC-001-3 | `UpgradeCliTest#test_reject_newer_repository` | PASS |
| AC-001-4 | `UpgradeCliTest#test_reject_uninitialized_target` | PASS |
| AC-002-1 | `UpgradeCliTest#test_upgrade_adds_new_core_modules`；`verify_core` 无错误 | PASS |
| AC-002-2 | `UpgradeCliTest#test_upgrade_refreshes_hooks`；`pre-push` 存在 | PASS |
| AC-002-3 | `UpgradeCliTest#test_upgrade_preserves_specs_reports_runtime` | PASS |
| AC-002-4 | `UpgradeCliTest#test_second_upgrade_is_idempotent` | PASS |
| AC-003-1 | `UpgradeCliTest#test_upgrade_preserves_config_user_values` | PASS |
| AC-003-2 | `UpgradeCliTest#test_upgrade_merges_nested_defaults` | PASS |
| AC-003-3 | `UpgradeCliTest#test_dry_run_changes_nothing` | PASS |
| AC-004-1 | `UpgradeCliTest#test_upgrade_moves_agents_block_to_top`；fixture line=1 | PASS |
| AC-004-2 | `UpgradeCliTest#test_second_upgrade_is_idempotent` | PASS |
| AC-005-1 | `UpgradeCliTest#test_upgrade_refreshes_existing_agent_entry` | PASS |
| AC-005-2 | `UpgradeCliTest#test_upgrade_installs_env_detected_agent` | PASS |
| AC-005-3 | `UpgradeCliTest#test_upgrade_preserves_user_modified_entry` | PASS |
| AC-006-1 | `UpgradeCliTest#test_dry_run_changes_nothing`；fixture status equal=True | PASS |
| AC-006-2 | `UpgradeCliTest#test_upgrade_does_not_touch_business_files` | PASS |
| AC-006-3 | `UpgradeCliTest#test_upgrade_creates_prd_index_and_gitignore` | PASS |
| AC-007-1 | `UpgradeCliTest#test_upgraded_workspace_passes_doctor`；fixture doctor 0 error | PASS |
| AC-007-2 | `UpgradeDocumentationTest#test_upgrade_documented` | PASS |
| AC-007-3 | `GateBoundaryTests#test_release_metadata_and_ci_contract`；`verify-core` | PASS |

## 6. Gate 5 结论

PASS。残余风险：升级会覆盖 `.githooks/` 和核心文件，用户自定义 hook 需要先备份；
旧仓库如仍有未跟踪核心文件，升级后仍需人工审核并提交 `sdd/`、`AGENTS.md` 与 hooks 变更。
