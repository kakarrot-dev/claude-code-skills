# Obsidian Markdown Formatter v3 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 重构 obsidian-markdown-formatter skill，解决「仅格式化」模式执行慢、AI 反复纠结的问题

**Architecture:** 将 788 行主入口拆分为 ~80 行纯路由 + ~350 行精简格式化引擎，新增规则优先级表和执行纪律，Phase 5 从 22 项缩减为 3 项

**Tech Stack:** Claude Code Skills (SKILL.md prompt engineering)

---

### Task 1: 重写主入口 SKILL.md（788 行 → ~80 行）

**Files:**
- Modify: `skills/obsidian-markdown-formatter/SKILL.md` (完全重写)

**Step 1: 备份现有文件**

```bash
cp skills/obsidian-markdown-formatter/SKILL.md skills/obsidian-markdown-formatter/SKILL.md.bak
```

**Step 2: 重写主入口 SKILL.md**

用 Write 工具写入以下完整内容：

```markdown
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

（保留现有的启动卡片，原文第 22-40 行的 txt 代码块，完整复制）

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
```

**验证：** 检查文件行数应在 70-90 行之间，不包含任何格式化规则内容。

**Step 3: Commit**

```bash
git add skills/obsidian-markdown-formatter/SKILL.md
git commit -m "refactor: strip format engine from main SKILL.md, route to format/SKILL.md"
```

---

### Task 2: 重写 format/SKILL.md（665 行 → ~350 行）

**Files:**
- Modify: `skills/obsidian-markdown-formatter/format/SKILL.md` (完全重写)

**Step 1: 备份现有文件**

```bash
cp skills/obsidian-markdown-formatter/format/SKILL.md skills/obsidian-markdown-formatter/format/SKILL.md.bak
```

**Step 2: 重写 format/SKILL.md**

用 Write 工具写入完整内容。以下是各区域的具体内容：

#### 区域 1：头部 + 核心原则 + 规则优先级（新增）+ 执行纪律（新增）

```markdown
---
name: obsidian-markdown-formatter:format
description: 5 Phase Markdown 格式化 + frontmatter 统一
---

# Markdown 格式化引擎

## 核心原则

❗ **只调格式，不动内容** - 原文的文字、语句、段落意思不做任何增删改。

❗ **禁止使用 Task 子代理** - 所有文件都在主线程中顺序处理（Read → 格式化 → Write）。

## 规则优先级（高 → 低）

当规则冲突时，严格按以下优先级执行，不犹豫：

1. **保护区域**（绝不触碰）
   - 代码块内部内容 (C-3)
   - Obsidian 内链 `[[]]` 和图片 `![[]]` (LK-1, LK-3)
   - Callout 语法 `> [!type]` (Q-5)

2. **结构规范**（先处理）
   - 标题层级 (H-1~H-7)
   - frontmatter 字段 (Phase 2)

3. **排版美化**（后处理，跳过保护区域）
   - 中英文空格 (I-4, I-5)
   - 空行间距 (S-1~S-5)
   - emoji 标题 (Phase 4)

### 冲突裁决表

| 场景 | 裁决 |
|---|---|
| `[[Python教程]]` 中 Python 要加空格？ | 不加，内链内容原样保持 |
| 内链前后中文如 `查看[[教程]]文档` | 加空格 → `查看 [[教程]] 文档`（只改外部） |
| 代码块内中英文要加空格？ | 不加，代码块内容原封不动 |
| 标题去编号算"改内容"？ | 不算，属于格式调整 |

## 执行纪律

- ❌ **禁止回溯**：Phase 3 不回头改 Phase 2，Phase 4 不回头改 Phase 3
- ❌ **禁止自我怀疑**：规则表有明确答案就直接执行
- ❌ **禁止重复校验**：每个 Phase 只执行一遍
- ❌ **禁止逐条解释**：不要描述做了什么，直接 Write 结果

**执行模式：** Read → 脑内完成 Phase 1-5 → Write。单文件 = 2 个工具调用，不应出现多次 Read 或多次 Write。
```

#### 区域 2：输入 + Phase 1-2（基本保持原样）

保留现有 format/SKILL.md 第 14-99 行的内容（输入、消费 analyze 结果、工作流、Phase 1、Phase 2），不做大改动。

#### 区域 3：Phase 3 正文格式化（精简代码块部分）

Phase 3.1（标题）、3.2（列表）、3.3（表格）保持原样。

**Phase 3.4 代码块精简为：**

```markdown
### 3.4 代码块规范

| 规则 | 内容 |
|---|---|
| C-1 | 围栏式三反引号，标注语言标识 |
| C-2 | 前后各空一行 |
| C-3 | 内部内容原封不动，不做缩进/换行修改 |
| C-4 | 嵌套：外层反引号数 > 内层（4>3, 5>4>3） |
| C-5 | 行内单反引号，内含反引号用双反引号 |
| C-6 | 缩进式代码块转为围栏式 |
| C-7 | 输出前扫描反引号配对 |

#### 非代码内容自动包裹

| 内容类型 | 语言标识 | 识别特征 |
|---|---|---|
| 目录树 | `tree` | ├── └── │ |
| Mermaid 流程图 | `mermaid` | graph/flowchart + --> |
| Graphviz | `dot` | digraph + -> |
| ASCII 框线 | `txt` | ┌ └ ├ │ ─ |
| 命令行输出 | `console` | 以 $ > # 开头 |
| 配置文件 | yaml/json/toml/xml | 对应语法 |
```

Phase 3.5（引用）、3.6（链接）、3.7（行内）、3.8（空行）保持原样。

#### 区域 4：Phase 4（精简 emoji 描述文字）

保留 emoji 映射表，去掉多余说明文字。保留两条规则：
- 只为 H2 添加，H3/H4 不加
- 已有 emoji 保留原有，不重复添加

#### 区域 5：Phase 5 重写

```markdown
## Phase 5: 输出前自检

在 Write 写入之前，快速扫描最终内容，仅检查 3 项硬性条件：

1. frontmatter 9 字段完整且值非空（category、tags≥2、description 不为 ""）
2. 反引号开闭配对正确
3. H1 仅一个

其余格式在 Phase 3-4 中已处理，不重复检查。**禁止回溯修改。**
```

#### 区域 6：完整示例（精简）

保留现有输入输出示例，但去掉示例末尾的注释行。

#### 区域 7：批量模式展示（精简）

```markdown
## 批量模式

**进度展示规则：**
1. 启动卡片 - 总文件数和目标路径
2. 实时进度（每 5 个文件更新）- 当前进度 + 成功/跳过/失败
3. 完成总结 - 最终统计 + 失败详情
4. 不显示每个文件的处理日志

**工具使用：** Read + Glob + Write + Bash（获取文件元数据）

**限制：** 单次最多 1000 个文件
```

**验证：** 检查最终文件行数应在 300-380 行之间。

**Step 3: Commit**

```bash
git add skills/obsidian-markdown-formatter/format/SKILL.md
git commit -m "refactor: slim format engine from 665 to ~350 lines, add priority table and execution discipline"
```

---

### Task 3: 验证 - 测试仅格式化模式

**Files:**
- 无文件修改，纯验证

**Step 1: 准备测试文档**

在知识库中找一篇包含以下特征的文档进行测试：
- 有 `[[内链]]`
- 有中英文混排
- 有代码块
- 有标题编号

**Step 2: 调用 skill 测试**

```
/obsidian-markdown-formatter
选择模式 2：仅格式化
提供测试文档路径
```

**验证标准：**
- [ ] 整个过程只产生 2 个工具调用（1 Read + 1 Write）
- [ ] 内链 `[[]]` 内容未被修改
- [ ] 代码块内容未被修改
- [ ] 中英文空格只在保护区域外添加
- [ ] 无回溯、无自我怀疑输出
- [ ] 执行时间 < 2 分钟

**Step 3: Commit 最终状态（如需微调）**

```bash
git add skills/obsidian-markdown-formatter/
git commit -m "refactor: obsidian-markdown-formatter v3 - slim architecture, rule priority, execution discipline"
```

---

### Task 4: 清理备份文件

**Files:**
- Delete: `skills/obsidian-markdown-formatter/SKILL.md.bak`
- Delete: `skills/obsidian-markdown-formatter/format/SKILL.md.bak`

**Step 1: 确认改造后 skill 工作正常后删除备份**

```bash
rm skills/obsidian-markdown-formatter/SKILL.md.bak
rm skills/obsidian-markdown-formatter/format/SKILL.md.bak
git add -u skills/obsidian-markdown-formatter/
git commit -m "chore: remove backup files after v3 refactor verified"
```
