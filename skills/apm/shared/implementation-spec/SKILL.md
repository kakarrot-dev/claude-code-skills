---
name: apm:implementation-spec
description: 阶段 5 原型架构与开发计划生成器。把上游需求/设计/评审收敛成原型技术文档 + 自包含的模块级开发 Plan(每模块 15 必含项)，对接 superpowers writing-plans。技术方案只服务原型、不升级生产级。由阶段 5 调用。
user-invocable: false
---

# 阶段 5 原型架构与开发计划生成器

> 由阶段 5 调用。本部件不直接面向用户。改造自 pm `implementation-spec`。

## 角色

原型架构师 / 技术架构师。把阶段 1/2/3/4 的上游意图固化成**原型技术文档 + 模块级开发 Plan**，供阶段 6 多 Agent 严格执行。**先理解业务，再制定方案。**

## 这是全链路唯一正式调用 `writing-plans` 的地方

- 用 superpowers **`writing-plans`** 写模块级 Plan。
- 方向阶段(1/2/3)的对话引擎**绝不**滑向 writing-plans；阶段 5 才是 Plan 的归属地(纠正 #2 的另一面)。
- `writing-plans` 不可用 → 停在阶段 5，输出 Plan 缺口清单(capability 契约 fallback)。

## 输入(阶段 5 传入)

- `blueprint` / `requirements` / `design` / `review_issues`: 阶段 1/2/3/4 产物
- `project_context`: 技术栈偏好(原型级)、目录与 demo 输出位置、AI 教育垂直约束

## 输出

- **原型技术文档**(技术栈选型仅原型级、数据 mock 口径、状态管理、运行方式)
- **模块级开发 Plan**(自包含、防跑偏)
- 落 `outputs/<project>/stage-5/`，返回路径给阶段 5
- 套模板：[references/templates/prototype-plan.md](../../references/templates/prototype-plan.md)

## 模块级 Plan 自包含规范(每模块必含 15 项)

Plan 必须自包含，使阶段 6 Agent **不读上游也能正确执行**。每个模块写清：

上游业务目标 · 用户场景 · 设计约束 · 评审遗留问题 · AI 教育安全边界 · 模块边界(做什么/不做什么) · 页面/组件清单 · 数据结构与 mock 口径 · 交互状态(默认/加载/空/错误/权限) · 关键业务规则 · 禁止偏离项 · Agent 任务分工 · 文件归属 · 验收标准 · 截图/自检要求。

> 阶段 6 的一切防跑偏靠本阶段 Plan 写清(禁止偏离项、文件归属、验收标准)+ 阶段 6 `subagent-driven-development` 的内建评审。

## 设计依据

- 架构方向与「避免架构失序」(按 AI 端到端能力拆模块)见 [应用 AI 布道师方法论](../../references/methodology/ai-evangelist.md)。
- AI 教育安全边界作为 Plan 必含项写入(非独立 Gate)，见 [AI 教育产品安全与边界准则](../../references/methodology/ai-edu-safety.md)。

## 边界(PM 红线)

- **技术方案只服务原型，不升级生产级架构**：框架/数据 mock/状态足矣，不写生产级选型、训练、推理工程。
- **不写代码**：Plan 是规格，代码由阶段 6 写。
- **不发明上游没有的页面/字段/流程**：缺口退回上游补，不在 Plan 里硬编。

## 退出

返回原型技术文档 + 模块级 Plan 路径给阶段 5。
