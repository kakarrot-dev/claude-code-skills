---
name: obsidian-markdown-formatter
description: Obsidian 知识库文档格式化工具（主入口），支持 AI 分析 + 格式化 + 智能归档三种模式，批量场景自动并行加速
---

# Obsidian Markdown Formatter v4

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
║  📝 Obsidian Markdown Formatter v4                       ║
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

## 输入识别

IF 输入是文件路径（1 个或多个 .md 文件）→ 文件模式
ELSE IF 输入是目录路径 → Glob 扫描 `**/*.md`（排除 .git/.obsidian/隐藏文件）→ 目录模式
ELSE → 向用户确认输入类型

## 执行策略：智能调度

根据文件数量自动选择执行方式：

| 文件数量 | 执行方式 | 说明 |
|---|---|---|
| ≤ 3 个 | **主线程顺序处理** | Read 子 skill 指令，逐文件处理 |
| > 3 个 | **Task 子代理并行** | 分批派发，每批 5 个文件 |

### 主线程模式（≤ 3 个文件）

1. Read 对应子 skill 的 SKILL.md
2. 按其指令逐文件处理

### 并行模式（> 3 个文件）

1. Read 对应子 skill 的 SKILL.md，获取完整规则文本
2. 将文件列表分批，每批 5 个
3. 对每批启动一个 Task 子代理（model: sonnet, subagent_type: general-purpose）
4. 代理 prompt 中内联规则全文 + 本批文件列表
5. 所有独立批次在同一消息中并行启动
6. 全部完成后，主线程汇总结果

## 模式 1：完整处理

流程：分析 → 用户确认 → 格式化 → 归档

### 步骤

1. **分析阶段**
   - Read `analyze/SKILL.md` 获取分析规则
   - 按执行策略处理所有文件（≤3 主线程，>3 并行）
   - 汇总所有分析结果

2. **展示与确认**
   - 展示分析结果汇总表
   - 展示归档计划
   - 等待用户确认（Y/n/编辑/跳过）

3. **格式化阶段**
   - Read `format/SKILL.md` 获取格式化规则
   - 按执行策略处理所有文件，将分析结果（category/tags/description）传递给代理
   - 汇总格式化结果

4. **归档阶段**
   - Read `archive/SKILL.md` 获取归档规则
   - **始终在主线程顺序执行**（需要 mv 命令和用户确认）

## 模式 2：仅格式化

1. Read `format/SKILL.md` 获取格式化规则
2. 按执行策略处理所有文件
3. 汇总结果，输出完成报告

## 模式 3：仅分析

1. Read `analyze/SKILL.md` 获取分析规则
2. 按执行策略处理所有文件
3. 汇总分析结果，展示分类建议表

## 并行代理 Prompt 模板

### 格式化代理

```
你是 Obsidian Markdown 格式化引擎。严格按以下规则处理每个文件。

## 格式化规则

{format/SKILL.md 的完整内容}

## 待处理文件

1. /path/to/file1.md
2. /path/to/file2.md
3. /path/to/file3.md
4. /path/to/file4.md
5. /path/to/file5.md

## 执行要求

对每个文件执行: Read → 脑内完成 Phase 1-5 → Write
单文件 = 2 个工具调用（1 次 Read + 1 次 Write），不应出现多次 Read 或多次 Write。

处理完所有文件后，输出处理报告：
- ✅ 成功: 文件名
- ⏭️ 跳过: 文件名（原因）
- ❌ 失败: 文件名（原因）
```

### 分析代理

```
你是 Obsidian 文档分析引擎。严格按以下规则分析每个文件。

## 分析规则

{analyze/SKILL.md 的完整内容}

## 待分析文件

1. /path/to/file1.md
2. /path/to/file2.md
3. /path/to/file3.md
4. /path/to/file4.md
5. /path/to/file5.md

## 执行要求

对每个文件: Read → 分析内容 → 输出 JSON 结构

处理完所有文件后，输出每个文件的分析结果 JSON 数组。
```

### 格式化代理（携带分析结果）

```
你是 Obsidian Markdown 格式化引擎。严格按以下规则处理每个文件。

## 格式化规则

{format/SKILL.md 的完整内容}

## 待处理文件及分析结果

1. /path/to/file1.md
   - category: "AI视频生成"
   - tags: ["ai视频", "提示词"]
   - description: "介绍AI视频生成技巧"

2. /path/to/file2.md
   - category: "Python"
   - tags: ["python", "教程"]
   - description: "Python 入门教程"

...

## 执行要求

对每个文件执行: Read → 脑内完成 Phase 1-5（使用上方提供的分析结果填充 frontmatter）→ Write
单文件 = 2 个工具调用。

处理完所有文件后，输出处理报告。
```

## 进度展示

### 启动卡片

```txt
📝 开始处理（共 N 个文件，M 个代理并行）
```

### 完成报告

```txt
✨ 处理完成

✅ 成功: X 个
⏭️ 跳过: Y 个
❌ 失败: Z 个

[失败详情（如有）]
```

## 子模块文件路径

- **格式化引擎**：`~/.claude/skills/obsidian-markdown-formatter/format/SKILL.md`
- **分析引擎**：`~/.claude/skills/obsidian-markdown-formatter/analyze/SKILL.md`
- **归档引擎**：`~/.claude/skills/obsidian-markdown-formatter/archive/SKILL.md`

> ⚠️ 不要使用 Skill 工具调用子模块，直接 Read 文件获取规则文本。
> ⚠️ 归档引擎始终在主线程顺序执行，不使用 Task 子代理。

## 批量模式限制

单次最多 1000 个文件。

## 错误处理

| 情况 | 处理方式 |
|---|---|
| 文件不存在/无权限 | 跳过并记录到失败列表 |
| 无效 YAML | 尝试修复，无法修复则保留原样并警告 |
| 编码问题 | 默认 UTF-8，失败时尝试 GBK/GB2312 |
| 空文件 | 跳过处理 |
| 代理执行失败 | 记录失败批次，不影响其他代理 |

## 与其他 skill 的协作

| 场景 | 流转 |
|---|---|
| 抖音视频入库 | douyin-content-analyzer → obsidian-knowledge-writer → formatter |
| 知识文档入库 | obsidian-knowledge-writer → formatter |
| 知识库整理 | 直接调用 formatter 完整模式 |
| 文档格式规范 | 直接调用 formatter 仅格式化模式 |
