# G0 需求侧准入报告

## 1. 元数据

| 项 | 内容 |
| --- | --- |
| Spec ID | SPEC-REQ-012 |
| 工作项 ID | SDD-GH-076 |
| 产品类型 | 传统产品 |
| 阶段 | REQUIREMENT |
| Gate | GATE_0 |
| 检查时间 | 2026-12-05T23:21:29+08:00 |
| 执行模式 | manual |
| 总体结果 | PASS |
| 告警数 | 0 |
| 审批 Spec 摘要 | `fe150e21195f250c06b2cb604b46cf215000e88c6f16f9e55c97c512c3a89956` |

## 2. 检查项

| 检查 ID | 检查项 | 级别 | 结果 | 证据 |
| --- | --- | --- | --- | --- |
| G0-01 | G0-01 工作项与 Spec 元数据一致 | required | PASS | work_item=SDD-GH-076 |
| G0-02 | G0-02 PRD 索引结构可解析 | required | PASS | source/updated/table parsed |
| G0-03 | G0-03 PRD 澄清标记为 0 | required | PASS | clarification markers = 0 |
| G0-04 | G0-04 FEAT 已登记且唯一 | required | PASS | feat=FEAT-014 |
| G0-05 | G0-05 FEAT 映射覆盖全部 FR/AC | required | PASS | 23 AC mapped |
| G0-06 | G0-06 范围声明可判定 | required | PASS | In-Scope / Out-of-Scope |
| G0-07 | G0-07 历史 Spec 兼容标注 | required | PASS | strict FEAT mapping |

## 3. AC 清单

| AC ID | 关联 Task | 状态 | 证据 |
| --- | --- | --- | --- |
| AC-001-1 | T-001 | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-001-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-001-3 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-001-4 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-002-1 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-002-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-002-3 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-003-1 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-003-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-003-3 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-004-1 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-004-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-004-3 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-004-4 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-004-5 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-005-1 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-005-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-005-3 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-006-1 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-006-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-006-3 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-007-1 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |
| AC-007-2 | - | DEFINED | `docs/specs/SPEC-REQ-012/spec.md` / `docs/specs/SPEC-REQ-012/verification.md` |

## 4. 产物

| 产物 | SHA-256 | 字节 |
| --- | --- | --- |
| `docs/specs/SPEC-REQ-012/spec.md` | `fe150e21195f250c06b2cb604b46cf215000e88c6f16f9e55c97c512c3a89956` | 16180 |

## 5. 证据与人工确认

- 执行证据：需求范围已确认，与 issue #76 一致（owner 在 Orca 对话确认代跑）
- 执行模式：manual
- 人工确认：已确认
- 确认人：linjinlong <fflinjinlong@chinatelecom.cn>

## 6. 问题与建议

| 级别 | 问题 |
| --- | --- |
| PASS | 无阻断问题。 |
