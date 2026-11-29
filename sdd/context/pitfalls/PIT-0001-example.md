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

- 触发条件：给 `empty_context_bundle()` 增加字段，却只改任务态分支。
- 症状：没有当前 Task 时 `context_bundle` 缺少新字段，`resume --json` 的
  schema 断言失败，Agent 还会把缺失字段误判成“无内容”。
- 正确做法：新增 bundle 字段时同时改 `empty_context_bundle()`、任务态分支和
  `tests/test_evolution.py` 的 schema 断言，保证空态与任务态字段一致。

**证据**：`sdd/scripts/sdd.py:5038`（`empty_context_bundle`）
