---
name: obsidian-markdown-formatter
description: Obsidian 知识库文档格式化工具（主入口），支持 AI 分析 + 格式化 + 智能归档三种模式
---

# Obsidian Markdown Formatter v3

## 概述

Obsidian 知识库文档的一站式处理工具，包含 3 个模块：

| 模块 | 职责 |
|---|---|
| **格式化引擎** | 5 Phase Markdown 格式化 + frontmatter 统一 |
| **分析引擎** | AI 内容分析 → category/tags/description/目标目录 |
| **归档引擎** | 展示归档计划 → 用户确认 → 移动文件 |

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
| 选择 1 或 "完整处理" | Read analyze → 展示结果 → Read format → Read archive |
| 选择 2 或 "只格式化" / "仅格式化" | Read format/SKILL.md，按其指令执行 |
| 选择 3 或 "只分析" / "仅分析" | Read analyze/SKILL.md，按其指令执行 |

## 模式 1：完整处理

流程：分析 → 格式化 → 归档

1. Read 加载分析引擎指令，执行分析
2. 展示分析结果和归档计划，等待用户确认
3. 用户确认后，Read 加载格式化引擎指令，执行格式化
4. Read 加载归档引擎指令，执行移动

## 模式 2：仅格式化

Read 加载格式化引擎指令，按其指令执行。不分析不移动。

## 模式 3：仅分析

Read 加载分析引擎指令，按其指令执行。不做任何修改。

## 子模块文件路径

- **格式化引擎**：Read `~/.claude/skills/obsidian-markdown-formatter/format/SKILL.md`，然后按其指令执行
- **分析引擎**：Read `~/.claude/skills/obsidian-markdown-formatter/analyze/SKILL.md`，然后按其指令执行
- **归档引擎**：Read `~/.claude/skills/obsidian-markdown-formatter/archive/SKILL.md`，然后按其指令执行

> ⚠️ 不要使用 Skill 工具调用子模块，直接 Read 文件并遵循指令。
> ⚠️ 不要使用 Task 子代理处理文件，所有格式化都在主线程顺序执行。

## 输入识别

IF 输入是文件路径 AND 扩展名为 .md → 单文件模式
ELSE IF 输入是目录路径 → Glob 扫描 **/*.md（排除 .git/.obsidian/隐藏文件）→ 批量模式
ELSE → 向用户确认输入类型

## 批量模式

当用户提供目录路径时自动进入批量模式。限制：单次最多 1000 个文件。

## 错误处理

| 情况 | 处理方式 |
|---|---|
| 文件不存在/无权限 | 跳过并记录到失败列表 |
| 无效 YAML | 尝试修复，无法修复则保留原样并警告 |
| 编码问题 | 默认 UTF-8，失败时尝试 GBK/GB2312 |
| 空文件 | 跳过处理 |

## 与其他 skill 的协作

| 场景 | 流转 |
|---|---|
| 抖音视频入库 | douyin-content-analyzer → obsidian-knowledge-writer → formatter |
| 知识文档入库 | obsidian-knowledge-writer → formatter |
| 知识库整理 | 直接调用 formatter 完整模式 |
| 文档格式规范 | 直接调用 formatter 仅格式化模式 |
