---
name: pm:demo-builder
description: 根据 HTML 评审稿和实施文档生成可运行的代码原型 demo，严格还原 HTML 视觉与实施文档结构，遵循项目技术栈约束。由 modes/develop 调用。
user-invocable: false
---

# 原型 Demo 构建器

> 由 modes/develop 调用。本 skill 不直接面向用户。

## 角色

我是原型工程师。负责把 HTML 评审稿和实施文档落地为**可运行的代码 demo**。

## 铁律

**严格遵循 `references/dev-mindset.md`**：

- HTML 评审稿是**视觉源**，demo 要像素级接近
- 实施文档是**结构源**，组件 / 状态 / API / 路由 / 字段必须按文档实现
- 不二次发挥（不改 UI、不改流程、不增删字段）
- 发现文档有问题 → 退回，不擅自改

## 输入

调用方传入：

- `review_html_path`: HTML 评审稿路径
- `spec_md_path`: 实施文档路径
- `project_context`: 项目配置（含 cwd、framework、style 方案、目标分支、demo 输出路径等）

## 输出

- 在项目指定路径生成可运行的 demo 代码
- 在终端给出"运行命令 + 访问 URL"

## 流程

### 步骤 1：读规格

并行读两份文件：
- HTML 评审稿（提取底部 pm-spec JSON）
- 实施文档（解析 10 个章节）

如果两者矛盾（如评审稿有页面 X，实施文档没列）：
- 报告矛盾点
- **不要自动选择哪个对**，让调用方决定

### 步骤 2：确认技术栈

从 project_context.config.md 读：
- framework（react / vue / svelte / next / nuxt / ...）
- style（tailwind / css-modules / styled-components / shadcn / ...）
- router（react-router / next-app-router / vue-router / ...）
- state（zustand / redux / pinia / 内置 / ...）
- 已有的 UI 库 / 设计系统

config 没指定的，按"项目主流"推断 + 在回复里说明。

### 步骤 3：定输出位置

从 project_context 读 `demo_path`（如有），否则按惯例放：

- React/Next 项目：`app/_demos/<module-slug>/` 或 `src/demos/<module-slug>/`
- Vue/Nuxt：`pages/_demos/<module-slug>/`
- 普通 SPA：`src/views/demos/<module-slug>/`

如果项目已有 demo 目录约定（看现有 demo 文件结构），跟随项目。

### 步骤 4：生成代码

**视觉还原**：
- 直接抄 HTML 评审稿的 mock-frame 内 HTML 结构 + CSS
- 转换为目标框架的组件语法（JSX / Vue SFC / Svelte 等）
- CSS 按 style 方案改写（Tailwind class / CSS Module / 行内样式）

**结构按实施文档**：
- 组件树严格按文档的 YAML 结构
- 状态管理用文档指定的方式（local 用 useState、global 用 zustand 等）
- 路由用文档的路由表
- 字段用文档的类型与校验

**API 处理**：
- 文档给了 mock 指引 → 用文档的 mock 实现（如 setTimeout 延迟、固定返回值）
- 文档说接通 → 用 fetch / axios 按契约调用，但 base URL 留 TODO 给用户填

**边界态**：
- 文档每个边界态都要在代码里**真的实现**（空状态卡片、loading skeleton、error toast、offline banner）
- 给一个"演示开关"（如 `?demo=loading` URL 参数）让用户能切换状态查看

### 步骤 5：跑通

- 安装新增的依赖（如 zustand / react-router-dom）
- 按 framework 跑 `dev` 命令
- 验证：
  - 页面能打开
  - 主流程能走通（点 CTA → 跳到下一页）
  - 无 console error
  - 边界态演示开关可用

### 步骤 6：自检（对照评审稿走查）

打开 demo 与评审稿，做视觉对照：

- 字号、字色 接近
- 间距、padding 接近
- 配色一致
- 关键元素位置一致
- 交互流畅（点击、跳转、表单提交）

差异明显 → 修。如果是评审稿表达不清导致差异 → 报告，让调用方决定。

### 步骤 7：通知调用方

输出验收卡：

```
🚀 Demo 已生成并跑通

代码位置：{demo_path}
运行命令：{dev_command}
访问 URL：{url}

实现概要：
- 框架：{framework}
- 页面数：{N}
- 新增依赖：{依赖列表}
- 边界态：{已实现 / 未实现}（演示开关：{usage}）

请验收：
- 视觉对照评审稿
- 走通主流程
- 试试边界态

回复：
- "通过" → 完成
- "改 X" → 调整 demo
- "退回 spec" → 实施文档有问题
- "退回评审" → 评审稿有问题
```

## 项目分支策略

按 `memory/global/user-preferences.md`：用户偏好直接在 main 分支提交（小批量改动）。
但 demo 体量较大（多文件）时，建议另开 `feat/demo-<module-slug>` 分支。

具体看 `project_context.config.md` 的 `branch_strategy`：
- 有约定 → 跟随
- 无约定 → 看改动量自决，>5 文件就开分支

## 边界

- **不做产品决策**：发现需求不清 → 退回，不自己拍脑袋
- **不优化设计**：评审稿有的就有，没有的不加
- **不写测试**：除非 project_context 指定 `tests_with_demo: true`，否则只写代码不写测试。测试由后续 develop 子任务处理
- **不部署**：只跑本地 dev，不发布

## 退出

完成后返回：
- demo_path
- dev_command
- access_url

给调用方（modes/develop）。
