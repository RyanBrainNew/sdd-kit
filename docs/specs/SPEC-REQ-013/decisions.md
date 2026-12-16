# 决策记录

> 记录实现过程中做出的关键取舍。没有就保持为空。

## Decisions

### ADR-001 使用 curl 续传与 PowerShell 进程轮询

- 决策：继续使用 curl 执行下载，每次带 `--continue-at -`；PowerShell 通过 `System.Diagnostics.Process` 异步等待并轮询目标文件大小。
- 背景：现有 `Invoke-WebRequest` 无法中断慢响应体；curl 自带进度条在重定向日志中不可见；`Start-Job` 在 PS 5.1 中启动慢且参数传递复杂。
- 选项：`Invoke-WebRequest`、curl 进度条、`Start-Job`、.NET Process。
- 结论：选择 .NET Process，因为 PS 5.1 可用、可捕获退出码与输出、可轮询文件长度。
- 影响：需要自行拼装进程参数并处理 .cmd/.ps1 测试替身；换来硬超时、续传和可见进度。

### ADR-002 稳定的 URL 哈希下载缓存

- 决策：下载目标从每次运行的唯一临时目录移到稳定临时缓存目录，按 URL SHA-256 前缀命名。
- 背景：仅在同一次脚本运行内保留部分文件，无法解决 1.4 MB 在 2 KB/s 下需要多轮运行的问题。
- 选项：保留在唯一临时目录、固定文件名、URL 哈希文件名。
- 结论：URL 哈希文件名可跨运行续传且避免不同 Ref/Repo 串包。
- 影响：失败后临时缓存会保留部分 zip；成功解压后删除，校验失败/404 删除。

## Blocked
