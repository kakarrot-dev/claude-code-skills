---
name: ai-paper-hub:translate
description: 将英文 AI 论文/教程翻译为产品经理视角的自然中文，输出双语双文档（.zh-cn.md + .en.md），保留专业术语和数学公式。
---

# Translate — 翻译格式化

## 概述

将英文论文/教程翻译为自然流畅的中文，同时保留英文原版，输出双语双文档。

## 输入

接收两种输入：

1. **URL**（论文/教程链接）→ 使用 WebFetch 抓取全文内容
2. **本地 PDF 路径** → 使用 Read 工具读取

额外接收 search 传递的元数据：
- 标题、作者、日期、来源、URL
- 内容类型：papers / tutorials
- 主题分类：agent / rag / multimodal / training / foundation / reasoning / other

## 翻译规范

### 风格：产品经理视角

- **自然流畅的中文**，不要翻译腔（"被动语态直译"、"的的的"堆叠等）
- 专业术语首次出现时加英文注释：`推理（Reasoning）`、`检索增强生成（Retrieval-Augmented Generation, RAG）`
- 首次注释后，后续可直接使用中文或英文术语
- 保持原文的逻辑结构和论证层次

### 保留规则

- **数学公式**：保留 LaTeX 格式，不翻译
- **代码块**：保留原文，不翻译
- **图表引用**：保留 Figure/Table 编号
- **参考文献**：保留英文原文
- **专有名词**：模型名（GPT-4、Claude）、数据集名（MMLU）等不翻译

### 章节处理

按原文章节结构翻译，保持 Markdown 标题层级一致。

## 输出：双语双文档

### 文件命名

从论文标题生成 slug：
- 取标题关键词，小写，连字符连接
- 示例：`ReAct: Synergizing Reasoning and Acting` → `react-reasoning-acting`

输出 2 个文件：
```
{slug}.zh-cn.md    ← 中文翻译版
{slug}.en.md       ← 英文原版
```

### 中文版模板（论文）

```markdown
---
title: "论文标题中文翻译"
titleEN: "Original English Title"
source: "arXiv"
url: "https://arxiv.org/abs/xxxx.xxxxx"
date: 2026-03-10
authors: ["Author1", "Author2"]
tags: ["agent", "reasoning"]
category: "papers"
topic: "agent"
lang: "zh-CN"
original: "./{slug}.en.md"
---

# 论文标题中文翻译

> 原文：[Original English Title](url) | 作者：Author1, Author2 | 日期：2026-03-10
> 中文版由 AI 翻译，仅供学习参考

## 摘要

翻译后的摘要...

## 1. 引言

翻译后的正文...

（按原文章节结构继续翻译）
```

### 中文版模板（教程）

```markdown
---
title: "教程标题中文翻译"
titleEN: "Original Tutorial Title"
source: "Blog / Website Name"
url: "https://..."
date: 2026-03-10
authors: ["Author"]
tags: ["transformer", "basics"]
category: "tutorials"
topic: "transformer"
lang: "zh-CN"
original: "./{slug}.en.md"
---

# 教程标题中文翻译

> 原文：[Original Title](url) | 作者：Author
> 中文版由 AI 翻译，仅供学习参考

## 前置知识

- 学习本教程需要了解的基础概念

## 学完能做什么

- 本教程的学习目标

（按原文结构翻译）
```

### 英文版模板

```markdown
---
title: "Original English Title"
source: "arXiv"
url: "https://arxiv.org/abs/xxxx.xxxxx"
date: 2026-03-10
authors: ["Author1", "Author2"]
tags: ["agent", "reasoning"]
category: "papers"
topic: "agent"
lang: "en"
translation: "./{slug}.zh-cn.md"
---

# Original English Title

（原文内容完整保留，不做任何修改）
```

## 主题自动分类

根据论文/教程内容自动判断 topic：

| 关键词信号 | topic |
|-----------|-------|
| agent, tool use, function calling, ReAct | agent |
| retrieval, RAG, vector, embedding, search | rag |
| multimodal, vision, image, video, audio | multimodal |
| training, fine-tuning, RLHF, SFT, LoRA | training |
| transformer, architecture, attention, GPT | foundation |
| reasoning, chain-of-thought, CoT, planning | reasoning |
| 无法明确归类 | other |

## 流程

1. 抓取/读取原文内容
2. 自动判断 topic 分类
3. 翻译全文（遵循翻译规范）
4. 生成双语双文档（内存中，不写入文件）
5. 展示翻译预览（前 500 字）给用户确认
6. 确认后传递给 `ai-paper-hub:publish`

## 注意事项

- 论文超长（>30 页）时，提醒用户翻译耗时较长
- 如果 WebFetch 无法获取全文（付费墙），告知用户并建议提供 PDF
- 翻译过程中保持 Markdown 格式正确性
