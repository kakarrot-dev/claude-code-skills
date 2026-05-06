---
name: pm:develop
description: 原型开发模式。把 HTML 评审稿和实施文档落地为可运行的代码 demo。流程：implementation-spec 生成实施文档 → demo-builder 写代码。严格还原 HTML 视觉与文档结构，不二次发挥。由 pm 主入口调用。
user-invocable: false
---

# 模式：原型开发（develop）

> 由 pm 主入口路由调用。本 skill 编排 implementation-spec + demo-builder。

## 触发场景

- "把这个评审稿做成代码"
- "开发原型"
- "落地 demo"
- "按评审稿写出来"
- 已有 HTML 评审稿，要落地为可运行代码

## 执行策略

**严格遵循 `references/dev-mindset.md`**：

- HTML 评审稿是视觉源
- 实施文档是结构源
- 不二次发挥（不改 UI、不改流程、不增删字段）

## 流程

```
项目识别（已由主入口完成）
    ↓
1. 选定评审稿
    ├─ 用户给路径 → 用
    ├─ 用户没给 → 列 docs/pm/ 下最新 5 个 review.html，让用户选
    └─ 验证存在 + 含底部 pm-spec JSON
    ↓
2. shared/implementation-spec
    ├─ 输入：review_html_path + project_context
    ├─ 读评审稿 → 提取清单 JSON
    ├─ 装配 10 章节
    └─ 输出：docs/pm/YYYY-MM-DD-<module>-spec.md
    ↓
3. 用户验收实施文档
    ├─ "通过" → 进入 demo-builder
    ├─ "改 X" → 修改 spec
    └─ "退回评审" → 评审稿有问题，返回 iterate 模式补
    ↓
4. shared/demo-builder
    ├─ 输入：review_html_path + spec_md_path + project_context
    ├─ 确认技术栈（从 config.md）
    ├─ 定输出路径
    ├─ 生成代码（视觉还原 + 结构按文档）
    ├─ 跑通 dev server
    └─ 自检（视觉对照评审稿）
    ↓
5. 用户验收 demo
    ├─ "通过" → 完成
    ├─ "改 X" → demo 调整
    ├─ "退回 spec" → 实施文档有问题
    └─ "退回评审" → 评审稿有问题
```

## 入口提示

```
⚙️ PM · 原型开发

📂 项目：{project_name}
🎯 模式：HTML 评审稿 → 实施文档 → 可运行 demo
📋 流程：先把评审稿翻译成开发能动手的实施文档，再写代码

约束：严格还原评审稿视觉、严格按实施文档结构，不擅自改动。

要落地哪个评审稿？给我路径或我列最近的让你选。
```

## 评审稿选择

如用户没给路径，查 `<项目根>/docs/pm/*-review.html`：

```
docs/pm/ 下最近的评审稿：

1. 2026-05-06-user-onboarding-review.html  （3 小时前）
2. 2026-05-04-billing-flow-review.html     （2 天前）
3. 2026-05-02-settings-page-review.html    （4 天前）

选一个数字，或给我具体路径。
```

## 关键校验

进入 implementation-spec 前先验证：

1. 评审稿文件存在
2. 文件含 `<script type="application/json" id="pm-spec">` 块
3. JSON 解析成功
4. JSON 包含至少 1 个 `pages[]` 项

任一失败 → 报错并提示退回 html-review 修复，**不要硬上**。

## 验收节点

3 次验收：

1. **评审稿确认**：用户选定要落地的评审稿
2. **实施文档**：用户确认翻译准确
3. **Demo**：用户对照评审稿走查

## 项目分支策略

按 `memory/global/user-preferences.md`：用户偏好直接在 main 分支提交（小批量改动）。

但 demo 工作量较大时（>5 文件、新增依赖），建议：

```
本次 demo 涉及 N 个文件 + 新增 M 个依赖，建议另开 feat/<module-slug> 分支。
要开吗？(y/n)
```

跟随 `config.md` 中 `branch_strategy` 的指定（如有）。

## 退出

完成后输出：

- 评审稿路径
- 实施文档路径
- demo 代码位置 + 运行命令 + 访问 URL

并提示用户：

- 是否合并到目标分支
- 是否运行 `tools/progress-report` 生成本次开发的提交报告
