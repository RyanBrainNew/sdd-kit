# 慢网安装断点续传设计文档（Design）

## 1. 元数据

| 项 | 内容 |
|---|---|
| Spec ID | SPEC-REQ-013 |
| 关联Spec | `docs/specs/SPEC-REQ-013/spec.md` |
| 作者 | SDD Agent |
| 创建日期 | 2026-12-10T14:34:05+08:00 |
| 状态 | Draft |
| 评审人 | 自动门禁 G2（无风险标签） |

## 2. 设计目标

- 核心问题：低带宽下单次 60 秒下载不完 1.4 MB 资产，现有失败路径删除目标文件，重试永远从 0 开始。
- 设计范围：`install.ps1` 的 HTTP 下载、失败分类、预算、进度、zip 校验、稳定缓存位置；对应 Python 回归测试；README/GUIDE、版本与 manifest。
- 非设计范围：Release 构建、GitHub 发布流程、非 Windows 安装路径、并行分段下载、SDD 状态机。

## 3. 方案概述

- 高层方案：沿用 curl 作为唯一下载执行器；每次请求带 `--continue-at -` 和目标文件，curl 自动发送 Range。PowerShell 通过 `System.Diagnostics.Process` 异步启动 curl，轮询目标文件长度实现每 10 秒进度，同时解析 `-D` 头文件中的 `Content-Length` / `Content-Range` 得到百分比。失败时不删除目标文件；404、校验失败才删除。
- 关键决策：
  1. 下载文件从每次运行的唯一临时目录移到稳定的临时缓存目录，并按 URL 哈希命名，保证脚本重跑可续传且不同 Ref/URL 不串包。
  2. 总预算与单次尝试分离：`-TimeoutSec`/`SDD_DOWNLOAD_TIMEOUT` 控制总预算，默认 300；新增 `-AttemptTimeoutSec`/`SDD_DOWNLOAD_ATTEMPT_TIMEOUT` 控制单次尝试，默认 60，便于测试和极端网络调优。
  3. 进度输出由 PowerShell 轮询文件长度产生，不依赖 curl 的终端进度条，因此重定向日志时仍可见。
  4. 下载后使用 `[IO.Compression.ZipFile]::OpenRead` 只读打开中央目录，不依赖 `Expand-Archive`，兼容 PS 5.1。
  5. 服务器忽略 Range 返回 200 时，按完整响应覆盖重下，避免旧字节与完整内容拼接。
- 方案对比：
  - `Invoke-WebRequest`：无法可靠中断响应体，且不保留部分文件，放弃。
  - curl 自带 `--progress-bar`：重定向/CI 中不输出，且无法在 PowerShell 中统一成 `[sdd]` 日志，放弃。
  - `Start-Job` 包 curl：PS 5.1 作业启动慢、参数传递与退出码处理复杂，放弃。
  - `System.Diagnostics.Process`：PS 5.1 可用、可轮询文件长度、可捕获退出码，采用。

## 4. Spec覆盖关系

| FR/AC | 设计章节/模块 | 实现方式 | 验证方式 |
|---|---|---|---|
| FR-001 / AC-001-1 | 5.2 `Invoke-CurlDownload` | `--continue-at -` + `-o` 目标文件；已有 N 字节时 curl 发送 `Range: bytes=N-` | Range 慢速服务器记录请求范围并比对最终字节 |
| FR-001 / AC-001-2 | 5.2 `Invoke-CurlDownload`、5.3 `Save-KitArchive` | 退出码 33 且 HTTP 200 时不带续传参数重试一次；200 响应覆盖写入 | 忽略 Range 的 200 服务器回归 |
| FR-001 / AC-001-3 | 5.3 `Save-KitArchive` | 失败后目标文件保留；下一轮从当前长度继续 | 多轮 2 秒单次超时、慢速服务器最终完成 |
| FR-002 / AC-002-1 | 5.3 `Save-KitArchive` | `Invoke-CurlDownload` 不清理目标；仅上层按错误类型处理 | 慢响应体单轮超时后断言文件存在且长度大于 0 |
| FR-002 / AC-002-2 | 5.3 `Save-KitArchive` | 可重试错误保留文件，预算耗尽后抛错并附离线指引 | 连接中断重试；预算耗尽快照 |
| FR-002 / AC-002-3 | 5.3 `Save-KitArchive` | HTTP 404 专用分支删除目标并返回 `$false` | 本地 404 服务器回归 |
| FR-002 / AC-002-4 | 5.2 `Test-ZipArchive`、5.3 | 校验失败删除目标并 `Stop-Install` | 非 zip 内容下载完成回归 |
| FR-003 / AC-003-1 | 5.1 参数与会话变量 | `TimeoutSec` 默认 300；`AttemptTimeoutSec` 默认 60；每轮 `min(attempt, remaining)` | 静态源码与 dot-source 变量断言 |
| FR-003 / AC-003-2 | 5.1、5.3 | 显式 `-TimeoutSec` 覆盖总预算并截断单次尝试 | mock curl 记录 `--max-time` |
| FR-003 / AC-003-3 | 5.1 | 显式参数优先；无显式参数时读取并校验环境变量 | 参数/环境变量组合单元测试 |
| FR-003 / AC-003-4 | 5.3 | 每次尝试前按 deadline 计算剩余秒数 | 短预算 mock 断言最后一次 `--max-time` |
| FR-004 / AC-004-1 | 5.2 `Write-DownloadProgress` | 每 10 秒轮询文件长度；头文件提供总大小时输出百分比 | 进度格式化单元测试 + 慢速服务器输出断言 |
| FR-004 / AC-004-2 | 5.2 `Format-DownloadProgress` | 总大小未知时只输出字节数，不输出百分比 | 直接调用格式化函数 |
| FR-005 / AC-005-1 | 5.2 `Test-ZipArchive` | `OpenRead` 成功即通过，文件保留 | 有效 zip 静态服务器回归 |
| FR-005 / AC-005-2 | 5.3 `Save-KitArchive` | 校验异常删除文件并报“zip validation failed” | 损坏 zip 回归 |
| FR-005 / AC-005-3 | 5.2/5.3 | 续传后重新校验；成功后不删除 | 部分文件续传为有效 zip 回归 |
| FR-006 / AC-006-1 | 6.2 测试 | 同一 Range 回归在 `powershell.exe` 运行 | 本地 Windows PowerShell 5.1 集成测试 |
| FR-006 / AC-006-2 | 6.2 测试 | 同一 Range 回归在 `pwsh` 运行 | 本地 PowerShell 7 集成测试 |
| FR-006 / AC-006-3 | 8 兼容性 | 不使用 PS 7 专属 API；zip 只用两参 `ExtractToDirectory` | 静态源码断言 |
| FR-007 / AC-007-1 | 9 版本与发布 | 三处版本同步为 0.15.12；`sdd manifest --write` | 单元测试 + manifest 校验 |
| FR-007 / AC-007-2 | 7 文档 | README/GUIDE 增加慢网、续传、保留、清理、预算说明 | 文档断言 + 人工评审 |
| FR-007 / AC-007-3 | 6 验证 | 全量单测、verify-core、verify-agent、CI check | 本地与 CI 门禁 |

## 5. 系统架构

### 5.1 架构图

```mermaid
flowchart TD
    A[install.ps1 参数解析] --> B[稳定的 URL 哈希缓存 zip]
    B --> C[Save-KitArchive 总预算循环]
    C --> D[Invoke-CurlDownload]
    D --> E[curl --continue-at -]
    E --> F[目标 zip 追加字节]
    D --> G[轮询文件长度 / 头文件]
    G --> H[每 10 秒进度输出]
    C --> I{退出码/HTTP}
    I -->|404| J[删除 zip，返回 false]
    I -->|超时/断连| K[保留 zip，下一轮续传]
    I -->|成功| L[Test-ZipArchive]
    L -->|通过| M[解压并安装]
    L -->|失败| N[删除 zip 并报错]
```

### 5.2 模块划分

| 模块/服务 | 职责 | 输入 | 输出 | 依赖 |
|---|---|---|---|---|
| 参数解析 | 解析 Repo/Ref/预算/尝试次数/超时覆盖 | 命令行与环境变量 | `$script:Download*` 变量 | PowerShell 5.1 |
| `Get-CurlCommand` | 定位 curl.exe 或 `SDD_CURL` | 环境 | curl 可执行路径 | curl |
| `Invoke-CurlDownload` | 启动 curl、续传、进度、捕获退出码与 HTTP 码 | URL、目标文件、单次超时 | 退出码、HTTP 码、输出、已下载长度 | curl、.NET Process |
| `Test-ZipArchive` | 只读打开 zip 中央目录 | zip 路径 | `$true`/`$false` | `System.IO.Compression.FileSystem` |
| `Save-KitArchive` | 总预算循环、失败分类、重试、校验 | URL、目标文件 | `$true`/`$false`/抛错 | 上述模块 |
| 缓存定位 | 按 URL 哈希生成稳定目标路径 | URL | 缓存 zip 路径 | 临时目录 |
| 安装主流程 | 候选 URL 回退、解压、复制、PATH | 下载结果 | 已安装 sdd | 既有逻辑 |

### 5.3 模块间交互

`Save-KitArchive` 每轮调用 `Invoke-CurlDownload`。后者启动 curl 后立即返回一个可轮询的进程对象；在等待期间每 250 ms 读取目标文件长度，每 10 秒调用 `Write-DownloadProgress`，并从 `-D` 头文件解析总大小。curl 退出后返回结构化结果。`Save-KitArchive` 依据 HTTP 404、退出码、可重试性和剩余预算决定清理、续传或失败。成功后调用 `Test-ZipArchive`，失败则删除并抛出安装错误。主流程为每个候选 URL 使用独立的缓存文件名，404 时回退到下一个 URL。

## 6. 数据模型

- 实体定义：临时目标 zip 文件；稳定缓存目录中按 URL SHA-256 前缀命名的 zip；每次尝试的临时响应头文件。
- 数据库变更：不涉及。
- 事务边界：不涉及；下载文件不是业务数据，只有完整且校验通过的 zip 进入解压。
- 迁移方案：不涉及；旧版本遗留的唯一临时目录由原 finally 清理，新缓存为新增路径。

## 7. 接口契约

| 方法 | 路径 | 描述 | 归属AC |
|---|---|---|---|
| HTTP GET | 任意 zip URL | 带 `Range: bytes=N-` 续传；支持时 206，不支持时 200 | AC-001-1；AC-001-2 |
| CLI | `-TimeoutSec` / `SDD_DOWNLOAD_TIMEOUT` | 总预算，默认 300 秒，范围 1–3600 | AC-003-1 至 AC-003-3 |
| CLI | `-AttemptTimeoutSec` / `SDD_DOWNLOAD_ATTEMPT_TIMEOUT` | 单次尝试，默认 60 秒，范围 1–600 | AC-003-1；AC-003-4 |
| CLI | `-MaxAttempts` / `SDD_DOWNLOAD_ATTEMPTS` | 最大尝试次数，保持 1–5 | AC-002-2 |

- 请求/响应结构：curl 参数 `-sS -L -f --connect-timeout <min(10, attempt)> --max-time <attempt> --continue-at - -D <headers> -o <dest> -w "HTTP_CODE:%{http_code}" <url>`。
- 错误码：404 返回 `$false`；超时/连接错误保留文件并可重试；预算耗尽抛错；校验失败删除文件并抛错。
- 兼容性：参数新增不改变既有参数语义；`-TimeoutSec` 从“总预算兼单次”变为“总预算”，单次默认值由新参数控制。
- 契约文件：不涉及。

## 8. 认证、授权、幂等与安全

- 认证：不涉及；沿用 GitHub 公共 Release URL。
- 授权：不涉及。
- 幂等：重复运行同一 URL 会从同一缓存 zip 续传；成功后可删除缓存，失败保留。
- 敏感数据：不记录 URL 查询参数中的令牌；仅输出 URL 本身（与现有行为一致）。
- 审计：不涉及；安装日志输出尝试次数、预算、错误类型和缓存路径。

## 9. 关键决策ADR

- 引用：`docs/specs/SPEC-REQ-013/decisions.md`
- 判断依据：复用 curl 的 Range 实现比在 PowerShell 中手工拼接 HTTP 更可靠；稳定缓存与 URL 哈希是跨运行续传的必要条件；Process 轮询是 PS 5.1 下同时获得硬超时与可见进度的最小方案。

## 10. 非功能需求设计

- 性能设计：续传只请求剩余字节；进度轮询间隔 250 ms、输出间隔 10 秒；头文件只在尝试内解析。
- 可用性设计：失败错误包含总预算、尝试次数、错误类型、URL、保留的部分文件路径和 `-SourcePath` 离线指引。
- 可观测性：每轮输出 `attempt x/y, timeout Ns, resume from M bytes`；运行中输出 `Download progress: ...`；结束输出大小与耗时。

## 11. 依赖与风险

| 风险/依赖 | 影响 | 缓解措施 | 负责人 |
|---|---|---|---|
| GitHub CDN 不支持 Range | 续传退化为完整重下 | 检测 HTTP 200/206；200 时覆盖重下，保证文件正确 | 安装器维护者 |
| 缓存 zip 与当前 URL 不匹配 | 续传出坏包 | 缓存文件名使用 URL SHA-256；校验失败删除 | 安装器维护者 |
| 并发安装写同一缓存 | 文件交错 | 文件名包含 URL 哈希；校验失败可恢复；并发不在本需求范围 | 安装器维护者 |
| PS 5.1 没有 .NET Core API | 脚本运行失败 | 仅使用 .NET Framework 4.x API，CI/本地双运行时回归 | 测试维护者 |
| 慢速测试耗时过长 | CI 超时 | 测试用 1 KB/200 ms 与 2 秒单次尝试，总预算 15–20 秒；Windows job 放宽到 15 分钟 | 测试维护者 |
| 响应头解析不到总大小 | 无百分比 | 降级为字节数输出 | 安装器维护者 |

## 12. 回滚方案

- 触发条件：新下载逻辑导致安装普遍失败或 CI 双运行时回归无法稳定通过。
- 回滚步骤：将 `install.ps1` 回退到 0.15.11 的 `Invoke-CurlDownload`/`Save-KitArchive` 实现，保留版本与 manifest 回退；删除新增缓存定位逻辑。
- 数据恢复：不涉及；临时缓存可安全删除。

## 13. 验收标准

- [x] 技术方案覆盖全部适用 FR 和 AC。
- [x] 接口契约已检查格式、引用和项目约束。
- [x] 数据模型、迁移和回滚方案完整或已明确不涉及。
- [x] 认证、授权、幂等、敏感数据和审计方案完整。
- [x] 风险、缓解措施和回滚方案已明确。

## 14. 变更历史

| 日期 | 版本 | 变更内容 | 作者 |
|---|---|---|---|
| 2026-12-10T14:34:05+08:00 | 1.0.0 | 初始版本 | SDD Agent |
