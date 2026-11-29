---
id: CONV-0001
type: convention
scope: ["sdd/scripts/sdd.py", "tests/test_sdd.py"]
source: SPEC-DEVTOOLS-002#FR-003
verified_at: 2026-11-29
status: active
supersedes: null
---

## context_bundle 只按 scope 注入，不整份注入索引

`sdd resume` / `sdd next` 生成 `context_bundle` 时，只把匹配当前 Task 路径的
`sdd/context/conventions` 与 `sdd/context/pitfalls` 条目放进 `recall` 字段，
`sdd/context/index.md` 本身不进 bundle。索引只用于人浏览和 `recall check` 对比。

**证据**：`sdd/scripts/sdd.py:5395`（`build_context_bundle`）
**失效条件**：需要跨仓语义检索，或 context 条目不再用仓库相对 glob 表达范围时重新评估。
