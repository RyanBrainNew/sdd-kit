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

## 3. 结果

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

<!-- TODO: 每个 AC 一行，写 AC -> 测试/证据映射。 -->

| AC | 测试/证据 | 结果 |
|---|---|---|
| AC-001-1 | 待填写 | 待填写 |

## 6. Gate 5 结论

<!-- TODO: 填 PASS 或 FAILED，并说明残余风险。 -->

待填写。
