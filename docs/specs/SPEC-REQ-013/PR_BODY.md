# SPEC-REQ-013 SDD-GH-108

## Context

### SPEC-REQ-013 SDD-GH-108

#### 关联与范围

- Spec ID：`SPEC-REQ-013`（`docs/specs/SPEC-REQ-013/state.json`）
- 工作项：`SDD-GH-108`（`docs/specs/SPEC-REQ-013/state.json`）
- Issue：`https://github.com/RyanBrainNew/sdd-kit/issues/108`（`docs/specs/SPEC-REQ-013/state.json`）
- In-Scope：Windows 安装器的 HTTP 下载使用 `curl --continue-at -`，重试时从已有部分文件末尾继续。；超时、连接中断、TLS 瞬时失败和部分传输不删除目标 zip；404 与下载后校验失败删除目标 zip。；下载总预算默认 300 秒，可由 `-TimeoutSec` 或 `SDD_DOWNLOAD_TIMEOUT` 覆盖；单次尝试上限 60 秒，剩余预算不足时按剩余时间截断。；下载过程中每 10 秒输出一次已下载字节数与百分比（可获知总大小时）。；下载完成后只读打开 zip 校验中央目录；损坏时删除文件并以非零退出码报错。；安装器继续兼容 Windows PowerShell 5.1 与 PowerShell 7，不依赖 PS 7 专属 API。；增加支持 HTTP Range 的本地慢速服务器回归测试，验证跨轮续传在预算内完成、字节连续、坏包被清理。；版本升级到 0.15.12，重新生成受保护文件 manifest，并更新 README 与完整指南的慢网/续传说明。（`docs/specs/SPEC-REQ-013/spec.md`）
- Out-of-Scope：不改变 GitHub Release 资产的构建、命名或发布流程。；不引入第三方 Python 或 PowerShell 模块，不修改 SDD 状态机与 Gate 规则。；不实现多线程/分段并行下载，不实现代理自动发现。；不把总预算改为无限等待；超过预算仍必须失败并给出 `-SourcePath` 离线指引。；不修改 Linux/macOS 安装路径（本需求只涉及 Windows `install.ps1`）。（`docs/specs/SPEC-REQ-013/spec.md`）

#### Spec 文件

- `docs/specs/SPEC-REQ-013/spec.md`
- `docs/specs/SPEC-REQ-013/design.md`
- `docs/specs/SPEC-REQ-013/tasks.md`
- `docs/specs/SPEC-REQ-013/verification.md`
- `docs/specs/SPEC-REQ-013/gates.md`
- `docs/specs/SPEC-REQ-013/verification-evidence.jsonl`

#### Spec Item 列表

- AC-001-1：Given 本地已有 N 字节的部分 zip 且服务器支持 Range，When 再次下载，Then 请求携带 `Range: bytes=N-`，响应为 206，最终文件内容等于服务端完整内容。
- AC-001-2：Given 服务器对 Range 请求返回 200 而非 206，When 下载完成，Then 文件内容仍为完整响应且不存在旧字节与完整响应拼接到一起。
- AC-001-3：Given 服务端始终支持 Range，When 多次尝试因单次上限中断后继续，Then 每次续传起点等于上一轮结束时的文件长度，字节序连续。
- AC-002-1：Given 慢速响应体在单次尝试内只发送部分字节，When 该次尝试超时，Then 目标 zip 仍存在且长度大于 0。
- AC-002-2：Given 连续连接中断触发重试，When 最终仍失败，Then 目标 zip 保留已下载部分，错误信息说明总预算/尝试次数与离线安装方式。
- AC-002-3：Given 服务器返回 404，When 下载结束，Then 目标 zip 被删除，调用方得到“未找到”以便回退到下一候选 URL。
- AC-002-4：Given 下载得到的 zip 结构损坏，When 校验失败，Then 目标 zip 被删除且安装以非零状态终止。
- AC-003-1：Given 未传参数且未设置环境变量，When 下载开始，Then 总预算为 300 秒，任一次 curl 的 `--max-time` 不超过 60 秒。
- AC-003-2：Given 传入 `-TimeoutSec 45`，When 下载开始，Then 总预算为 45 秒且单次尝试不超过 45 秒。
- AC-003-3：Given 设置 `SDD_DOWNLOAD_TIMEOUT=301`，When 未显式传参，Then 总预算为 301 秒；显式 `-TimeoutSec` 优先于环境变量。
- AC-003-4：Given 总预算只剩 5 秒，When 发起下一次尝试，Then 该次 `--max-time` 为 5 秒，不会超过总预算。
- AC-004-1：Given 慢速服务器持续发送且总长度已知，When 下载运行超过 10 秒，Then 输出至少一条包含已下载字节和百分比的进度行。
- AC-004-2：Given 服务器未提供 Content-Length，When 输出进度，Then 至少包含已下载字节数且不输出错误百分比。
- AC-005-1：Given 下载完成且 zip 可读，When 校验，Then 返回成功并保留文件进入解压流程。
- AC-005-2：Given 下载完成但文件不是有效 zip，When 校验，Then 删除文件、输出“校验失败/损坏”类信息并以非零退出码结束。
- AC-005-3：Given 已存在同名坏 zip，When 重新下载并成功续传为有效 zip，Then 校验通过且不被误删。
- AC-006-1：Given Windows PowerShell 5.1，When 运行慢速 Range 服务器回归，Then 多轮续传在预算内完成并通过 zip 校验。
- AC-006-2：Given PowerShell 7，When 运行同一回归，Then 结果与 5.1 一致。
- AC-006-3：Given 安装脚本源码，When 静态检查，Then 不出现 PS 7 专属的 `ForEach-Object -Parallel`、`Start-ThreadJob` 或 `System.IO.Compression.ZipFile` 的三参重载。
- AC-007-1：Given 变更完成，When 检查版本与 manifest，Then `sdd/VERSION`、`pyproject.toml`、安装器内嵌版本均为 0.15.12 且 manifest 与受保护文件一致。
- AC-007-2：Given README 与 GUIDE，When 阅读安装/慢网章节，Then 包含 300 秒默认总预算、60 秒单次尝试、`-TimeoutSec` / `SDD_DOWNLOAD_TIMEOUT`、续传保留与坏包清理说明。
- AC-007-3：Given 完整变更，When 运行单元测试、`verify-core`、`verify-agent` 与 `check --all --stage ci --check-git`，Then 全部通过。
- FR-001（`docs/specs/SPEC-REQ-013/spec.md`）
- FR-002（`docs/specs/SPEC-REQ-013/spec.md`）
- FR-003（`docs/specs/SPEC-REQ-013/spec.md`）
- FR-004（`docs/specs/SPEC-REQ-013/spec.md`）
- FR-005（`docs/specs/SPEC-REQ-013/spec.md`）
- FR-006（`docs/specs/SPEC-REQ-013/spec.md`）
- FR-007（`docs/specs/SPEC-REQ-013/spec.md`）
- T-001 实现稳定缓存、总预算/单次尝试分离、curl 续传、失败保留与 404 清理（`docs/specs/SPEC-REQ-013/tasks.md`；状态 Done；Commit `7c7642a`）
- T-002 下载完成后只读校验 zip，损坏删除并报错，续传成功后保留（`docs/specs/SPEC-REQ-013/tasks.md`；状态 Done；Commit `01d0ade`）
- T-003 每 10 秒输出已下载字节/百分比，总大小未知时只输出字节（`docs/specs/SPEC-REQ-013/tasks.md`；状态 Done；Commit `61dadc6`）
- T-004 增加 Range 慢速服务器双运行时回归并在 Windows CI 执行（`docs/specs/SPEC-REQ-013/tasks.md`；状态 Done；Commit `b0bb480`）
- T-005 版本升至 0.15.12、重生成 manifest、更新 README/GUIDE 慢网说明（`docs/specs/SPEC-REQ-013/tasks.md`；状态 Done；Commit `434aefb`）

## Implementation

### 变更说明

- 高层方案：沿用 curl 作为唯一下载执行器；每次请求带 `--continue-at -` 和目标文件，curl 自动发送 Range。PowerShell 通过 `System.Diagnostics.Process` 异步启动 curl，轮询目标文件长度实现每 10 秒进度，同时解析 `-D` 头文件中的 `Content-Length` / `Content-Range` 得到百分比。失败时不删除目标文件；404、校验失败才删除。（`docs/specs/SPEC-REQ-013/design.md`）
- 关键决策：（`docs/specs/SPEC-REQ-013/design.md`）
- 1. 下载文件从每次运行的唯一临时目录移到稳定的临时缓存目录，并按 URL 哈希命名，保证脚本重跑可续传且不同 Ref/URL 不串包。（`docs/specs/SPEC-REQ-013/design.md`）
- 2. 总预算与单次尝试分离：`-TimeoutSec`/`SDD_DOWNLOAD_TIMEOUT` 控制总预算，默认 300；新增 `-AttemptTimeoutSec`/`SDD_DOWNLOAD_ATTEMPT_TIMEOUT` 控制单次尝试，默认 60，便于测试和极端网络调优。（`docs/specs/SPEC-REQ-013/design.md`）
- 3. 进度输出由 PowerShell 轮询文件长度产生，不依赖 curl 的终端进度条，因此重定向日志时仍可见。（`docs/specs/SPEC-REQ-013/design.md`）
- 4. 下载后使用 `[IO.Compression.ZipFile]::OpenRead` 只读打开中央目录，不依赖 `Expand-Archive`，兼容 PS 5.1。（`docs/specs/SPEC-REQ-013/design.md`）
- 5. 服务器忽略 Range 返回 200 时，按完整响应覆盖重下，避免旧字节与完整内容拼接。（`docs/specs/SPEC-REQ-013/design.md`）
- 方案对比：（`docs/specs/SPEC-REQ-013/design.md`）
- `Invoke-WebRequest`：无法可靠中断响应体，且不保留部分文件，放弃。（`docs/specs/SPEC-REQ-013/design.md`）
- curl 自带 `--progress-bar`：重定向/CI 中不输出，且无法在 PowerShell 中统一成 `[sdd]` 日志，放弃。（`docs/specs/SPEC-REQ-013/design.md`）
- `Start-Job` 包 curl：PS 5.1 作业启动慢、参数传递与退出码处理复杂，放弃。（`docs/specs/SPEC-REQ-013/design.md`）
- `System.Diagnostics.Process`：PS 5.1 可用、可轮询文件长度、可捕获退出码，采用。（`docs/specs/SPEC-REQ-013/design.md`）

#### 关键决策

- 引用：`docs/specs/SPEC-REQ-013/decisions.md`（`docs/specs/SPEC-REQ-013/design.md`）
- 判断依据：复用 curl 的 Range 实现比在 PowerShell 中手工拼接 HTTP 更可靠；稳定缓存与 URL 哈希是跨运行续传的必要条件；Process 轮询是 PS 5.1 下同时获得硬超时与可见进度的最小方案。（`docs/specs/SPEC-REQ-013/design.md`）

#### 非目标与限制

- 不改变 GitHub Release 资产的构建、命名或发布流程。（`docs/specs/SPEC-REQ-013/spec.md`）
- 不引入第三方 Python 或 PowerShell 模块，不修改 SDD 状态机与 Gate 规则。（`docs/specs/SPEC-REQ-013/spec.md`）
- 不实现多线程/分段并行下载，不实现代理自动发现。（`docs/specs/SPEC-REQ-013/spec.md`）
- 不把总预算改为无限等待；超过预算仍必须失败并给出 `-SourcePath` 离线指引。（`docs/specs/SPEC-REQ-013/spec.md`）
- 不修改 Linux/macOS 安装路径（本需求只涉及 Windows `install.ps1`）。（`docs/specs/SPEC-REQ-013/spec.md`）

#### 风险与回滚

- 风险/依赖 / 影响 / 缓解措施 / 负责人（`docs/specs/SPEC-REQ-013/design.md`）
- GitHub CDN 不支持 Range / 续传退化为完整重下 / 检测 HTTP 200/206；200 时覆盖重下，保证文件正确 / 安装器维护者（`docs/specs/SPEC-REQ-013/design.md`）
- 缓存 zip 与当前 URL 不匹配 / 续传出坏包 / 缓存文件名使用 URL SHA-256；校验失败删除 / 安装器维护者（`docs/specs/SPEC-REQ-013/design.md`）
- 并发安装写同一缓存 / 文件交错 / 文件名包含 URL 哈希；校验失败可恢复；并发不在本需求范围 / 安装器维护者（`docs/specs/SPEC-REQ-013/design.md`）
- PS 5.1 没有 .NET Core API / 脚本运行失败 / 仅使用 .NET Framework 4.x API，CI/本地双运行时回归 / 测试维护者（`docs/specs/SPEC-REQ-013/design.md`）
- 慢速测试耗时过长 / CI 超时 / 测试用 1 KB/200 ms 与 2 秒单次尝试，总预算 15–20 秒；Windows job 放宽到 15 分钟 / 测试维护者（`docs/specs/SPEC-REQ-013/design.md`）
- 响应头解析不到总大小 / 无百分比 / 降级为字节数输出 / 安装器维护者（`docs/specs/SPEC-REQ-013/design.md`）
- 触发条件：新下载逻辑导致安装普遍失败或 CI 双运行时回归无法稳定通过。（`docs/specs/SPEC-REQ-013/design.md`）
- 回滚步骤：将 `install.ps1` 回退到 0.15.11 的 `Invoke-CurlDownload`/`Save-KitArchive` 实现，保留版本与 manifest 回退；删除新增缓存定位逻辑。（`docs/specs/SPEC-REQ-013/design.md`）
- 数据恢复：不涉及；临时缓存可安全删除。（`docs/specs/SPEC-REQ-013/design.md`）

## AC Verification

| AC | 验证方式 | 结果 |
| --- | --- | --- |
| AC-001-1 | `InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1` | PASS（全量命令 exit=0） |
| AC-001-2 | `InstallDownloadTimeoutIntegrationTest.test_server_ignoring_range_returns_complete_file` | PASS（全量命令 exit=0） |
| AC-001-3 | `InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh` | PASS（全量命令 exit=0） |
| AC-002-1 | `InstallDownloadTimeoutIntegrationTest.test_timeout_keeps_partial_file` | PASS（全量命令 exit=0） |
| AC-002-2 | `InstallDownloadTimeoutIntegrationTest.test_connection_reset_retries_and_resumes` | PASS（全量命令 exit=0） |
| AC-002-3 | `InstallDownloadTimeoutIntegrationTest.test_404_returns_false_and_removes_partial` | PASS（全量命令 exit=0） |
| AC-002-4 | `InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed` | PASS（全量命令 exit=0） |
| AC-003-1 | `InstallScriptTest.test_default_budget_and_attempt_cap` | PASS（全量命令 exit=0） |
| AC-003-2 | `InstallScriptTest.test_timeout_sec_override_total_budget` | PASS（全量命令 exit=0） |
| AC-003-3 | `InstallScriptTest.test_attempt_timeout_env_override_and_precedence` | PASS（全量命令 exit=0） |
| AC-003-4 | `InstallScriptTest.test_remaining_budget_truncates_attempt` | PASS（全量命令 exit=0） |
| AC-004-1 | `InstallDownloadTimeoutIntegrationTest.test_slow_download_prints_progress` | PASS（全量命令 exit=0） |
| AC-004-2 | `InstallScriptTest.test_progress_format_unknown_total` | PASS（全量命令 exit=0） |
| AC-005-1 | `InstallDownloadTimeoutIntegrationTest.test_valid_zip_passes_validation` | PASS（全量命令 exit=0） |
| AC-005-2 | `InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed` | PASS（全量命令 exit=0） |
| AC-005-3 | `InstallDownloadTimeoutIntegrationTest.test_partial_file_resumes_into_valid_zip` | PASS（全量命令 exit=0） |
| AC-006-1 | `InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1` | PASS（全量命令 exit=0） |
| AC-006-2 | `InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh` | PASS（全量命令 exit=0） |
| AC-006-3 | `InstallScriptStaticTest.test_installer_has_no_ps7_only_apis` | PASS（全量命令 exit=0） |
| AC-007-1 | `InstallScriptTest.test_embedded_version_matches_repository_version` | PASS（全量命令 exit=0） |
| AC-007-2 | `InstallScriptStaticTest.test_readme_documents_resumable_slow_download / InstallScriptStaticTest.test_guide_documents_resumable_slow_download` | PASS（全量命令 exit=0） |
| AC-007-3 | `python -m unittest discover -s tests -v` | PASS（全量命令 exit=0） |
| 代理补充 | `InstallScriptTest.test_download_passes_explicit_proxy_to_curl`、`InstallScriptTest.test_sdd_proxy_env_and_https_proxy_fallback`、`InstallScriptTest.test_explicit_proxy_overrides_environment`、`InstallScriptTest.test_no_proxy_keeps_curl_call_unchanged`、`InstallDownloadTimeoutIntegrationTest.test_explicit_proxy_installs_through_local_forward_proxy`、`InstallDownloadTimeoutIntegrationTest.test_sdd_proxy_env_installs_through_local_forward_proxy` | PASS |

## Testing

### SPEC-REQ-013 执行证据

- 以下命令来自 `docs/specs/SPEC-REQ-013/verification-evidence.jsonl`（run_id：`20261216T093830735005-492`，最近一次验证运行）。

| 命令 | 退出码 | 耗时(ms) | 完成时间 |
| --- | ---: | ---: | --- |
| `python -m unittest discover -s tests -v` | 0 | 1137075 | 2026-12-16T09:57:27+08:00 |

#### 测试定位

以下映射来自 `docs/specs/SPEC-REQ-013/tasks.md` 的 AC—Task—测试表，并在本次全量命令中实际执行：

- AC-001-1：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1`
- AC-001-2：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_server_ignoring_range_returns_complete_file`
- AC-001-3：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh`
- AC-002-1：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_timeout_keeps_partial_file`
- AC-002-2：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_connection_reset_retries_and_resumes`
- AC-002-3：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_404_returns_false_and_removes_partial`
- AC-002-4：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed`
- AC-003-1：`tests/test_install_script.py::InstallScriptTest.test_default_budget_and_attempt_cap`
- AC-003-2：`tests/test_install_script.py::InstallScriptTest.test_timeout_sec_override_total_budget`
- AC-003-3：`tests/test_install_script.py::InstallScriptTest.test_attempt_timeout_env_override_and_precedence`
- AC-003-4：`tests/test_install_script.py::InstallScriptTest.test_remaining_budget_truncates_attempt`
- AC-004-1：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_slow_download_prints_progress`
- AC-004-2：`tests/test_install_script.py::InstallScriptTest.test_progress_format_unknown_total`
- AC-005-1：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_valid_zip_passes_validation`
- AC-005-2：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_invalid_zip_is_removed`
- AC-005-3：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_partial_file_resumes_into_valid_zip`
- AC-006-1：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_windows_powershell_5_1`
- AC-006-2：`tests/test_install_script.py::InstallDownloadTimeoutIntegrationTest.test_range_server_resumes_under_budget_pwsh`
- AC-006-3：`tests/test_install_script.py::InstallScriptStaticTest.test_installer_has_no_ps7_only_apis`
- AC-007-1：`tests/test_install_script.py::InstallScriptTest.test_embedded_version_matches_repository_version`
- AC-007-2：`tests/test_install_script.py::InstallScriptStaticTest.test_readme_documents_resumable_slow_download / InstallScriptStaticTest.test_guide_documents_resumable_slow_download`
- AC-007-3：`python -m unittest discover -s tests -v`
- 代理参数补充回归：`InstallScriptTest.test_download_passes_explicit_proxy_to_curl`、`InstallScriptTest.test_sdd_proxy_env_and_https_proxy_fallback`、`InstallScriptTest.test_explicit_proxy_overrides_environment`、`InstallScriptTest.test_no_proxy_keeps_curl_call_unchanged`、`InstallDownloadTimeoutIntegrationTest.test_explicit_proxy_installs_through_local_forward_proxy`、`InstallDownloadTimeoutIntegrationTest.test_sdd_proxy_env_installs_through_local_forward_proxy`
#### 证据文件

- `docs/specs/SPEC-REQ-013/verification.md`
- `docs/specs/SPEC-REQ-013/verification-evidence.jsonl`
- `docs/specs/SPEC-REQ-013/gates.md`
- `sdd/reports/SPEC-REQ-013/gate0-report.md`
- `sdd/reports/SPEC-REQ-013/gate1-report.md`
- `sdd/reports/SPEC-REQ-013/gate2-report.md`
- `sdd/reports/SPEC-REQ-013/gate3-report.md`
- `sdd/reports/SPEC-REQ-013/gate4-report.md`
- `sdd/reports/SPEC-REQ-013/gate5-report.md`
