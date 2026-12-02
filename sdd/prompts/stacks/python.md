# Python 技术栈补充

## 验证方式

- 以项目现有配置为准：`pyproject.toml` 的 `[tool.pytest.ini_options]`、`pytest.ini`、`tox.ini`、`noxfile.py`。
- 探测到 pytest 时跑 `python -m pytest -q`；只有 `tests/` 而无 pytest 配置时可能是 `python -m unittest discover -s tests -v`，以 `test_commands` 为准。
- 先跑目标测试，例如 `python -m pytest tests/test_order.py -q`，再跑全量测试。
- 存在 ruff、black、mypy、flake8、isort 配置时，跑对应的 lint/typecheck，不要只跑测试。

## 目录约定

- 实现放在现有 `src/<package>/` 或项目声明的包目录，测试放在 `tests/`、`test/`；不要新建与现有包并行的第二套源码树。
- `pyproject.toml` 的包名、入口点和实际目录保持一致；新增模块时同步更新 `__init__.py`。
- 数据文件、迁移脚本和配置放在项目既有目录，路径用 `pathlib.Path` 拼接。

## 易错点

- 不要吞掉异常上下文；重新抛出时使用 `raise ... from err`。
- 文件、锁、数据库连接和子进程用上下文管理器释放，失败路径也要清理。
- 读写文件显式指定 `encoding="utf-8"`，不要依赖平台默认编码。
- 避免可变默认参数、模块级可变状态和隐式全局缓存，否则测试之间会串扰。
- 修改 dataclass、函数签名或异常类型时，同步更新调用方、类型检查和文档。
