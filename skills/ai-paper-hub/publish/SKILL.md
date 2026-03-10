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
