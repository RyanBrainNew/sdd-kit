# C / C++ 技术栈补充

## 验证方式

- CMake 项目跑 `cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure`。
- 有 Makefile 时用 `make test` 或项目声明的目标；构建产物不要提交。
- 启用项目现有 sanitizer 和警告级别；至少跑目标测试和全量测试。

## 目录约定

- 头文件与实现按现有 `include/`、`src/` 布局放；公共头文件不要暴露实现细节。
- 测试放 `tests/` 或现有测试目录；CMake 目标命名与目录保持一致。
- 第三方依赖通过现有包管理（vcpkg、conan、FetchContent）引入，不要复制源码进仓库。

## 易错点

- 内存与生命周期：RAII、所有权、悬垂引用、double free、越界访问。
- 未定义行为：有符号溢出、未初始化变量、越界迭代器、数据竞争。
- 异常安全与错误码路径要一致；不要混用两套错误处理。
- 跨平台：路径分隔符、大小写敏感、编译器差异和 ABI。
- 修改公共头文件时同步所有调用方并跑完整构建。
