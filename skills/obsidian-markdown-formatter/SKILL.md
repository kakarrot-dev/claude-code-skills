---
name: obsidian-markdown-formatter
description: Obsidian 知识库文档格式化工具（主入口），支持 AI 分析 + 格式化 + 智能归档三种模式
---

# Obsidian Markdown Formatter v2

## 概述

Obsidian 知识库文档的一站式处理工具，包含 3 个子 skill 协作：

| 子 Skill | 职责 |
|---|---|
| `obsidian-markdown-formatter:analyze` | AI 内容分析 → category/tags/description/目标目录 |
| `obsidian-markdown-formatter:format` | 5 Phase Markdown 格式化 + frontmatter 统一 |
| `obsidian-markdown-formatter:archive` | 展示归档计划 → 用户确认 → 移动文件 |

## 启动

展示入口卡片：

```txt
╔══════════════════════════════════════════════════════════╗
║  📝 Obsidian Markdown Formatter                         ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  请选择操作模式：                                          ║
║                                                          ║
║  1️⃣  完整处理（分析 → 格式化 → 归档）                       ║
║     分析内容 + 格式化 + 智能归档到正确目录                    ║
║                                                          ║
║  2️⃣  仅格式化                                             ║
║     只做 Markdown 格式规范，不移动文件                       ║
║                                                          ║
║  3️⃣  仅分析                                               ║
║     扫描文档，展示分类建议，不做任何修改                      ║
║                                                          ║
║  请输入编号或直接提供文件/目录路径                            ║
╚══════════════════════════════════════════════════════════╝
```

## 智能路由

| 用户输入 | 路由 |
|---|---|
| 选择 1 或 "完整处理" | analyze → format → archive |
| 选择 2 或 "只格式化" / "仅格式化" | format |
| 选择 3 或 "只分析" / "仅分析" | analyze |
| 直接调用 `/obsidian-markdown-formatter:analyze` | 直接进入 analyze |
| 直接调用 `/obsidian-markdown-formatter:format` | 直接进入 format |
| 直接调用 `/obsidian-markdown-formatter:archive` | 直接进入 archive |

## 模式 1：完整处理

流程：analyze → format → archive

1. 调用 `obsidian-markdown-formatter:analyze` 分析所有文件
2. 展示分析结果和归档计划，等待用户确认
3. 用户确认后，调用 `obsidian-markdown-formatter:format` 格式化
4. 调用 `obsidian-markdown-formatter:archive` 执行移动

## 模式 2：仅格式化

直接调用 `obsidian-markdown-formatter:format`，不分析不移动。

适用场景：文件已在正确目录，只需规范 Markdown 格式。

## 模式 3：仅分析

调用 `obsidian-markdown-formatter:analyze`，展示分类建议，不修改任何文件。

适用场景：预览分类结果，评估归档方案。

## 批量模式

当用户提供目录路径时自动进入批量模式：

```
用户提供目录路径
    │
    ▼
Glob 扫描所有 .md 文件（排除 .git/.obsidian/隐藏文件）
    │
    ▼
展示启动卡片（文件总数 + 目标路径）
    │
    ▼
按选定模式批量处理所有文件
    │
    ▼
完成报告卡片
```

限制：单次最多 1000 个文件，超过时警告并询问。

## 输入识别

```
IF 输入是文件路径 AND 扩展名为 .md
  → 单文件模式
ELSE IF 输入是目录路径
  → Glob 扫描 **/*.md
  → 批量模式
  → 排除: .git/, node_modules/, .obsidian/, 隐藏文件
ELSE
  → 向用户确认输入类型
```

## 与其他 skill 的协作

| 场景 | 流转 |
|---|---|
| 抖音视频入库 | douyin-content-analyzer → obsidian-knowledge-writer → formatter（格式化+归档） |
| 知识文档入库 | obsidian-knowledge-writer → formatter（格式化+归档） |
| 知识库整理 | 直接调用 formatter 完整模式 |
| 文档格式规范 | 直接调用 formatter 仅格式化模式 |
