# AI Paper Hub 设计文档

> 日期：2026-03-10
> 状态：已确认

## 概述

为 AI 产品经理（清海）打造的前沿论文采集、翻译和知识管理 Skill 团队。核心能力：从 arXiv/HF Papers/Papers With Code 主动搜索前沿 AI 论文，或处理手动提供的内容，翻译为产品经理视角的自然中文，双语双文档存储到 VitePress 文档站。

### 目标用户

AI 创业者/产品经理，需要持续跟踪 AI 前沿技术动态，理解底层技术原理以指导产品设计。

### 核心价值

把碎片化的英文论文/教程转化为团队可消费的中文知识库。

## 架构：Skill 团队（方案 B）

```
skills/ai-paper-hub/
├── skill.json              # 主入口 name: "ai-paper-hub"
├── SKILL.md               # 交互菜单 + 路由
├── search/                # 搜索采集
│   ├── skill.json         # name: "ai-paper-hub:search"
│   └── SKILL.md
├── translate/             # 翻译格式化
│   ├── skill.json         # name: "ai-paper-hub:translate"
│   └── SKILL.md
└── publish/               # 写入 VitePress + 导航更新
    ├── skill.json         # name: "ai-paper-hub:publish"
    └── SKILL.md
```

### 主入口

用户调用 `/ai-paper-hub` 后展示菜单：

1. 搜索前沿论文（按主题/关键词）
2. 处理指定内容（URL / PDF 路径）
3. 浏览教程推荐

支持直接传参：`/ai-paper-hub RAG 最新进展` 自动走搜索流程。

### 流程

```
用户 → 主入口 → search（搜索筛选）
                  ↓ 用户选择论文
              translate（全文翻译）
                  ↓
              publish（写入 VitePress）
```

## search 子 skill

### 数据源

| 来源 | 搜索方式 | 特点 |
|------|---------|------|
| arXiv | WebSearch `site:arxiv.org {关键词}` + WebFetch 抓取摘要 | 最全面，学术论文主力 |
| Hugging Face Papers | WebFetch `huggingface.co/papers` 热门列表 | 社区筛选，质量保证 |
| Papers With Code | WebSearch `site:paperswithcode.com {关键词}` | 带代码实现，实践性强 |
| 手动 URL | 直接传入，跳过搜索 | 灵活 |

### 搜索交互流程

1. 用户输入主题（如 "Agent 架构"）
2. search 并行搜索 3 个来源
3. 去重合并，展示结果列表（标题 + 来源 + 日期 + 摘要）
4. 用户选择（可多选）→ 传递给 translate

### 教程推荐

内置基础教程推荐清单，覆盖：

- Transformer 架构入门
- 注意力机制原理
- 大模型训练与微调
- RAG 检索增强生成
- AI Agent 开发基础
- Prompt Engineering

用户选择教程主题后，search 用 WebSearch 找到高质量英文教程文章。

## translate 子 skill

### 输入处理

- URL（论文/教程链接）→ WebFetch 抓取全文
- 本地 PDF 路径 → Read 工具读取

### 翻译规范

产品经理视角翻译：

- 专业术语首次出现：中文翻译（English Term），如 `推理（Reasoning）`
- 后续直接用中文或英文均可
- 数学公式保留 LaTeX 格式
- 语言风格：自然流畅的中文，不要翻译腔

### 双语双文档输出

每篇论文/教程输出 2 个文件：

```
{slug}.zh-cn.md    ← 中文翻译版
{slug}.en.md       ← 英文原版
```

### 中文版模板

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

> 原文：[Original Title](url) | 中文版由 AI 翻译

## 摘要

翻译后的摘要...

## 1. 引言

翻译后的正文...

（按原文章节结构翻译）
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

（原文内容完整保留）
```

两个文件通过 frontmatter 的 `original` / `translation` 字段互相引用。

## publish 子 skill

### VitePress 目录结构

```
/Users/kakarrot/Developer/vitePress/docs/
├── index.md                          ← 首页
├── 产品相关文档/                      ← 已有
├── papers/                           ← 论文目录
│   ├── index.md                      ← 论文总索引（按时间倒序）
│   ├── agent/
│   ├── rag/
│   ├── multimodal/
│   ├── training/
│   ├── foundation/
│   ├── reasoning/
│   └── other/
└── tutorials/                        ← 教程目录
    ├── index.md                      ← 教程总索引
    ├── transformer/
    ├── attention/
    ├── llm-basics/
    └── prompt-engineering/
```

### 自动化行为

1. 创建目录 — 如果主题子目录不存在，自动创建
2. 写入文件 — 双语双文件（`.zh-cn.md` + `.en.md`）
3. 更新索引 — 在对应的 `index.md` 中添加新条目
4. 更新首页 — 如果是首次创建 papers/ 或 tutorials/，更新 `docs/index.md` 导航

### 主题分类映射

| topic | 目录 | 说明 |
|-------|------|------|
| agent | papers/agent/ | AI Agent、工具使用 |
| rag | papers/rag/ | 检索增强生成 |
| multimodal | papers/multimodal/ | 多模态 |
| training | papers/training/ | 训练、微调、RLHF |
| foundation | papers/foundation/ | Transformer、架构 |
| reasoning | papers/reasoning/ | 推理、思维链 |
| other | papers/other/ | 未分类 |

教程的 topic 值类似，存入 `tutorials/{topic}/`。

VitePress 侧边栏默认展示中文版，英文版作为参考链接。
