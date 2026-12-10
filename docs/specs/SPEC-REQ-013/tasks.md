# 慢网安装断点续传任务清单（Tasks）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-013 |
| 关联Spec | `docs/specs/SPEC-REQ-013/spec.md` |
| 关联Design | `docs/specs/SPEC-REQ-013/design.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-10T14:34:05+08:00 |
| 状态 | Draft |

## 2. 任务清单

| Task ID | 任务描述 | 关联FR/AC | 依赖Task | 并行标识 | 验收标准 | 单元测试类/方法 | 单Task测试命令 | 状态 | Commit SHA |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | 实现稳定缓存、总预算/单次尝试分离、curl 续传、失败保留与 404 清理 | FR-001；FR-002；FR-003；AC-001-1；AC-001-2；AC-001-3；AC-002-1；AC-002-2；AC-002-3；AC-003-1；AC-003-2；AC-003-3；AC-003-4 | None | S | 默认 300/60，超时保留部分文件，重试 Range 连续，404 删除并回退，200 覆盖重下 | `InstallScriptTest#test_default_budget_and_attempt_cap`、`InstallScriptTest#test_timeout_sec_override_total_budget`、`InstallScriptTest#test_attempt_timeout_env_override_and_precedence`、`InstallScriptTest#test_remaining_budget_truncates_attempt`、`InstallDownloadTimeoutIntegrationTest#test_timeout_keeps_partial_file`、`InstallDownloadTimeoutIntegrationTest#test_connection_reset_retries_and_resumes`、`InstallDownloadTimeoutIntegrationTest#test_404_returns_false_and_removes_partial` | `python -m unittest tests.test_install_script.InstallScriptTest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v` | Done | 7c7642a |
| T-002 | 下载完成后只读校验 zip，损坏删除并报错，续传成功后保留 | FR-002；FR-005；AC-002-4；AC-005-1；AC-005-2；AC-005-3 | T-001 | S | 有效 zip 通过；非 zip 删除并非零失败；已有部分文件续传为有效 zip 后不误删 | `InstallDownloadTimeoutIntegrationTest#test_valid_zip_passes_validation`、`InstallDownloadTimeoutIntegrationTest#test_invalid_zip_is_removed`、`InstallDownloadTimeoutIntegrationTest#test_partial_file_resumes_into_valid_zip` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v` | Done | 01d0ade |
| T-003 | 每 10 秒输出已下载字节/百分比，总大小未知时只输出字节 | FR-004；AC-004-1；AC-004-2 | T-001 | S | 慢速下载可见进度；格式化函数对已知/未知总大小均正确 | `InstallScriptTest#test_progress_format_known_total`、`InstallScriptTest#test_progress_format_unknown_total`、`InstallDownloadTimeoutIntegrationTest#test_slow_download_prints_progress` | `python -m unittest tests.test_install_script.InstallScriptTest tests.test_install_script.InstallDownloadTimeoutIntegrationTest -v` | Done | 61dadc6 |
| T-004 | 增加 Range 慢速服务器双运行时回归并在 Windows CI 执行 | FR-006；AC-001-1；AC-001-3；AC-006-1；AC-006-2；AC-006-3 | T-001, T-002, T-003 | S | PS 5.1 与 pwsh 各自多轮续传完成；Range 起点连续；不出现 PS 7 专属 API | `InstallDownloadTimeoutIntegrationTest#test_range_server_resumes_under_budget_windows_powershell_5_1`、`InstallDownloadTimeoutIntegrationTest#test_range_server_resumes_under_budget_pwsh`、`InstallDownloadTimeoutIntegrationTest#test_server_ignoring_range_returns_complete_file`、`InstallScriptStaticTest#test_installer_has_no_ps7_only_apis` | `python -m unittest tests.test_install_script -v` | Done | b0bb480 |
| T-005 | 版本升至 0.15.12、重生成 manifest、更新 README/GUIDE 慢网说明 | FR-007；AC-007-1；AC-007-2；AC-007-3 | T-004 | S | 三处版本一致；manifest 与受保护文件一致；文档包含 300/60、续传保留与坏包清理；全量门禁通过 | `InstallScriptTest#test_embedded_version_matches_repository_version`、`InstallScriptStaticTest#test_readme_documents_resumable_slow_download`、`InstallScriptStaticTest#test_guide_documents_resumable_slow_download` | `python -m unittest discover -s tests -v` | Done | 434aefb |

字段规则：

- Task ID 采用 `T-xxx`，在当前 Spec 内唯一。
- 状态仅允许 `Todo`、`In Progress`、`Done`。
- 并行标识仅允许 `P` 或 `S`；依赖为空时必须填写 `None`。
- 一个 Task 必须能够在一次实现会话中独立完成并验证。
- 一个 Task 必须对应一个最终本地代码 Commit；创建 Commit 后回填真实 Commit SHA。

## 3. AC—Task—单元测试映射

| AC ID | 覆盖Task | 测试类/方法 | 测试命令/选择器 | 预期结果 | Gate 4实际结果 |
|---|---|---|---|---|---|
| AC-001-1 | T-001；T-004 | `InstallDownloadTimeoutIntegrationTest#test_range_server_resumes_under_budget_windows_powershell_5_1` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1 -v` | 请求带 Range，最终字节等于服务端内容 | 未执行 |
| AC-001-2 | T-001；T-004 | `InstallDownloadTimeoutIntegrationTest#test_server_ignoring_range_returns_complete_file` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_server_ignoring_range_returns_complete_file -v` | 200 响应覆盖写入，无重复前缀 | 未执行 |
| AC-001-3 | T-001；T-004 | `InstallDownloadTimeoutIntegrationTest#test_range_server_resumes_under_budget_pwsh` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh -v` | 多轮 Range 起点连续，预算内完成 | 未执行 |
| AC-002-1 | T-001 | `InstallDownloadTimeoutIntegrationTest#test_timeout_keeps_partial_file` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_timeout_keeps_partial_file -v` | 超时后目标文件存在且长度大于 0 | 未执行 |
| AC-002-2 | T-001 | `InstallDownloadTimeoutIntegrationTest#test_connection_reset_retries_and_resumes` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_connection_reset_retries_and_resumes -v` | 断连后保留部分文件并续传成功 | 未执行 |
| AC-002-3 | T-001 | `InstallDownloadTimeoutIntegrationTest#test_404_returns_false_and_removes_partial` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_404_returns_false_and_removes_partial -v` | 返回 false 且目标文件被删除 | 未执行 |
| AC-002-4 | T-002 | `InstallDownloadTimeoutIntegrationTest#test_invalid_zip_is_removed` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed -v` | 非零失败且目标文件被删除 | 未执行 |
| AC-003-1 | T-001 | `InstallScriptTest#test_default_budget_and_attempt_cap` | `python -m unittest tests.test_install_script.InstallScriptTest.test_default_budget_and_attempt_cap -v` | 默认总预算 300、单次 60 | 未执行 |
| AC-003-2 | T-001 | `InstallScriptTest#test_timeout_sec_override_total_budget` | `python -m unittest tests.test_install_script.InstallScriptTest.test_timeout_sec_override_total_budget -v` | 显式 45 秒覆盖总预算与单次上限 | 未执行 |
| AC-003-3 | T-001 | `InstallScriptTest#test_attempt_timeout_env_override_and_precedence` | `python -m unittest tests.test_install_script.InstallScriptTest.test_attempt_timeout_env_override_and_precedence -v` | 环境变量生效且显式参数优先 | 未执行 |
| AC-003-4 | T-001 | `InstallScriptTest#test_remaining_budget_truncates_attempt` | `python -m unittest tests.test_install_script.InstallScriptTest.test_remaining_budget_truncates_attempt -v` | 最后一次 `--max-time` 等于剩余预算 | 未执行 |
| AC-004-1 | T-003 | `InstallDownloadTimeoutIntegrationTest#test_slow_download_prints_progress` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_slow_download_prints_progress -v` | 输出包含已下载字节与百分比 | 未执行 |
| AC-004-2 | T-003 | `InstallScriptTest#test_progress_format_unknown_total` | `python -m unittest tests.test_install_script.InstallScriptTest.test_progress_format_unknown_total -v` | 只输出字节数，不输出百分比 | 未执行 |
| AC-005-1 | T-002 | `InstallDownloadTimeoutIntegrationTest#test_valid_zip_passes_validation` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_valid_zip_passes_validation -v` | 有效 zip 保留并通过 | 未执行 |
| AC-005-2 | T-002 | `InstallDownloadTimeoutIntegrationTest#test_invalid_zip_is_removed` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed -v` | 损坏 zip 删除并报错 | 未执行 |
| AC-005-3 | T-002 | `InstallDownloadTimeoutIntegrationTest#test_partial_file_resumes_into_valid_zip` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_partial_file_resumes_into_valid_zip -v` | 部分文件续传为有效 zip 后保留 | 未执行 |
| AC-006-1 | T-004 | `InstallDownloadTimeoutIntegrationTest#test_range_server_resumes_under_budget_windows_powershell_5_1` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1 -v` | Windows PowerShell 5.1 通过 | 未执行 |
| AC-006-2 | T-004 | `InstallDownloadTimeoutIntegrationTest#test_range_server_resumes_under_budget_pwsh` | `python -m unittest tests.test_install_script.InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh -v` | PowerShell 7 通过 | 未执行 |
| AC-006-3 | T-004 | `InstallScriptStaticTest#test_installer_has_no_ps7_only_apis` | `python -m unittest tests.test_install_script.InstallScriptStaticTest.test_installer_has_no_ps7_only_apis -v` | 源码不含 PS 7 专属 API | 未执行 |
| AC-007-1 | T-005 | `InstallScriptTest#test_embedded_version_matches_repository_version` | `python -m unittest tests.test_install_script.InstallScriptTest.test_embedded_version_matches_repository_version -v` | 版本一致且 manifest 校验通过 | 未执行 |
| AC-007-2 | T-005 | `InstallScriptStaticTest#test_readme_documents_resumable_slow_download`；`InstallScriptStaticTest#test_guide_documents_resumable_slow_download` | `python -m unittest tests.test_install_script.InstallScriptStaticTest -v` | 文档包含 300/60、续传保留与坏包清理 | 未执行 |
| AC-007-3 | T-005 | `InstallScriptStaticTest#test_readme_documents_resumable_slow_download` | `python -m unittest discover -s tests -v` | 全量单元测试与三项目门禁通过 | 未执行 |

映射规则：

- 必须覆盖 `spec.md` 中的全部适用 AC，不得增加不存在的 AC。
- 每条 AC 至少关联一个 Task 和一个具体测试类/方法。
- 同一测试覆盖多个 AC 时必须逐条登记。
- Gate 4 只有在测试真实存在、已执行且通过时，才能标记为“通过”。

## 4. 依赖图

```mermaid
flowchart LR
    T001["T-001"]
    T002["T-002"]
    T003["T-003"]
    T004["T-004"]
    T005["T-005"]
    T001 --> T002
    T001 --> T003
    T002 --> T004
    T003 --> T004
    T004 --> T005
```

## 5. 实施与提交顺序

```text
选择一个 Todo Task
→ 状态改为 In Progress
→ 实现代码和单元测试
→ 执行该 Task 的单元测试
→ 测试通过后状态改为 Done
→ 创建本地 Task Commit 并回填 SHA
→ 继续下一个 Task
```

全部 Task 完成后执行全量单元测试、逐 AC 验证和 Gate 5。

## 6. 全量单元测试记录

| 测试命令 | 退出码 | 执行数 | 通过数 | 失败数 | 跳过数 | 结果 |
|---|---:|---:|---:|---:|---:|---|
| `python -m unittest discover -s tests -v` | 待填写 | 待填写 | 待填写 | 待填写 | 待填写 | 未执行 |

## 7. 自检清单（评审辅助，不作Gate依据）

- [x] Spec ID 及 Spec/Design 引用有效且一致。
- [x] Task ID 唯一，字段完整，状态值和并行标识合法。
- [x] 每个 Task 可独立实现、独立单测并对应一个本地 Commit。
- [x] 全部 FR/AC 均已映射到 Task，不存在孤儿 AC。
- [x] 每条 AC 均已映射到具体测试类/方法和可执行命令。
- [x] 所有依赖 Task 真实存在，依赖图无环，并行标识无冲突。

## 8. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-10T14:34:05+08:00 | 1.0.0 | 初始版本 | SDD Agent |
