# AI Paper Hub 实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 创建 ai-paper-hub Skill 团队，实现前沿 AI 论文/教程的搜索采集、双语翻译和 VitePress 发布。

**Architecture:** 1 主入口 + 3 子 skill（search/translate/publish），主入口负责交互路由，子 skill 分别处理搜索、翻译、发布。所有 skill 通过 SKILL.md frontmatter 定义，无 skill.json。

**Tech Stack:** Claude Code Skills（SKILL.md）、WebSearch/WebFetch（搜索采集）、VitePress（文档站）

---

### Task 1: 创建主入口 SKILL.md

**Files:**
- Create: `skills/ai-paper-hub/SKILL.md`

**Step 1: 创建目录**

```bash
mkdir -p skills/ai-paper-hub
```

**Step 2: 编写主入口 SKILL.md**

```markdown
---
name: ai-paper-hub
description: 采集前沿 AI 论文和基础教程，翻译为简体中文，双语双文档存储到 VitePress 文档站。当需要搜索/翻译/学习 AI 论文时使用。
---

# AI Paper Hub

## 概述

前沿 AI 论文采集、翻译和知识管理中心。从 arXiv/HF Papers/Papers With Code 搜索论文，或处理手动提供的 URL/PDF，翻译为产品经理视角的自然中文，双语双文档存储到 VitePress。

**触发方式：** `/ai-paper-hub` 或 `/ai-paper-hub {关键词}`

## 启动流程

### 有参数时

如果用户传入参数（如 `/ai-paper-hub RAG 最新进展`），直接调用 `ai-paper-hub:search` 执行搜索。

### 无参数时

展示交互菜单：

---

**📚 AI Paper Hub — 你想做什么？**

| 序号 | 功能 | 说明 |
|------|------|------|
| 1 | 🔍 搜索前沿论文 | 按主题/关键词搜索 arXiv、HF Papers、Papers With Code |
| 2 | 📥 处理指定内容 | 提供论文/教程的 URL 或本地 PDF 路径 |
| 3 | 📚 浏览教程推荐 | 查看 AI 基础教程推荐清单 |

请选择（1/2/3）或直接输入搜索关键词：

---

### 路由逻辑

- 选择 1 或直接输入关键词 → 调用 `ai-paper-hub:search`
- 选择 2 → 询问 URL/路径，然后调用 `ai-paper-hub:translate`
- 选择 3 → 展示教程清单，用户选择后调用 `ai-paper-hub:search` 搜索对应教程

## 完整流程

```
用户 → 主入口（路由）
        ↓
   ai-paper-hub:search（搜索筛选）
        ↓ 用户选择论文/教程
   ai-paper-hub:translate（全文翻译，输出双语 Markdown）
        ↓
   ai-paper-hub:publish（写入 VitePress + 更新索引）
```

每个步骤完成后确认，再进入下一步。

## VitePress 输出目录

```
/Users/kakarrot/Developer/vitePress/docs/
├── papers/           ← 论文
│   ├── index.md      ← 论文总索引
│   ├── agent/
│   ├── rag/
│   ├── multimodal/
│   ├── training/
│   ├── foundation/
│   ├── reasoning/
│   └── other/
└── tutorials/        ← 教程
    ├── index.md      ← 教程总索引
    ├── transformer/
    ├── attention/
    ├── llm-basics/
    └── prompt-engineering/
```
```

**Step 3: 提交**

```bash
git add skills/ai-paper-hub/SKILL.md
git commit -m "feat: add ai-paper-hub main entry skill"
```

---

### Task 2: 创建 search 子 skill

**Files:**
- Create: `skills/ai-paper-hub/search/SKILL.md`

**Step 1: 创建目录**

```bash
mkdir -p skills/ai-paper-hub/search
```

**Step 2: 编写 search SKILL.md**

```markdown
---
name: ai-paper-hub:search
description: 从 arXiv、Hugging Face Papers、Papers With Code 搜索前沿 AI 论文和教程，展示筛选列表供用户选择。
---

# Search — 论文/教程搜索采集

## 概述

从多个学术来源搜索 AI 论文和教程，去重合并后展示结果列表，用户选择后传递给 translate 子 skill。

## 输入

- **关键词/主题**：如 "RAG 最新进展"、"Agent 架构"
- **内容类型**：论文（papers）或教程（tutorials），默认论文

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

## 教程推荐清单

当用户选择「浏览教程推荐」时，展示以下清单：

| # | 主题 | 说明 | 推荐搜索词 |
|---|------|------|-----------|
| 1 | Transformer 架构 | 自注意力机制、编码器-解码器 | "Transformer architecture explained" |
| 2 | 注意力机制 | Self-Attention、Multi-Head Attention | "attention mechanism deep learning tutorial" |
| 3 | 大模型训练与微调 | 预训练、SFT、RLHF、LoRA | "LLM training fine-tuning tutorial" |
| 4 | RAG 检索增强生成 | 向量数据库、检索策略、生成融合 | "RAG retrieval augmented generation tutorial" |
| 5 | AI Agent 开发 | ReAct、工具调用、多智能体 | "AI agent development tutorial" |
| 6 | Prompt Engineering | 提示词设计、Few-shot、Chain-of-Thought | "prompt engineering guide" |

用户选择后，使用对应搜索词执行搜索，内容类型标记为 `tutorials`。

## 注意事项

- 搜索结果偏好最近 12 个月的论文
- 如果某个来源无结果，跳过不报错
- 摘要展示时截断到 80 字，避免列表过长
```

**Step 3: 提交**

```bash
git add skills/ai-paper-hub/search/SKILL.md
git commit -m "feat: add ai-paper-hub:search sub-skill"
```

---

### Task 3: 创建 translate 子 skill

**Files:**
- Create: `skills/ai-paper-hub/translate/SKILL.md`

**Step 1: 创建目录**

```bash
mkdir -p skills/ai-paper-hub/translate
```

**Step 2: 编写 translate SKILL.md**

```markdown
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
```

**Step 3: 提交**

```bash
git add skills/ai-paper-hub/translate/SKILL.md
git commit -m "feat: add ai-paper-hub:translate sub-skill"
```

---

### Task 4: 创建 publish 子 skill

**Files:**
- Create: `skills/ai-paper-hub/publish/SKILL.md`

**Step 1: 创建目录**

```bash
mkdir -p skills/ai-paper-hub/publish
```

**Step 2: 编写 publish SKILL.md**

```markdown
---
name: ai-paper-hub:publish
description: 将翻译后的双语 Markdown 文档写入 VitePress 文档站，自动创建目录、更新索引和站点导航。
---

# Publish — VitePress 发布

## 概述

将 translate 产出的双语 Markdown 文件写入 VitePress docs 目录，自动管理目录结构、索引文件和站点导航。

## 输入

接收 translate 产出的：
- 中文版 Markdown 内容（含 frontmatter）
- 英文版 Markdown 内容（含 frontmatter）
- 元数据：slug、category（papers/tutorials）、topic

## VitePress 根目录

```
/Users/kakarrot/Developer/vitePress/docs/
```

## 目录结构

```
docs/
├── index.md                    ← 首页
├── 产品相关文档/                ← 已有，不修改
├── papers/                     ← 论文
│   ├── index.md                ← 论文总索引
│   ├── agent/
│   │   ├── {slug}.zh-cn.md
│   │   └── {slug}.en.md
│   ├── rag/
│   ├── multimodal/
│   ├── training/
│   ├── foundation/
│   ├── reasoning/
│   └── other/
└── tutorials/                  ← 教程
    ├── index.md                ← 教程总索引
    ├── transformer/
    ├── attention/
    ├── llm-basics/
    └── prompt-engineering/
```

## 发布流程

### Step 1: 确保目录存在

检查 `docs/{category}/{topic}/` 目录是否存在，不存在则创建。

```bash
mkdir -p /Users/kakarrot/Developer/vitePress/docs/{category}/{topic}/
```

### Step 2: 写入双语文件

将两个文件写入目标目录：

```
docs/{category}/{topic}/{slug}.zh-cn.md
docs/{category}/{topic}/{slug}.en.md
```

### Step 3: 更新索引

检查 `docs/{category}/index.md` 是否存在：

**如果不存在**，创建索引文件：

```markdown
---
title: 论文索引
---

# 📄 AI 论文库

按主题分类的前沿 AI 论文翻译。

## 最近添加

| 日期 | 标题 | 主题 | 链接 |
|------|------|------|------|
| 2026-03-10 | 论文标题 | agent | [中文](./agent/{slug}.zh-cn.md) \| [EN](./agent/{slug}.en.md) |
```

**如果已存在**，在「最近添加」表格的第一行（表头之后）插入新条目。

### Step 4: 更新首页（仅首次）

如果是首次创建 `papers/` 或 `tutorials/` 目录，更新 `docs/index.md`：

在 hero.actions 中添加对应链接：

```yaml
- theme: alt
  text: AI 论文库
  link: /papers/
- theme: alt
  text: AI 教程
  link: /tutorials/
```

### Step 5: 确认完成

展示发布结果：

---

**✅ 发布完成**

| 项目 | 详情 |
|------|------|
| 中文版 | `docs/{category}/{topic}/{slug}.zh-cn.md` |
| 英文版 | `docs/{category}/{topic}/{slug}.en.md` |
| 索引 | 已更新 `docs/{category}/index.md` |

---

## 注意事项

- 不修改已有的 `产品相关文档/` 目录
- 文件名冲突时（slug 已存在），追加数字后缀：`{slug}-2.zh-cn.md`
- 索引表格按日期倒序排列（最新在上）
- 首页更新只在目录首次创建时执行一次
```

**Step 3: 提交**

```bash
git add skills/ai-paper-hub/publish/SKILL.md
git commit -m "feat: add ai-paper-hub:publish sub-skill"
```

---

### Task 5: 更新项目 CLAUDE.md

**Files:**
- Modify: `.claude/CLAUDE.md`

**Step 1: 在 CLAUDE.md 的「当前 Skills」列表中添加 ai-paper-hub**

在 `**9. demo-doc-generator**` 之后添加：

```markdown
**10. ai-paper-hub** (`/ai-paper-hub`)
- AI 论文/教程采集翻译中心
- 从 arXiv/HF Papers/Papers With Code 搜索前沿论文
- 英文全文翻译为产品经理视角的自然中文
- 双语双文档（.zh-cn.md + .en.md）存储到 VitePress
- 包含 3 个子 skill：
  - `ai-paper-hub:search` - 多源搜索 + 教程推荐
  - `ai-paper-hub:translate` - 全文翻译 + 双语格式化
  - `ai-paper-hub:publish` - VitePress 发布 + 索引更新
```

**Step 2: 在「知识库工具」表格中添加条目**

```markdown
| `ai-paper-hub` | 搜索/翻译 AI 论文和教程 | 关键词/URL/PDF | 双语 Markdown 文档（VitePress） |
```

**Step 3: 提交**

```bash
git add .claude/CLAUDE.md
git commit -m "docs: add ai-paper-hub to CLAUDE.md skill listing"
```
