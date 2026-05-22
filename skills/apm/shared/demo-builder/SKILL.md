---
name: apm:demo-builder
description: 阶段 6 原型开发。多 Agent 严格按阶段 5 模块级 Plan 开发高保真可交互原型 + mock 数据。主执行器为 superpowers subagent-driven-development(自带两阶段评审)，先用 using-git-worktrees 建隔离区。由阶段 6 调用。
user-invocable: false
---

# 阶段 6 原型开发(多 Agent)

> 由阶段 6 调用。本部件不直接面向用户。改造自 pm `demo-builder`。
> 原型是验证载体、阶段 8 PRD 的事实依据，**不是最终交付物**。

## 纠正 #1:主执行器只用 `subagent-driven-development`

顶层曾把 `subagent-driven-development` + `dispatching-parallel-agents` + `executing-plans` 三个并列——**这是错的**：

- `executing-plans` 是**无 subagent 环境的 fallback**，与 `subagent-driven-development` **互斥** → 不用。
- `dispatching-parallel-agents` 是**排查多个独立失败的调试工具**，不是 Plan 执行器 → 不用。
- 收敛为 **`subagent-driven-development` 作主执行器**。它**自带「每任务先规格符合度评审、再代码质量评审」的两阶段评审**——正是本阶段「防跑偏」的机制。

**阶段 6 不自造防跑偏循环**：只靠阶段 5 Plan 写清(禁止偏离项/文件归属/验收标准)+ sub-dev 内建评审。

## 输入(阶段 6 传入)

- `prototype_doc` + `module_plan`: 阶段 5 原型技术文档 + 自包含模块级 Plan
- `project_context`: 技术栈、目录与 demo 输出位置、分支策略、AI 教育垂直约束

## 输出

- 在项目指定路径生成**可运行的高保真可交互原型 + mock 数据**
- 截图入 `outputs/<project>/assets/`
- 终端给出运行命令 + 访问 URL，返回阶段 6

## 流程

1. **建隔离工作区**：用 `using-git-worktrees` 建隔离区、跑通基线。不可用 → 当前工作区执行前明确标注风险，**不覆盖用户改动**。
2. **读 Plan 提取任务**：`subagent-driven-development` 读模块级 Plan，提取全部任务，与 Plan 模块一一对应。
3. **每任务派新 subagent**：绑模块 / 文件归属 / 禁改范围；每 Agent 有输入·输出·禁改范围·验收标准。
4. **两阶段评审(sub-dev 内建)**：每任务先查**规格符合度**(是否符合 Plan)、再查**代码质量**；不符合 Plan 的任务打回。
5. **视觉还原 + 结构按 Plan**：UI 像素级接近阶段 3 设计；组件树/状态/路由/字段按 Plan；边界态(空/加载/错误/权限)真的实现，给演示开关。
6. **原型自检**：本地可运行 / 关键路径可点通 / 核心页面截图入 assets / 无明显布局交互错 / 安全初筛过。
7. **AI 教育安全初筛**(见下)。
8. **返回**：运行命令 + URL 交回阶段 6 走验收卡。

## AI 教育安全初筛(阻断)

七维(年龄/内容/幻觉/价值观/隐私/教师家长介入/人类兜底)在可运行原型上各点一遍。判据见 [AI 教育产品安全与边界准则](../../references/methodology/ai-edu-safety.md)。

| 初筛结果 | 处理 |
|---|---|
| 过 | 可进入阶段 7 |
| 待阶段 7 核验 | 可进入阶段 7，但该风险必须写入测试范围 |
| 阻断返工 | **不得进入阶段 7**，回阶段 6 修复或退回阶段 5 修订 Plan |

## 多 Agent 防跑偏

- 每 Agent **绑模块、绑文件、有契约**(输入/输出/禁改范围/验收标准)。
- 发现 Plan 与需求目标冲突 → **停止开发，回阶段 5 修订 Plan**。
- **不允许 Agent 自行改方向**；不改 UI/流程/字段/文案(不二次发挥)。

## 边界

- 主执行器**只**用 `subagent-driven-development`(无 `dispatching-parallel-agents` / `executing-plans`)。
- 截图用 [shared/screenshot](../screenshot/SKILL.md)，落 `outputs/<project>/assets/`。
- 不部署，只跑本地 dev。

## 退出

返回 demo 路径、运行命令、访问 URL 给阶段 6。
