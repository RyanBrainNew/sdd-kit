# SDD-GH-108验证报告

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-013 |
| 工作项 ID | SDD-GH-108 |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-10T14:34:05+08:00 |
| 验证时间 | 2026-12-10T14:34:05+08:00 |

## 2. 命令

- `python -m unittest tests.test_install_script.InstallScriptTest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v`
  - 工作目录：仓库根目录
  - 退出码：0
  - 结果：28 tests，28 passed，0 failed，0 skipped（168.685s）
- `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v`
  - 工作目录：仓库根目录
  - 退出码：0
  - 结果：9 tests，9 passed，0 failed，0 skipped（36.231s）
- `python -m unittest tests.test_install_script.InstallScriptTest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v`
  - 工作目录：仓库根目录
  - 退出码：0
  - 结果：34 tests，34 passed，0 failed，0 skipped（154.182s）
- `python -m unittest tests.test_install_script -v`
  - 工作目录：仓库根目录
  - 退出码：0
  - 结果：44 tests，44 passed，0 failed，0 skipped（168.999s）
- `python -m unittest discover -s tests -v`
  - 工作目录：仓库根目录
  - 退出码：0
  - 结果：554 tests，551 passed，0 failed，3 skipped（1310.119s）

- Evidence recorded: Command: python -m unittest discover -s tests -v

- Evidence recorded: Command: python -m unittest discover -s tests -v

- Evidence recorded: Command: python -m unittest discover -s tests -v

### Command: python -m unittest discover -s tests -v

- At: 2026-12-16T09:57:27+08:00

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\langouste`
- Exit: `0`

- Head: `ceb6bb1d349d`
- Plan-Hash: `sha256:bcf364cc1567dbc6bf2aa17ffbe170b7442ec581f3a92c776b73cd330609cbc5`
- At: `2026-12-16T09:57:27+08:00`

- Timed out: `false`

```text
[master (root-commit) 92bf5cb] init
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmprz7eagd5 (project demo-service)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpov09nqzl (project demo-service)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpov09nqzl (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpws037o4b\order-api (project order-api)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpnj_iop4d (project demo-service)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpdl4_fvor (project custom-id)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpdl4_fvor (project custom-id)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp17xigohw (project demo-service)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp17xigohw (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: test commands: make test (override with --test-command)
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpkjpbtnom (project demo-service)
[sdd] install-core: sdd (97 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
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
test_gitignore_whitelists_spec_state_and_workflow (test_bootstrap.BootstrapTest.test_gitignore_whitelists_spec_state_and_workflow) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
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
test_approve_envelope_success_and_failure (test_cli.CliTest.test_approve_envelope_success_and_failure) ... ok
test_approve_is_rejected_without_human_flag (test_cli.CliTest.test_approve_is_rejected_without_human_flag) ... ok
test_branch_name_is_used_when_session_pointer_is_missing (test_cli.CliTest.test_branch_name_is_used_when_session_pointer_is_missing) ... ok
test_check_all_with_no_specs_is_ok (test_cli.CliTest.test_check_all_with_no_specs_is_ok) ... ok
test_check_without_json_reports_pass_and_failure (test_cli.CliTest.test_check_without_json_reports_pass_and_failure) ... ok
test_complete_envelope_success_and_failure (test_cli.CliTest.test_complete_envelope_success_and_failure) ... ok
test_events_are_append_only_and_board_marks_current_session (test_cli.CliTest.test_events_are_append_only_and_board_marks_current_session) ... ok
test_full_cli_loop_reaches_pr_ready (test_cli.CliTest.test_full_cli_loop_reaches_pr_ready) ... ok
test_resume_empty_repo_returns_next_create_spec_envelope (test_cli.CliTest.test_resume_empty_repo_returns_next_create_spec_envelope) ... ok
test_start_command_is_available_and_marks_task_in_progress (test_cli.CliTest.test_start_command_is_available_and_marks_task_in_progress) ... ok
test_start_work_accepts_workflow (test_cli.CliTest.test_start_work_accepts_workflow) ... ok
test_start_work_binds_session_and_resume_restores_it (test_cli.CliTest.test_start_work_binds_session_and_resume_restores_it) ... ok
test_start_work_default_is_slim_and_full_adds_scoped_context (test_cli.CliTest.test_start_work_default_is_slim_and_full_adds_scoped_context) ... ok
test_start_work_rejects_unknown_workflow_and_lists_presets (test_cli.CliTest.test_start_work_rejects_unknown_workflow_and_lists_presets) ... ok
test_start_work_requires_submit_to_sync_feat_mapping (test_cli.CliTest.test_start_work_requires_submit_to_sync_feat_mapping) ... ok
test_status_output_is_utf8_without_env_override (test_cli.CliTest.test_status_output_is_utf8_without_env_override) ... ok
test_submit_task_envelope_success_and_failure (test_cli.CliTest.test_submit_task_envelope_success_and_failure) ... ok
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
test_stale_spec_gh_failure_warns_without_error (test_doctor.DoctorTest.test_stale_spec_gh_failure_warns_without_error) ... ok
test_stale_spec_gh_missing_warns_without_error (test_doctor.DoctorTest.test_stale_spec_gh_missing_warns_without_error) ... ok
test_stale_spec_merged_pr_is_an_error_with_commands (test_doctor.DoctorTest.test_stale_spec_merged_pr_is_an_error_with_commands) ... ok
test_stale_spec_open_pr_is_ok (test_doctor.DoctorTes
... (truncated)
```

### Command: python -m unittest discover -s tests -v

- At: 2026-12-10T17:36:27+08:00

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\langouste`
- Exit: `0`

- Head: `5a08e47d79fc`
- Plan-Hash: `sha256:bcf364cc1567dbc6bf2aa17ffbe170b7442ec581f3a92c776b73cd330609cbc5`
- At: `2026-12-10T17:36:27+08:00`

- Timed out: `false`

```text
[master (root-commit) c662234] init
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmph0c572xi (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpr8dt0o0d (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpr8dt0o0d (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp9u25fr1o\order-api (project order-api)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpihrahv5v (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpi6ycs1wi (project custom-id)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpi6ycs1wi (project custom-id)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpfck4mo71 (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpfck4mo71 (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: test commands: make test (override with --test-command)
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpw9cq8z6l (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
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
test_gitignore_whitelists_spec_state_and_workflow (test_bootstrap.BootstrapTest.test_gitignore_whitelists_spec_state_and_workflow) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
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
test_approve_envelope_success_and_failure (test_cli.CliTest.test_approve_envelope_success_and_failure) ... ok
test_approve_is_rejected_without_human_flag (test_cli.CliTest.test_approve_is_rejected_without_human_flag) ... ok
test_branch_name_is_used_when_session_pointer_is_missing (test_cli.CliTest.test_branch_name_is_used_when_session_pointer_is_missing) ... ok
test_check_all_with_no_specs_is_ok (test_cli.CliTest.test_check_all_with_no_specs_is_ok) ... ok
test_check_without_json_reports_pass_and_failure (test_cli.CliTest.test_check_without_json_reports_pass_and_failure) ... ok
test_complete_envelope_success_and_failure (test_cli.CliTest.test_complete_envelope_success_and_failure) ... ok
test_events_are_append_only_and_board_marks_current_session (test_cli.CliTest.test_events_are_append_only_and_board_marks_current_session) ... ok
test_full_cli_loop_reaches_pr_ready (test_cli.CliTest.test_full_cli_loop_reaches_pr_ready) ... ok
test_resume_empty_repo_returns_next_create_spec_envelope (test_cli.CliTest.test_resume_empty_repo_returns_next_create_spec_envelope) ... ok
test_start_command_is_available_and_marks_task_in_progress (test_cli.CliTest.test_start_command_is_available_and_marks_task_in_progress) ... ok
test_start_work_accepts_workflow (test_cli.CliTest.test_start_work_accepts_workflow) ... ok
test_start_work_binds_session_and_resume_restores_it (test_cli.CliTest.test_start_work_binds_session_and_resume_restores_it) ... ok
test_start_work_default_is_slim_and_full_adds_scoped_context (test_cli.CliTest.test_start_work_default_is_slim_and_full_adds_scoped_context) ... ok
test_start_work_rejects_unknown_workflow_and_lists_presets (test_cli.CliTest.test_start_work_rejects_unknown_workflow_and_lists_presets) ... ok
test_start_work_requires_submit_to_sync_feat_mapping (test_cli.CliTest.test_start_work_requires_submit_to_sync_feat_mapping) ... ok
test_status_output_is_utf8_without_env_override (test_cli.CliTest.test_status_output_is_utf8_without_env_override) ... ok
test_submit_task_envelope_success_and_failure (test_cli.CliTest.test_submit_task_envelope_success_and_failure) ... ok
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
test_stale_spec_gh_failure_warns_without_error (test_doctor.DoctorTest.test_stale_spec_gh_failure_warns_without_error) ... ok
test_stale_spec_gh_missing_warns_without_error (test_doctor.DoctorTest.test_stale_spec_gh_missing_warns_without_error) ... ok
test_stale_spec_merged_pr_is_an_error_with_commands (test_doctor.DoctorTest.test_stale_spec_merged_pr_is_an_error_with_commands) ... ok
test_stale_spec_open_pr_is_ok (test_doctor.DoctorTes
... (truncated)
```

### Command: python -m unittest discover -s tests -v

- At: 2026-12-10T16:52:42+08:00

- Command: `python -m unittest discover -s tests -v`
- CWD: `C:\Users\Administrator.SC-202402081735\orca\workspaces\sdd-kit\langouste`
- Exit: `1`

- Head: `84368fc7ad26`
- Plan-Hash: `sha256:bcf364cc1567dbc6bf2aa17ffbe170b7442ec581f3a92c776b73cd330609cbc5`
- At: `2026-12-10T16:52:42+08:00`

- Timed out: `false`

```text
[master (root-commit) 96c5c32] init
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmp66fnhheg (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpz9dsweyq (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpz9dsweyq (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpf_d1hfzs\order-api (project order-api)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmput9pg1li (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpnwgkrcdq (project custom-id)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpnwgkrcdq (project custom-id)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpu6svwa_d (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init repair: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpu6svwa_d (project demo-service)
[sdd] refresh-core: sdd (68 files)
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] kept existing sdd/config.json
[sdd] kept existing sdd/context
[sdd] kept existing sdd/reports
[sdd] warning: test commands: make test (override with --test-command)
[sdd] verify-core: passed
[sdd] verify-agent: passed
[sdd] next: python -m sdd start-work --work-item <id> --json
[sdd] init install: C:\Users\Administrator.SC-202402081735\AppData\Local\Temp\tmpvg3jg8pq (project demo-service)
[sdd] install-core: sdd (94 files)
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
[sdd] 仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，创建首个 Spec 后恢复 strict 校验。
[sdd] warning: 未探测到测试命令：当前目录没有可识别的测试文件。扫描范围（config.test_globs）：tests/**/*, test/**/*, **/*.test.*, **/*.spec.*, **/*_test.*, **/test_*.py。可以先补充测试再重试，或运行 sdd init --test-command "python -m unittest discover -s tests -v" 手动指定测试命令。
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
test_gitignore_whitelists_spec_state_and_workflow (test_bootstrap.BootstrapTest.test_gitignore_whitelists_spec_state_and_workflow) ... [sdd] bootstrap.py is deprecated; use `python -m sdd init` instead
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
test_approve_envelope_success_and_failure (test_cli.CliTest.test_approve_envelope_success_and_failure) ... ok
test_approve_is_rejected_without_human_flag (test_cli.CliTest.test_approve_is_rejected_without_human_flag) ... ok
test_branch_name_is_used_when_session_pointer_is_missing (test_cli.CliTest.test_branch_name_is_used_when_session_pointer_is_missing) ... ok
test_check_all_with_no_specs_is_ok (test_cli.CliTest.test_check_all_with_no_specs_is_ok) ... ok
test_check_without_json_reports_pass_and_failure (test_cli.CliTest.test_check_without_json_reports_pass_and_failure) ... ok
test_complete_envelope_success_and_failure (test_cli.CliTest.test_complete_envelope_success_and_failure) ... ok
test_events_are_append_only_and_board_marks_current_session (test_cli.CliTest.test_events_are_append_only_and_board_marks_current_session) ... ok
test_full_cli_loop_reaches_pr_ready (test_cli.CliTest.test_full_cli_loop_reaches_pr_ready) ... ok
test_resume_empty_repo_returns_next_create_spec_envelope (test_cli.CliTest.test_resume_empty_repo_returns_next_create_spec_envelope) ... ok
test_start_command_is_available_and_marks_task_in_progress (test_cli.CliTest.test_start_command_is_available_and_marks_task_in_progress) ... ok
test_start_work_accepts_workflow (test_cli.CliTest.test_start_work_accepts_workflow) ... ok
test_start_work_binds_session_and_resume_restores_it (test_cli.CliTest.test_start_work_binds_session_and_resume_restores_it) ... ok
test_start_work_default_is_slim_and_full_adds_scoped_context (test_cli.CliTest.test_start_work_default_is_slim_and_full_adds_scoped_context) ... ok
test_start_work_rejects_unknown_workflow_and_lists_presets (test_cli.CliTest.test_start_work_rejects_unknown_workflow_and_lists_presets) ... ok
test_start_work_requires_submit_to_sync_feat_mapping (test_cli.CliTest.test_start_work_requires_submit_to_sync_feat_mapping) ... ok
test_status_output_is_utf8_without_env_override (test_cli.CliTest.test_status_output_is_utf8_without_env_override) ... ok
test_submit_task_envelope_success_and_failure (test_cli.CliTest.test_submit_task_envelope_success_and_failure) ... ok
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
test_stale_spec_gh_failure_warns_without_error (test_doctor.DoctorTest.test_stale_spec_gh_failure_warns_without_error) ... ok
test_stale_spec_gh_missing_warns_without_error (test_doctor.DoctorTest.test_stale_spec_gh_missing_warns_without_error) ... ok
test_stale_spec_merged_pr_is_an_error_with_commands (test_doctor.DoctorTest.test_stale_spec_merged_pr_is_an_error_with_commands) ... ok
test_stale_spec_open_pr_is_ok (test_doctor.DoctorTes
... (truncated)
```

## 3. 结果

- 自动汇总：1 个测试命令 exit=0；AC 测试证据 22/22

- T-001：默认总预算 300 秒、单次尝试 60 秒；显式 `-TimeoutSec` 与环境变量覆盖通过。
- T-001：慢速 body 超时后部分 zip 保留，长度大于 0。
- T-001：Range 慢速服务器多轮续传完成，最终文件字节等于服务端 payload；连接中断后从已有字节继续。
- T-001：404 删除部分文件并返回 false；预算/尝试次数耗尽输出离线安装指引。
- T-002：有效 zip 通过只读校验并保留；非 zip 内容被删除且安装非零退出。
- T-002：已有部分文件续传到完整有效 zip 后通过校验，不被误删。
- T-003：慢速下载在 1 秒测试间隔下输出已下载字节与百分比；总大小未知时只输出字节数。
- T-004：同一 Range 慢速服务器在 Windows PowerShell 5.1 与 PowerShell 7 下各自多轮续传完成。
- T-004：服务器忽略 Range 返回 200 时覆盖重下并得到完整文件；安装器源码不含 PS 7 专属 API。
- T-005：`sdd/VERSION`、`pyproject.toml`、`sdd/__init__.py`、`sdd/scripts/sdd.py` 与安装器内嵌版本均为 0.15.12，manifest 已重生成。
- T-005：README、GUIDE 与站点包含 300/60 预算、续传保留、404/坏包清理、10 秒进度和双运行时说明。

- Evidence recorded: Task T-001

- Evidence recorded: Task T-002

- Evidence recorded: Task T-003

- Evidence recorded: Task T-004

- Evidence recorded: Task T-005

### Task T-005

- At: 2026-12-10T16:27:31+08:00

python -m unittest discover -s tests -v -> 554 tests, 551 passed, 3 skipped, exit 0; manifest --write -> 0.15.12

### Task T-004

- At: 2026-12-10T15:36:05+08:00

python -m unittest tests.test_install_script -v -> 44 passed, exit 0; PS 5.1 and pwsh Range resume both passed

### Task T-003

- At: 2026-12-10T15:29:47+08:00

python -m unittest tests.test_install_script.InstallScriptTest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v -> 34 passed, exit 0

### Task T-002

- At: 2026-12-10T15:21:54+08:00

python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v -> 9 passed, exit 0

### Task T-001

- At: 2026-12-10T15:17:37+08:00

python -m unittest tests.test_install_script.InstallScriptTest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v -> 28 passed, exit 0

## 4. 未运行

None。

## 5. AC 覆盖

| AC | 测试/证据 | 结果 |
| --- | --- | --- |
| AC-001-1 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1` | PASS（全量命令 exit=0） |
| AC-001-2 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_server_ignoring_range_returns_complete_file` | PASS（全量命令 exit=0） |
| AC-001-3 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh` | PASS（全量命令 exit=0） |
| AC-002-1 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_timeout_keeps_partial_file` | PASS（全量命令 exit=0） |
| AC-002-2 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_connection_reset_retries_and_resumes` | PASS（全量命令 exit=0） |
| AC-002-3 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_404_returns_false_and_removes_partial` | PASS（全量命令 exit=0） |
| AC-002-4 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed` | PASS（全量命令 exit=0） |
| AC-003-1 | `tests/test_install_script.py::InstallScriptTest.test_default_budget_and_attempt_cap` | PASS（全量命令 exit=0） |
| AC-003-2 | `tests/test_install_script.py::InstallScriptTest.test_timeout_sec_override_total_budget` | PASS（全量命令 exit=0） |
| AC-003-3 | `tests/test_install_script.py::InstallScriptTest.test_attempt_timeout_env_override_and_precedence` | PASS（全量命令 exit=0） |
| AC-003-4 | `tests/test_install_script.py::InstallScriptTest.test_remaining_budget_truncates_attempt` | PASS（全量命令 exit=0） |
| AC-004-1 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_slow_download_prints_progress` | PASS（全量命令 exit=0） |
| AC-004-2 | `tests/test_install_script.py::InstallScriptTest.test_progress_format_unknown_total` | PASS（全量命令 exit=0） |
| AC-005-1 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_valid_zip_passes_validation` | PASS（全量命令 exit=0） |
| AC-005-2 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed` | PASS（全量命令 exit=0） |
| AC-005-3 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_partial_file_resumes_into_valid_zip` | PASS（全量命令 exit=0） |
| AC-006-1 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1` | PASS（全量命令 exit=0） |
| AC-006-2 | `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh` | PASS（全量命令 exit=0） |
| AC-006-3 | `tests/test_install_script.py::InstallScriptStaticTest.test_installer_has_no_ps7_only_apis` | PASS（全量命令 exit=0） |
| AC-007-1 | `tests/test_install_script.py::InstallScriptTest.test_embedded_version_matches_repository_version` | PASS（全量命令 exit=0） |
| AC-007-2 | `tests/test_install_script.py::InstallScriptStaticTest.test_readme_documents_resumable_slow_download`<br>`tests/test_install_script.py::InstallScriptStaticTest.test_guide_documents_resumable_slow_download` | PASS（全量命令 exit=0） |
| AC-007-3 | `python -m unittest discover -s tests -v` | PASS（全量命令 exit=0） |

补充回归（代理参数，非新增 AC；同一全量命令内通过）：

| 测试 | 结果 |
| --- | --- |
| `tests/test_install_script.py::InstallScriptTest.test_download_passes_explicit_proxy_to_curl` | PASS |
| `tests/test_install_script.py::InstallScriptTest.test_sdd_proxy_env_and_https_proxy_fallback` | PASS |
| `tests/test_install_script.py::InstallScriptTest.test_explicit_proxy_overrides_environment` | PASS |
| `tests/test_install_script.py::InstallScriptTest.test_no_proxy_keeps_curl_call_unchanged` | PASS |
| `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_explicit_proxy_installs_through_local_forward_proxy` | PASS |
| `tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_sdd_proxy_env_installs_through_local_forward_proxy` | PASS |
| `tests/test_install_script.py::InstallScriptStaticTest.test_irm_installer_supports_release_and_local_source` | PASS |

## 6. Gate 5 结论

PASS：1 个测试命令 exit=0，AC 测试证据 22/22；`-Proxy` / `SDD_PROXY`（含
`HTTPS_PROXY` 回退）代理回归 7 项在同一全量命令内通过。残余风险：真实弱网环境
未在本机复现，Range 协议行为由本地慢速服务器覆盖。
