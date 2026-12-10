# 需求上下文

- Work item: `SDD-GH-108`
- Issue: https://github.com/RyanBrainNew/sdd-kit/issues/108

## 原始需求

1.4 MB 的 release 资产在 2–10 KB/s 网络下每次重试都从 0 开始，现有 60 秒超时使安装永远无法完成。
需要断点续传、保留部分文件、默认 300 秒总预算、每 10 秒进度、下载后 zip 校验，并保持 PowerShell 5.1 兼容。

## 调研事实

- `install.ps1` 当前通过 curl `-o` 下载；`Save-KitArchive` 在超时、连接失败和 helper 异常时删除目标文件。
- 当前 `-TimeoutSec` 默认 60 秒，同时被当作总预算并截断单次 `--max-time`；`-MaxAttempts` 默认 3。
- `Invoke-CurlDownload` 只解析退出码与 `HTTP_CODE`，没有 Range 请求、进度采样或下载后 zip 校验。
- 0.15.11 已有 `Test-ZipHeader`、两参 `[IO.Compression.ZipFile]::ExtractToDirectory` 和 PS 5.1 zip 安装回归。
- `tests/test_install_script.py` 已有 mock curl、真实慢速 body 超时测试和 pwsh/PS 5.1 双运行时辅助函数；尚无 Range 续传服务器。
- CI `.github/workflows/tests.yml` 在 Ubuntu 跑 Python 测试，在 Windows 用 pwsh 与 powershell 跑 zip 安装。
- 版本源为 `sdd/VERSION`、`pyproject.toml` 和安装器 `$script:EmbeddedVersion`，三者必须一致；受保护文件变更后需 `python -m sdd manifest --write`。
