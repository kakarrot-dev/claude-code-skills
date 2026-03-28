---
name: ai-paper-hub:search
description: 从 arXiv、Hugging Face Papers、Papers With Code 搜索前沿 AI 论文，展示筛选列表供用户选择。
user-invocable: false
---

# Search — 论文搜索采集

## 概述

从多个学术来源搜索 AI 论文，去重合并后展示结果列表，用户选择后传递给 translate 子 skill。

## 输入

- **关键词/主题**：如 "RAG 最新进展"、"Agent 架构"

## 数据源

| 来源 | 搜索方式 | 适用场景 |
|------|---------|---------|
| arXiv | WebSearch `site:arxiv.org {关键词}` | 学术论文主力 |
| Hugging Face Papers | WebSearch `site:huggingface.co/papers {关键词}` | 社区热门论文 |
| Papers With Code | WebSearch `site:paperswithcode.com {关键词}` | 带代码实现的论文 |

## 搜索流程

### Step 1: 并行搜索

使用 WebSearch 工具并行搜索 3 个来源：

```
WebSearch("site:arxiv.org {关键词} 2025 OR 2026")
WebSearch("site:huggingface.co/papers {关键词}")
WebSearch("site:paperswithcode.com {关键词}")
```

### Step 2: 抓取摘要

对每个搜索结果，使用 WebFetch 抓取页面，提取：
- 论文标题（英文原文）
- 作者列表
- 发布日期
- 摘要（英文，200 字以内）
- 原文链接

### Step 3: 去重合并

按论文标题去重（同一篇论文可能出现在多个来源），合并来源标签。

### Step 4: 展示结果

按日期倒序展示结果列表（最多 10 条）：

---

**🔍 搜索结果："{关键词}"**

| # | 标题 | 来源 | 日期 | 摘要 |
|---|------|------|------|------|
| 1 | [⭐HF] Paper Title | arXiv + HF | 2026-03 | 摘要前80字... |
| 2 | [📦Code] Paper Title | PWC | 2026-02 | 摘要前80字... |
| ... | | | | |

请选择要翻译的论文（可多选，如 1,3,5）：

---

### Step 5: 用户选择后

将选中论文的信息（标题、URL、来源、日期、作者）传递给 `ai-paper-hub:translate`。

## 注意事项

- 搜索结果偏好最近 12 个月的论文
- 如果某个来源无结果，跳过不报错
- 摘要展示时截断到 80 字，避免列表过长
