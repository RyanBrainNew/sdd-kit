# Java / JVM 技术栈补充

## 验证方式

- Maven 项目跑 `mvn test`；单个测试可用 `mvn -q -Dtest=ClassNameTest test`。
- Gradle 项目跑 `./gradlew test`，Windows 使用 `gradlew.bat test`；构建用 `mvn package` 或 `./gradlew build`。
- 有 checkstyle、spotbugs、jacoco 配置时跑对应校验；不要只跑单元测试。
- 集成测试和单元测试分开跑；数据库相关测试优先复用项目现有 Testcontainers/H2 配置。

## 目录约定

- 保持 Maven/Gradle 标准布局：`src/main/java`、`src/main/resources`、`src/test/java`、`src/test/resources`。
- 按现有包结构放 Controller、Service、Repository；不要跨层直接访问持久化实现。
- 配置放现有 `application.yml` / `application.properties` 或 profile，不要新增平行配置根。

## 易错点

- `@Transactional` 放在正确的 service 方法上；注意自调用导致事务失效。
- 空值、异常映射、幂等、并发和重复提交要显式处理。
- 输入校验、鉴权和越权检查不能只靠前端。
- 日志不要输出密钥、令牌和完整个人数据。
- 修改实体字段时同步迁移脚本、序列化兼容和测试数据。
