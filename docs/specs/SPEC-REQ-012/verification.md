# 在 agent 对话内完成 approve/merge 人工 Gate（一次性口令）验证报告

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-012 |
| 工作项 ID | SDD-GH-076 |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-05T22:15:13+08:00 |
| 验证时间 | 2026-12-06T00:47:26+08:00 |

## 2. 命令

执行的命令与目录：

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\barreleye`
- Exit: `0`
- 结果：`Ran 482 tests`，`0 failures`，`3 skipped`

- Evidence recorded: Command: python -m unittest discover -s tests -v

### Command: python -m unittest discover -s tests -v

- At: 2026-12-06T00:47:26+08:00

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\barreleye`
- Exit: `0`

- Head: `6d8186fc71bc`
- Plan-Hash: `sha256:40e40a3b8b6fd15ede9f2ece252c311e50beddf46418839272e5429f7de29925`
- At: `2026-12-06T00:47:26+08:00`

- Timed out: `false`

```text
[master (root-commit) 3ade2d0] init
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpf4880aom (project demo-service)
[sdd] install-core: sdd (89 files)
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
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp9vk68xcx (project demo-service)
[sdd] install-core: sdd (89 files)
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
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp9vk68xcx (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpbe2lq7md\order-api (project order-api)
[sdd] install-core: sdd (89 files)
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
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpxwts8jsa (project demo-service)
[sdd] install-core: sdd (89 files)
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
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpc6ti229i (project custom-id)
[sdd] install-core: sdd (89 files)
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
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpc6ti229i (project custom-id)
[sdd] refresh-core: sdd (68 files)
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpg7y5yuiv (project demo-service)
[sdd] install-core: sdd (89 files)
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
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpg7y5yuiv (project demo-service)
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
test_agent_entry_points_describe_chat_gate (test_chat_approval.ChatApprovalTests.test_agent_entry_points_describe_chat_gate) ... ok
test_approve_confirm_reaches_spec_ready (test_chat_approval.ChatApprovalTests.test_approve_confirm_reaches_spec_ready) ... ok
test_approve_confirm_records_chat_audit (test_chat_approval.ChatApprovalTests.test_approve_confirm_records_chat_audit) ... ok
test_approve_request_returns_code_without_state_change (test_chat_approval.ChatApprovalTests.test_approve_request_returns_code_without_state_change) ... ok
test_check_and_doctor_ignore_approval_files (test_chat_approval.ChatApprovalTests.test_check_and_doctor_ignore_approval_files) ... ok
test_cli_exposes_request_and_confirm (test_chat_approval.ChatApprovalTests.test_cli_exposes_request_and_confirm) ... ok
test_code_cannot_cross_gates (test_chat_approval.ChatApprovalTests.test_code_cannot_cross_gates) ... ok
test_code_for_other_spec_is_rejected (test_chat_approval.ChatApprovalTests.test_code_for_other_spec_is_rejected) ... ok
test_confirm_keeps_human_evidence (test_chat_approval.ChatApprovalTests.test_confirm_keeps_human_evidence) ... ok
test_digest_change_is_rejected (test_chat_approval.ChatApprovalTests.test_digest_change_is_rejected) ... ok
test_expired_code_is_rejected (test_chat_approval.ChatApprovalTests.test_expired_code_is_rejected) ... ok
test_invalid_ttl_is_rejected (test_chat_approval.ChatApprovalTests.test_invalid_ttl_is_rejected) ... ok
test_legacy_human_path_still_works (test_chat_approval.ChatApprovalTests.test_legacy_human_path_still_works) ... ok
test_manual_actions_still_require_human_or_code (test_chat_approval.ChatApprovalTests.test_manual_actions_still_require_human_or_code) ... ok
test_merge_confirm_reaches_merged (test_chat_approval.ChatApprovalTests.test_merge_confirm_reaches_merged) ... ok
test_merge_confirm_records_chat_audit (test_chat_approval.ChatApprovalTests.test_merge_confirm_records_chat_audit) ... ok
test_merge_request_binds_delivery_artifact (test_chat_approval.ChatApprovalTests.test_merge_request_binds_delivery_artifact) ... ok
test_release_version_is_0150 (test_chat_approval.ChatApprovalTests.test_release_version_is_0150) ... ok
test_request_output_is_paste_ready (test_chat_approval.ChatApprovalTests.test_request_output_is_paste_ready) ... ok
test_request_record_is_gitignored (test_chat_approval.ChatApprovalTests.test_request_record_is_gitignored) ... ok
test_unknown_code_is_rejected (test_chat_approval.ChatApprovalTests.test_unknown_code_is_rejected) ... ok
test_used_code_is_rejected (test_chat_approval.ChatApprovalTests.test_used_code_is_rejected) ... ok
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
test_fake_test_and_ac_tag (t
... (truncated)
```

## 3. 结果

实际结果：

- 全量 `python -m unittest discover -s tests -v` 执行 482 个测试，0 失败，3 skipped。
- 新增 `tests.test_chat_approval.ChatApprovalTests` 22 个测试全部通过，覆盖 request/confirm、
  过期、重复、错 Spec、错 Gate、摘要变化、`.gitignore`、只读检查和 CLI 入口。
- `python -m sdd verify-core` 通过；`python -m sdd verify-agent` 通过。
- `sdd/manifest.json` 已按 0.15.0 重生，67 个受保护文件哈希一致。

- Evidence recorded: Task T-001

- Evidence recorded: Task T-002

- Evidence recorded: Task T-003

- Evidence recorded: Task T-004

### Task T-004

- At: 2026-12-06T00:31:55+08:00

release metadata tests 6 passed; manifest version 0.15.0; verify-core and verify-agent passed

### Task T-003

- At: 2026-12-06T00:10:46+08:00

python -m unittest (3 agent entry/read-only tests): 3 passed

### Task T-002

- At: 2026-12-05T23:58:35+08:00

python -m unittest (4 merge chat tests): 4 passed

### Task T-001

- At: 2026-12-05T23:55:23+08:00

python -m unittest (13 T-001 tests): 13 passed

## 4. 未运行

None。

## 5. AC 覆盖

| AC | 测试/证据 | 结果 |
|---|---|---|
| AC-001-1 | `ChatApprovalTests#test_approve_request_returns_code_without_state_change` | PASS |
| AC-001-2 | `ChatApprovalTests#test_merge_request_binds_delivery_artifact` | PASS |
| AC-001-3 | `ChatApprovalTests#test_invalid_ttl_is_rejected` | PASS |
| AC-001-4 | `ChatApprovalTests#test_request_record_is_gitignored` | PASS |
| AC-002-1 | `ChatApprovalTests#test_approve_confirm_reaches_spec_ready` | PASS |
| AC-002-2 | `ChatApprovalTests#test_approve_confirm_records_chat_audit` | PASS |
| AC-002-3 | `ChatApprovalTests#test_confirm_keeps_human_evidence` | PASS |
| AC-003-1 | `ChatApprovalTests#test_merge_confirm_reaches_merged` | PASS |
| AC-003-2 | `ChatApprovalTests#test_merge_confirm_records_chat_audit` | PASS |
| AC-003-3 | `ChatApprovalTests#test_code_cannot_cross_gates` | PASS |
| AC-004-1 | `ChatApprovalTests#test_unknown_code_is_rejected` | PASS |
| AC-004-2 | `ChatApprovalTests#test_expired_code_is_rejected` | PASS |
| AC-004-3 | `ChatApprovalTests#test_used_code_is_rejected` | PASS |
| AC-004-4 | `ChatApprovalTests#test_code_for_other_spec_is_rejected` | PASS |
| AC-004-5 | `ChatApprovalTests#test_digest_change_is_rejected` | PASS |
| AC-005-1 | `ChatApprovalTests#test_legacy_human_path_still_works` | PASS |
| AC-005-2 | `ChatApprovalTests#test_check_and_doctor_ignore_approval_files` | PASS |
| AC-005-3 | `ChatApprovalTests#test_manual_actions_still_require_human_or_code` | PASS |
| AC-006-1 | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` | PASS |
| AC-006-2 | `ChatApprovalTests#test_agent_entry_points_describe_chat_gate` + README/GUIDE 评审 | PASS |
| AC-006-3 | `ChatApprovalTests#test_request_output_is_paste_ready` | PASS |
| AC-007-1 | `ChatApprovalTests#test_release_version_is_0150` | PASS |
| AC-007-2 | `CiWorkflowTests#test_ci_workflow_runs_sdd_checks` + 全量单测 | PASS |

## 6. Gate 5 结论

结论：**PASS**。

残余风险：

- 口令仍需要 Agent 在对话中展示一次；若对话记录被他人看到，未使用口令在有效期内
  仍可能被抢先兑换。默认 30 分钟、单次使用和摘要绑定已限制影响。
- 兑换使用运行期锁文件串行化；进程异常退出可能留下 `.lock`，需要人工删除后重新
  request。锁文件同样位于被忽略的 `.sdd/runtime/approvals/`。
- 本需求不接入 IM/研发云，跨会话的审批平台能力仍是非目标。
