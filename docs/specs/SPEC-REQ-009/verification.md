# SDD-GH-070验证报告

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-009 |
| 工作项 ID | SDD-GH-070 |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-04 |
| 验证时间 | 2026-12-05T01:27:05+08:00 |

## 2. 命令

- Command: `python -m unittest discover -s tests -v`
  - CWD: `C:/Users/Administrator.SC-202402081735/orca/workspaces/sdd-kit/seapen`
  - Exit: `0`
  - Result: `Ran 442 tests in 748.560s` / `OK (skipped=3)`
- Command: `python -m sdd verify --spec SPEC-REQ-009 --json`
  - CWD: same
  - Exit: `0`
  - Result: `[sdd] run: python -m unittest discover -s tests -v`；`[sdd] SPEC-REQ-009 verify passed`
- Command: `python -m sdd verify-core`
  - Exit: `0`
  - Result: `[sdd] verify_core passed`
- Command: `python -m sdd verify-agent`
  - Exit: `0`
  - Result: passed
- Command: `python -m sdd manifest --write`
  - Exit: `0`
  - Result: `wrote sdd/manifest.json (version 0.14.6, 67 files)`

- Evidence recorded: Command: python -m unittest discover -s tests -v

### Command: python -m unittest discover -s tests -v

- At: 2026-12-05T01:40:53+08:00

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\seapen`
- Exit: `0`

- Head: `d6d408682880`
- Plan-Hash: `sha256:f8a05da18a342803bfe9fcad7036b2d5cec092b48ffe1e152d0204080fabff9c`
- At: `2026-12-05T01:40:53+08:00`

- Timed out: `false`

```text
[master (root-commit) 3d82aee] init
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpbeo3qgno (project demo-service)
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
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpy5knqs_t (project demo-service)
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
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpy5knqs_t (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpuoxjkbgf\order-api (project order-api)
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
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpda4zkuv9 (project demo-service)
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
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpewqwbyqk (project custom-id)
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
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpewqwbyqk (project custom-id)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmptsskvmug (project demo-service)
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
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmptsskvmug (project demo-service)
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

- 全量单元测试：442 个用例，0 失败，3 跳过。
- Spec 验证命令 `sdd verify`：退出码 0，证据写入
  `docs/specs/SPEC-REQ-009/verification-evidence.jsonl`。
- 核心与 Agent 托管块校验：`verify-core`、`verify-agent` 均通过。
- 版本与 manifest：`sdd/VERSION`、`pyproject.toml`、`install.ps1`、
  `sdd/__init__.py`、`sdd/scripts/sdd.py` 均为 `0.14.6`，manifest 版本一致。

- Evidence recorded: Task T-001

- Evidence recorded: Task T-002

- Evidence recorded: Task T-003

- Evidence recorded: Task T-004

- Evidence recorded: Task T-005

### Task T-005

- At: 2026-12-05T01:14:37+08:00

T-005: bump 0.14.6, regenerate manifest; python -m unittest discover -s tests -v: 442 tests OK (skipped=3); verify-core and verify-agent pass; commit d6d4086

### Task T-004

- At: 2026-12-05T01:14:02+08:00

T-004: README/GUIDE add --agents usage and missing /sdd troubleshooting; tests.test_site ReadmeTests/GuideTests pass; commit 1a7da9d

### Task T-003

- At: 2026-12-05T01:13:30+08:00

T-003: 显式安装重复 init 幂等、块外编辑保留、块内哈希不匹配 preserved、无标记文件 preserved；4 个回归用例通过；commit b2b1ff3

### Task T-002

- At: 2026-12-05T01:13:16+08:00

T-002: 环境探测覆盖 CODEX_THREAD_ID/CLAUDE_CODE_SESSION_ID/CURSOR_CONVERSATION_ID，多个命中合并，无命中 warning 且退出 0；tests.test_init.AgentDetectionTest 5 个用例 + test_no_agent_env_prints_actionable_notice 通过；commit b2b1ff3

### Task T-001

- At: 2026-12-05T01:12:36+08:00

T-001: 实现 --agents 解析/规范化与显式安装；python -m unittest tests.test_init.InitCliTest 的 7 个显式/非法参数用例通过；commit b2b1ff3

## 4. 未运行

None。全量测试、Spec 验证、核心校验和 Agent 校验均已执行。

## 5. AC 覆盖

| AC | 测试/证据 | 结果 |
|---|---|---|
| AC-001-1 | `InitCliTest#test_explicit_agents_installs_codex_without_directory` | 通过 |
| AC-001-2 | `InitCliTest#test_explicit_agents_accepts_multiple_names_and_dedupes` | 通过 |
| AC-001-3 | `InitCliTest#test_explicit_agents_does_not_touch_unlisted_existing_agent` | 通过 |
| AC-002-1 | `AgentDetectionTest#test_codex_env_detected` | 通过 |
| AC-002-2 | `AgentDetectionTest#test_claude_env_detected` | 通过 |
| AC-002-3 | `AgentDetectionTest#test_cursor_env_detected` | 通过 |
| AC-002-4 | `InitCliTest#test_no_agent_env_prints_actionable_notice` | 通过 |
| AC-002-5 | `AgentDetectionTest#test_multiple_env_signals_detected` | 通过 |
| AC-003-1 | `InitCliTest#test_unknown_agent_errors_with_choices` | 通过 |
| AC-003-2 | `InitCliTest#test_empty_agent_list_errors` | 通过 |
| AC-003-3 | `InitCliTest#test_agent_names_are_normalized` | 通过 |
| AC-003-4 | `InitCliTest#test_invalid_agents_write_nothing` | 通过 |
| AC-004-1 | `InitCliTest#test_explicit_agents_second_init_is_idempotent` | 通过 |
| AC-004-2 | `InitCliTest#test_second_init_keeps_user_edits_outside_managed_block` | 通过 |
| AC-004-3 | `InitCliTest#test_second_init_keeps_user_edit_inside_managed_block` | 通过 |
| AC-004-4 | `InitCliTest#test_init_preserves_unmarked_user_skill` | 通过 |
| AC-005-1 | `ReadmeTests#test_agents_option_documented`、`GuideTests#test_agents_option_documented` | 通过 |
| AC-005-2 | `ReadmeTests#test_missing_sdd_troubleshooting`、`GuideTests#test_missing_sdd_troubleshooting` | 通过 |
| AC-005-3 | `GateBoundaryTests#test_release_metadata_and_ci_contract`、`verify-core` | 通过 |

## 6. Gate 5 结论

PASS。全量测试与 Spec 验证均以退出码 0 记录；残余风险是不同 IDE 的环境变量
名称可能继续演进，未命中时仍需要按提示使用 `--agents` 显式安装。

## 7. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-04 | 1.0.0 | 初始版本 | SDD Agent |
| 2026-12-05 | 1.0.1 | 填入实际命令、结果与逐 AC 覆盖 | SDD Agent |
