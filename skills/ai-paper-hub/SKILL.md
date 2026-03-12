---
name: ai-paper-hub
description: 搜索前沿 AI 论文并翻译为简体中文，双语双文档存储到 VitePress 文档站。当需要搜索论文、翻译 paper、查找 AI 最新研究、或阅读 arXiv 论文时使用。
---

# ai-paper-hub

## 概述

前沿 AI 论文搜索、翻译和知识管理中心。从 arXiv/HF Papers/Papers With Code 搜索论文，或处理手动提供的 URL/PDF，翻译为产品经理视角的自然中文，双语双文档存储到 VitePress。

**触发方式：** `/ai-paper-hub` 或 `/ai-paper-hub {关键词}`

## 启动流程

### 有参数时

如果用户传入参数（如 `/ai-paper-hub RAG 最新进展`），直接调用 `ai-paper-hub:search` 执行搜索。

### 无参数时

展示交互菜单：

---

**📚 ai-paper-hub — 你想做什么？**

| 序号 | 功能 | 说明 |
|------|------|------|
| 1 | 🔍 搜索前沿论文 | 按主题/关键词搜索 arXiv、HF Papers、Papers With Code |
| 2 | 📥 处理指定论文 | 提供论文的 URL 或本地 PDF 路径 |

请选择（1/2）或直接输入搜索关键词：

---

### 路由逻辑

- 选择 1 或直接输入关键词 → 调用 `ai-paper-hub:search`
- 选择 2 → 询问 URL/路径，然后调用 `ai-paper-hub:translate`

## 完整流程

```
用户 → 主入口（路由）
        ↓
   ai-paper-hub:search（搜索筛选）
        ↓ 用户选择论文
   ai-paper-hub:translate（全文翻译，输出双语 Markdown）
        ↓
   ai-paper-hub:publish（写入 VitePress + 更新索引）
```

每个步骤完成后确认，再进入下一步。

## VitePress 输出目录

```
/Users/kakarrot/Developer/vitePress/docs/
└── papers/           ← 论文
    ├── index.md      ← 论文总索引
    ├── agent/
    ├── rag/
    ├── multimodal/
    ├── training/
    ├── foundation/
    ├── reasoning/
    └── other/
```
