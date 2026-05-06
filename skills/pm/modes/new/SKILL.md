---
name: pm:new
description: 0→1 新功能/新模块开发模式。从一个想法出发，通过头脑风暴探索用户与场景（JTBD），输出 HTML 评审稿（含 PRD）。适用于全新功能开发，无现有产品基础参照。由 pm 主入口调用。
user-invocable: false
---

# 模式：0→1 新功能（new）

> 由 pm 主入口路由调用。本 skill 编排 brainstorm + html-review。

## 触发场景

- "做一个新功能 X"
- "想做个新模块"
- "从零开始做 X"
- 没有现有产品基础，从一个想法出发

## 执行策略

**严格遵循 `references/product-mindset.md`**：忽略技术，只看场景与体验。

## 流程

```
项目识别（已由主入口完成）
    ↓
shared/brainstorm（mode=new）
    ├─ 起步自动拉起 localhost 浏览器预览（强制）
    ├─ 0→1 开局问题集（JTBD / 现有方案 / 成功指标 / 主流程 / 优先级，纯文字在终端）
    ├─ 按需深挖发现工具（discovery-tools.md）
    ├─ 逐页深挖（视觉/布局方案选择推一屏到浏览器并列对比）
    └─ 输出需求大纲（浏览器最后一屏 + 终端验收卡）
    ↓
shared/html-review（input=outline）
    ├─ 装配章节
    ├─ 写 UI Mock（HTML/CSS）
    ├─ 填 PRD 描述
    ├─ 生成结构化清单 JSON
    └─ 落库 docs/pm/YYYY-MM-DD-<module>-review.html
    ↓
用户走查 HTML 评审稿
    ├─ "通过" → 提示进入 develop 模式落地代码
    ├─ "返工" → 退回 brainstorm 调整
    └─ "修改" → 直接改评审稿（小调整）
```

## 入口提示

进入此模式时给用户一张状态卡：

```
👔 PM · 0→1 新功能开发

📂 项目：{project_name}
🎯 模式：从想法到 HTML 评审稿
📋 流程：头脑风暴 → 评审稿（含 PRD）→ [进入 develop 落地]

约束：本阶段只看场景和体验，不讨论技术实现。

准备好了吗？给我讲讲你想做什么。
```

## 验收节点

两次验收：

1. **brainstorm 完成**：展示需求大纲，用户确认后进入 html-review
2. **html-review 完成**：展示评审稿路径，用户走查后决定下一步

## 退出

完成后告诉主入口：

- 评审稿路径
- 用户决定（落地 / 暂停 / 返工）

如用户决定落地，主入口会引导进入 `modes/develop`。

## 与 iterate 模式的区别

| 维度 | new | iterate |
|---|---|---|
| 起点 | 一个想法 | 已有产品 / 模块 |
| brainstorm 开局 | JTBD / 用户探索 | 现状走查 / 痛点对比 |
| 必读上下文 | 无 | 现有代码 / 截图 / 用户反馈 |
| 典型用户语 | "想做一个 X" | "X 现在体验不好，想改" |

## 与 review 模式的区别

review 是"对已开发代码做产品验收"，输出问题清单。new 是"从零做"，输出评审稿。
