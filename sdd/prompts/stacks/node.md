# Node / TypeScript 技术栈补充

## 验证方式

- 以 `package.json` 的 `scripts` 为准：`npm test`、`npm run typecheck`、`npm run lint`、`npm run build`；pnpm/yarn 同理。
- 先跑目标用例，再跑全量；Jest 可用 `npm test -- path/to/file`，Vitest 可用 `npm test -- path/to/file` 或项目配置的过滤参数。
- 有 `tsconfig.json` 时必须跑 typecheck；前端或库变更还要跑 build，避免类型声明和产物不一致。
- 不要只跑 lint；测试与构建才是行为证据。

## 目录约定

- 按现有 `src/`、`app/`、`packages/`、`apps/` 布局放源码，不要自建平行目录。
- 测试遵循现有约定：与实现同目录的 `*.test.ts` / `*.spec.ts`，或 `tests/`、`__tests__/`。
- 修改 `package.json` 的 `main`、`module`、`exports`、`types` 时，同步构建配置和类型声明。

## 易错点

- 异步测试必须 `await` 或返回 Promise，否则测试会在断言前提前通过。
- 不要用 `any`、`@ts-ignore` 或关闭 `strict` 来掩盖类型错误；先修类型。
- React/Vue 状态更新注意异步竞态、effect 清理和重复提交。
- ESM/CJS 混用时检查 `package.json` 的 `type`、`import`/`require` 和文件扩展名。
- 不要提交 `node_modules`、`dist`、`coverage`；环境变量和密钥不要硬编码。
