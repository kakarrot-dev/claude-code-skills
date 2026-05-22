# 产物 manifest 与返工机制

> 协调器(根 SKILL.md)用本文件的规范来判断链路状态、驱动返工与重跑。
> 每个项目在 `outputs/<project>/artifact-manifest.md` 维护一份**实例**(按本规范填写)；本文件是**规范与模板**，不是实例。

## 1. 交付物落盘约定(顶层 §9)

```text
正式阅读(给人审阅): outputs/<project>/stage-N/*.html
源文件 / 归档:        outputs/<project>/stage-N/*.md
截图资产:            outputs/<project>/assets/*
产物索引(本 manifest): outputs/<project>/artifact-manifest.md
```

- `<project>` = 协调器识别出的项目标识(git repo 名优先，否则目录名)。
- **HTML 给人审阅，Markdown 即权威源**。仅设计方案(阶段3)、测试/Gate 报告(阶段7)、最终 PRD(阶段8)有 HTML 正式版；其余阶段 Markdown 即权威。

## 2. manifest 是协调器判断链路状态的唯一索引

每个阶段产出后，协调器在 manifest 登记一行。字段(顶层 §9.1)：

| 字段 | 含义 |
|---|---|
| `stage` | 阶段编号与名称 |
| `artifact_id` | 稳定产物 ID(如 `s1-blueprint`、`s7-gate-report`) |
| `path_html` / `path_md` / `assets` | 正式版、源文件、截图资产路径(无则留空) |
| `upstream_artifacts` | 依赖的上游产物 ID 列表 |
| `version` | 产物版本，格式 `vN`(返工后 +1) |
| `created_at` / `updated_at` | 创建与更新时间 |
| `review_status` | `pending` / `approved` / `returned` |
| `gate_status` | `not_applicable` / `passed` / `risk_passed` / `blocked` |
| `known_gaps` | 信息缺口或待确认假设(独立模式必填) |
| `rerun_downstream` | 上游变更后是否必须重跑下游(`true`/`false`) |

### 实例模板(填入 `outputs/<project>/artifact-manifest.md`)

```markdown
# 产物索引：<project>

| stage | artifact_id | path_md | path_html | assets | upstream | version | review_status | gate_status | known_gaps | rerun_downstream |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 AI原生业务定义 | s1-blueprint | stage-1/business-blueprint.md | — | — | — | v1 | approved | not_applicable | — | false |
| 2 需求 | s2-requirements | stage-2/requirements-report.md | — | — | s1-blueprint | v1 | pending | passed | — | false |
| … | | | | | | | | | | |
```

## 3. 重跑规则(上游变更如何波及下游)

| 变化 | 处理 |
|---|---|
| 阶段 1/2 权威源变化 | 阶段 3 之后全部标记 `rerun_downstream: true` |
| 阶段 3 设计变化 | 阶段 4 之后重跑 |
| 阶段 4 遗留问题变化 | 阶段 5 之后重跑 |
| 阶段 5 Plan 变化 | 阶段 6 之后重跑 |
| 阶段 7 Gate 变化 | 阶段 8 必须重写风险与证据章节 |

协调器在推进任一阶段前，先查 manifest：若该阶段的任一 `upstream_artifacts` 的 `version` 比本阶段产物记录的上游版本更新，或上游 `rerun_downstream: true`，则提示用户该阶段需重跑。

## 4. 返工状态机(顶层 §9.2)

| 当前状态 | 用户/系统信号 | 下一步 |
|---|---|---|
| `pending` | 用户通过 | → `approved`，进入下一阶段 |
| `pending` | 用户返工本阶段 | → `returned`，回到当前阶段，产物版本 `vN+1` |
| `pending` | 用户退回上游 | → `returned`，回到指定上游阶段，下游按 manifest 标记重跑 |
| `blocked` | Gate 阻断 | 回到问题来源阶段，**不得进入下游** |
| `risk_passed` | 带风险放行 | 允许进入下游，但风险**必须写入后续产物** |
| `independent_draft` | 独立模式缺上游/Gate | 只能交付草稿或缺口清单，**不能标最终 PRD** |

## 5. 硬阻断(协调器必须拦截)

- 无可运行原型(阶段6) → **不出**最终 PRD(阶段8)，只给草稿/缺口清单。
- 无阶段 7 Gate 报告 → **不出**最终 PRD；先补跑阶段 7，或降级为 PRD 草稿/信息缺口清单。
- 安全 Gate `blocked`(阶段2/3/6/7 任一) → 回问题来源阶段，下游一律不得推进。
