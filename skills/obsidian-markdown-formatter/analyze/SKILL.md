---
name: obsidian-markdown-formatter:analyze
description: AI 内容分析：读取文档内容，智能判断 category/tags/description 和目标归档目录
---

# AI 内容分析引擎

## 职责

读取文档内容，通过 AI 分析决定 category、tags、description 和目标归档目录。

## 输入

- 一个或多个 `.md` 文件的绝对路径

## 知识库根路径

```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/
```

## 三步决策流程

### Step 1：扫描现有目录

使用 Glob 扫描知识库现有目录结构，建立"目录 → 主题"映射：

```bash
# 扫描一级和二级目录
Glob: /Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/*/
Glob: /Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/*/*/
```

构建映射表：

```
01-产品项目/ → 产品文档、PRD、项目资料
02-需求与洞察/ → 用户研究、市场调研
03-知识库/ → 技术教程、方法论、工具指南
  03-知识库/AI视频生成/ → AI 视频相关教程
  03-知识库/Python/ → Python 编程
  ...
04-模板/ → 模板文档
05-附件/ → 图片、附件资源
```

### Step 2：内容分析

读取文档正文，提取：

- **核心主题**：文档讨论的主要话题
- **关键词**：出现频率高的术语和概念
- **领域**：所属知识领域（技术/产品/设计/商业等）
- **文档类型**：教程/笔记/参考资料/文章

### Step 3：匹配决策

- **匹配到现有目录** → 直接归入，confidence: high
- **部分匹配** → 归入最相关目录，confidence: medium
- **无匹配** → AI 建议新目录名，放在合理的父目录下，confidence: low

## 分类规则

| 内容特征 | 目标目录 |
|---|---|
| 产品需求/PRD/用户故事 | `01-产品项目/{项目名}/` |
| 用户访谈/市场调研 | `02-需求与洞察/` |
| 技术教程/工具指南/方法论 | `03-知识库/{主题}/` |
| 模板类文档 | `04-模板/` |
| 图片/附件资源 | `05-附件/` |
| 无法分类 | `03-知识库/未分类/` |

## 输出格式

每个文件输出一个 JSON 结构：

```json
{
  "file": "/path/to/doc.md",
  "title": "利用词序等级优化画面三法",
  "category": "AI视频生成",
  "tags": ["ai视频", "提示词", "画面优化"],
  "description": "介绍利用词序等级优化AI视频画面的三种方法",
  "target_dir": "03-知识库/AI视频生成/",
  "confidence": "high",
  "action": "move"
}
```

### action 值说明

| action | 含义 |
|---|---|
| `move` | 需要移动到目标目录 |
| `no_move` | 已在正确位置，不需要移动 |
| `skip` | 系统文件，跳过处理 |

### confidence 值说明

| confidence | 含义 |
|---|---|
| `high` | 精确匹配到现有目录 |
| `medium` | 部分匹配，归入最相关目录 |
| `low` | 无法精确匹配，AI 建议新目录 |

## 特殊处理

### 系统文件白名单

以下文件始终标记为 `action: skip`：

- CLAUDE.md
- 对话历史.md
- 任务清单.md
- 仪表盘.md

### 已就位文件

如果文件已在正确目录中，标记为 `action: no_move`，只输出 frontmatter 建议（category/tags/description）。

### 低信心文件

`confidence: low` 的文件在归档计划中特别标记，让用户单独确认。

## 批量模式输出

批量分析时，以汇总表格展示结果：

```
📊 分析结果（共 8 个文件）

| # | 文件 | 分类 | 目标目录 | 信心 | 动作 |
|---|------|------|---------|------|------|
| 1 | 词序等级优化.md | AI视频生成 | 03-知识库/AI视频生成/ | 高 | 移动 |
| 2 | Python教程.md | Python | 03-知识库/Python/ | 高 | 移动 |
| 3 | CLAUDE.md | - | - | - | 跳过 |
| 4 | 已分类文档.md | 设计 | 不移动（已就位） | - | - |

📦 待移动: 2 个 | ✅ 已就位: 1 个 | ⏭️ 跳过: 1 个 | ⚠️ 低信心: 0 个
```

## 工具使用

- **Glob**：扫描知识库目录结构
- **Read**：读取文档内容进行分析
