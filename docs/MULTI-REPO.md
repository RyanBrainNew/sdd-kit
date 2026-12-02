# 多仓 M-01：`repos.yaml` schema 与校验

M-01 是 L2 必达的多仓专项，只适用于多仓项目。单仓项目不创建
`repos.yaml`，整条 M-01 不适用。

## 1. 命令

```powershell
# 显式校验六条规则与 Change-Set
python -m sdd repos check --json

# 并入 CI 的 artifact 检查；没有 Spec 时也会校验 repos.yaml
python -m sdd check --all --stage ci --check-git

# 生成模板与 FEAT-MAP 骨架
python -m sdd init --multi-repo

# 多仓目录结构但没有 repos.yaml 时给出 warning
python -m sdd doctor
```

## 2. schema（v1）

```yaml
version: 1
project: "<研发云项目 ID>"
source: workitem            # workitem | repo —— PRD 权威源模式
prd: docs/prd-index.md      # source=workitem 时只允许索引；source=repo 时指向治理仓 prd.md
governance_repo: ORDER-GOV

repos:
  - id: ORDER-GOV          # 全域唯一前缀，FEAT/Spec/CS 编号都用它
    role: governance        # governance | business
    topology: multi-repo    # single | monorepo | multi-repo
    path: .
    owners: ["@alice"]
    allow_business_code: false

  - id: ORDER-API
    role: business
    path: ../order-api
    specs_root: docs/specs
    contracts:              # 只读引用，不允许在本仓存副本
      - ../contracts/openapi.yaml
    exempt: null

  - id: ORDER-LEGACY
    role: business
    path: ../order-legacy
    exempt:
      reason: "8.2 条件：模块独立演进且合入权自治"
      approved_by: "@architect"
      at: "2026-12-01"
      acknowledgment: "架构师/技术负责人知悉留痕"

feat_map: docs/specs/FEAT-MAP.md   # 常驻工件：FEAT → repo → Spec 的映射表
change_set:
  prefix: CS
  trailer: "Change-Set:"           # 跨仓批次 commit trailer
```

字段说明：

- `version` 固定为 `1`；`project` 是研发云项目 ID，不是目录名兜底。
- `source` 只能是 `workitem` 或 `repo`。`workitem` 时 PRD 全文留在工作项系统，
  `prd` 只指向索引；`repo` 时 `prd` 必须指向治理仓里的 `prd.md`。
- `repos[].id` 是全域唯一前缀，Spec/FEAT 编号使用它（允许使用完整 repo id，
  或 repo id 的域前缀，例如 `ORDER-API` 对应 `SPEC-ORDER-001`）。
- `repos[].role` 只能是 `governance` / `business`；`topology` 只能是
  `single` / `monorepo` / `multi-repo`。
- `repos[].contracts` 的每一项是仓外相对路径（只读引用）或指向治理仓的
  符号链接。**不允许把契约内容复制进业务仓。**
- `repos[].exempt` 为 `null` 表示不豁免；非空时必须写 `reason`，并建议保留
  `approved_by` / `at` / `acknowledgment` 留痕。
- `feat_map` 是常驻工件，每个 FEAT 至少指向一个 repo 与一个 Spec。
- `change_set.prefix` 默认 `CS`，`change_set.trailer` 默认 `Change-Set:`。

### 8.2 豁免枚举

本仓库没有《SDD开发规范》原文，**8.2 的豁免枚举待原文确认**。当前实现只校验
`exempt.reason` 非空和字段类型，不硬编码 8.2 的枚举值；等规范原文确认后再收紧。

## 3. 六条判定规则

`sdd repos check` 逐条执行；任一条失败都会非零退出。`sdd check --all` 会先跑同一组
规则，把结果放进 `repos` 字段，再逐 Spec 跑原有 artifact 检查。

| 规则 | 判定方式 | 失败示例 |
|---|---|---|
| 引用已登记 | 读取每个 Spec 的 `repos:` 字段（表格行或 `repos:` 行），其中每个 id 必须出现在 `repos.yaml` | `repos: ORDER-PAY` 但只登记了 `ORDER-API` |
| 治理仓干净 | `role: governance` 且 `allow_business_code: false` 的仓，在 `sdd/`、`docs/` 之外不得出现扩展名白名单内的源码文件 | 治理仓根目录出现 `src/main.py` |
| 契约不复制 | `contracts` 指向仓外路径或符号链接时视为只读引用；指向仓内时，必须与治理仓源文件内容哈希一致，否则报“复制副本” | 业务仓 `contracts/openapi.yaml` 与治理仓版本内容不同 |
| PRD 单源 | `source=workitem` 时任何登记仓都不得有 `prd.md` 正文；`source=repo` 时治理仓必须有 `prd.md`，其他仓不得有 | `source=workitem` 却提交了 `docs/prd.md` |
| FEAT 映射存在 | `feat_map` 文件存在；每个 FEAT 行至少有一个已登记 repo 和一个合法 Spec 编号（可带路径） | 行里只有 FEAT，Repo 或 Spec 为空 |
| 编号前缀 | 所有 Spec/FEAT 编号的域前缀必须匹配已登记 repo id；CS 编号必须是 `<prefix>-<yyyy>-<seq>` 或 `<prefix>-<repo>-<yyyy>-<seq>` | `SPEC-PAY-001` 但只登记了 `ORDER-*` |

补充说明：

- 治理仓扫描使用 `sdd/scripts/sdd_ext.py` 的同一份扩展名白名单，并跳过
  `.git`、`.sdd`、`node_modules`、构建产物等目录。
- 契约哈希使用 SHA-256；相同内容视为引用，内容漂移才报复制副本。
- `feat_map` 使用 Markdown 表格，列为 `FEAT | Repo | Spec`。

## 4. Change-Set（跨仓批次）

当一次变更同时修改多个已登记仓时，commit message 必须带：

```text
Change-Set: CS-2026-001
```

- `sdd report` 在检测到交付分支跨多个已登记仓时要求该 trailer；
- `commit-msg` hook 在暂存区跨多个登记仓时要求该 trailer；
- `sdd repos check` / `sdd check --all` 校验同一批次（merge-base 到 HEAD）
  内所有相关 commit 的 CS 号一致，并校验格式与前缀；
- trailer 名称与前缀来自 `repos.yaml` 的 `change_set`，不要写死在项目脚本里。

多仓但各自独立 Git 仓库时，单个 commit 只能看到本仓暂存区；跨仓一致性由治理仓
CI 上的 `sdd check --all` 汇总批次校验。

## 5. 模板与自洽

`python -m sdd init --multi-repo` 会生成：

- `repos.yaml`：完整的 v1 模板，含 governance/business 仓、拓扑、豁免留痕和
  `change_set`；
- `docs/specs/FEAT-MAP.md`：FEAT → Repo → Spec 表格骨架；
- 当 `--prd-mode repo` 时额外生成治理仓 `prd.md` 骨架。

模板生成后可直接通过 `sdd repos check`，不需要先补业务文件；项目再按实际仓 id、
路径和契约调整。

## 6. 与阶段、Gate 的关系

M-01 不新增 SDD 阶段，也不改变 G0–G5 语义。它只是 `check` 层面的仓库级校验：

- 单仓项目没有 `repos.yaml` → `sdd repos check` skipped，M-01 不适用；
- 多仓项目有 `repos.yaml` → 六条规则与 Change-Set 参与 `check --all`；
- 人工动作仍然只有 Spec 确认与交付确认，`sdd repos check` 不提供审批或豁免。
