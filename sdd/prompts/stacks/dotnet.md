# .NET / C# 技术栈补充

## 验证方式

- 跑 `dotnet test`；单个测试项目可用 `dotnet test path/to/Project.Tests.csproj --filter FullyQualifiedName~ClassName`。
- 用 `dotnet build` 检查编译；有格式或分析器配置时跑 `dotnet format --verify-no-changes` 或项目声明的 analyzers。
- 集成测试依赖数据库/容器时，复用项目现有 fixture，不要临时改生产连接串。

## 目录约定

- 解决方案 `.sln` 下按项目拆分；源码在项目目录，测试项目通常以 `.Tests` 结尾。
- 遵循现有命名空间和项目引用方向；不要让 API/UI 项目反向引用测试或基础设施实现。
- 配置放 `appsettings.json` / `appsettings.<Environment>.json`，密钥用用户机密或环境变量。

## 易错点

- 异步方法不要用 `.Result` / `.Wait()` 阻塞；测试要 `await`。
- `IDisposable` / `IAsyncDisposable` 资源要释放；`HttpClient` 用工厂或复用。
- 可空引用类型警告要处理，不要用 `!` 掩盖真实空值。
- EF Core 查询注意 N+1、跟踪行为和迁移顺序。
- 修改公共 DTO 或 API 时同步契约、版本和序列化测试。
