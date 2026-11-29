# SDD Context

这个目录放“AI 需要知道、但代码里不一定显式写出来”的系统事实。
`sdd_context` MCP 工具会读取这里的 Markdown/YAML/JSON，并和当前 spec 的
`context.md` 一起返回；`resume` 的 `context_bundle` 只按 scope 取 top-N 条目。

## 目录职责

```text
sdd/context/
  services.yaml              # 服务目录、负责人、依赖、测试/启动命令
  services/*.md              # 每个服务一页卡
  contracts/                 # OpenAPI、protobuf、事件 schema
  adr/                       # 仍然约束代码的 ADR
  glossary.md                # 领域术语
  conventions/               # 跨 spec 的技术约定
  pitfalls/                  # 必须带触发条件/症状/正确做法的踩坑
  index.md                   # 工具生成，禁止手写
```

业务规则不进 context。FR/AC 和业务规则只放 `docs/specs/`；context 条目最多写一句
结论，再用 `source` 指向 spec、PR、commit 或 `retro YYYY-MM-DD`。技能和工具用法归
`skills/`，不要混进来。

## 条目格式

Markdown + YAML front-matter：

```markdown
---
id: CONV-0001
type: convention        # convention | pitfall
scope: ["src/**", "tests/**"]
source: SPEC-REQ-003#AC-2
verified_at: 2026-11-29
status: active          # active | stale | superseded
supersedes: null
---

## 统一响应格式

所有 HTTP 接口返回 Result<T>，包含 code / message / data。
**证据**：`src/api/response.py:12`（SPEC-REQ-003 引入）
**失效条件**：接入 gRPC 或 GraphQL 时重新评估。
```

硬规则：

- `source` 与 `scope` 必填；缺一条 `sdd recall check` 报错并非零退出；
- `scope` 是仓库相对 glob，多仓/多模块场景下 A 仓的约定不能注入到 B 仓；
- `id` 用 `CONV-NNNN` / `PIT-NNNN`，`type` 必须与目录一致；
- pitfall 必须写清触发条件、症状和正确做法，只写结论三个月后没人看得懂；
- 条目只写“仍会影响下一次改动”的内容，写历史不算沉淀。

## 三个命令

```powershell
python -m sdd recall harvest --spec SPEC-ORDER-001          # 默认只输出候选
python -m sdd recall harvest --spec SPEC-ORDER-001 --write  # 人确认后落盘，按 id 幂等
python -m sdd recall check                                  # schema/source/stale/index
python -m sdd recall list                                   # 浏览条目
```

`harvest` 是纯规则提取，从 spec delta、`gates.md`、`state.json` 的 reworks、
`review-findings.json` 和 Spec 约束里抽候选，不调用 LLM。默认预览，`--write` 才落盘；
已存在的 id 不覆盖，冲突会列出。

`check` 重新生成并比对 `index.md`；手改索引会失败。`source` 指向的 Spec 在
`verified_at` 之后有变更时，该条目标为 `stale` 并列出清单。`merge` 前的 CI Gate
会调用同一个 `check`，失败不允许归档。

## 真实样例

convention（`conventions/CONV-0001-example.md`）：

```markdown
---
id: CONV-0001
type: convention
scope: ["sdd/scripts/sdd.py", "tests/test_sdd.py"]
source: SPEC-DEVTOOLS-002#FR-003
verified_at: 2026-11-29
status: active
supersedes: null
---

## context_bundle 只按 scope 注入

只把匹配当前 Task 路径的条目放进 `recall`，不注入整份 `index.md`。
**证据**：`sdd/scripts/sdd.py:5395`
**失效条件**：需要跨仓语义检索时重新评估。
```

pitfall（`pitfalls/PIT-0001-example.md`）：

```markdown
---
id: PIT-0001
type: pitfall
scope: ["sdd/scripts/sdd.py", "tests/test_evolution.py"]
source: SPEC-DEVTOOLS-002#AC-003-3
verified_at: 2026-11-29
status: active
supersedes: null
---

## 空 context_bundle 字段漂移

- 触发条件：给 empty_context_bundle() 增加字段，却只改任务态分支。
- 症状：没有当前 Task 时 bundle 缺少新字段，schema 断言失败。
- 正确做法：空态、任务态和测试断言一起改。

**证据**：`sdd/scripts/sdd.py:5038`
```

`*.example.md` / `*-example.md` 只作填写样例，不参与 `check` 和注入。

不要为历史而写历史。只记录仍会影响下一次改动的边界、契约和决策。
