# Obsidian Markdown Formatter v2 设计文档

> 日期：2026-02-24
> 状态：已批准

## 概述

将 `obsidian-markdown-formatter` 从单一 skill 升级为子 skill 团队架构，新增 AI 内容分析和智能归档能力。

### 核心改动

1. 拆分为 3 个子 skill：analyze / format / archive
2. frontmatter 统一为 9 个通用字段，去掉 video-note 专用字段
3. 所有字段必须有值，category/tags/description 由 AI 生成
4. 完全动态分类：AI 分析内容决定目标目录
5. 主 skill 提供入口卡片，展示 3 种操作模式

### 目标

- 所有 Obsidian 知识库文档拥有一致的 frontmatter 结构
- 文档能根据内容自动归档到正确目录
- 用户体验友好：卡片式入口 + 归档计划确认

---

## 架构设计

### 目录结构

```tree
obsidian-markdown-formatter/
├── skill.json              # 主入口
├── SKILL.md               # 路由 + 菜单 + 通用规则
├── analyze/
│   ├── skill.json         # name: "obsidian-markdown-formatter:analyze"
│   └── SKILL.md           # AI 内容分析 → category/tags/目标目录
├── format/
│   ├── skill.json         # name: "obsidian-markdown-formatter:format"
│   └── SKILL.md           # 5 Phase 格式化（现有核心逻辑）
└── archive/
    ├── skill.json         # name: "obsidian-markdown-formatter:archive"
    └── SKILL.md           # 文件移动 + 目录创建 + 冲突处理
```

### 工作流

```
用户输入（文件/目录路径）
    │
    ▼
主 skill 展示入口卡片 → 用户选择模式
    │
    ├─── 模式 1：完整处理 ──────────────────────────┐
    │                                                │
    │    ┌──────────┐                                │
    │    │ analyze  │ Read 读取原文 → AI 分析         │
    │    │          │ → category/tags/description     │
    │    │          │ → 目标目录决策                   │
    │    └────┬─────┘                                │
    │         ▼                                      │
    │    ┌──────────┐                                │
    │    │ format   │ 5 Phase 格式化                  │
    │    │          │ + 消费 analyze 结果填充 frontmatter │
    │    └────┬─────┘                                │
    │         ▼                                      │
    │    ┌──────────┐                                │
    │    │ archive  │ 展示归档计划 → 用户确认 → 移动  │
    │    └──────────┘                                │
    │                                                │
    ├─── 模式 2：仅格式化 ──► format                  │
    │                                                │
    └─── 模式 3：仅分析 ────► analyze（只展示建议）    │
```

---

## 主 skill 设计

### 入口卡片

```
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

### 智能路由规则

| 用户输入 | 路由 |
|---|---|
| 选择 1 或 "完整处理" | analyze → format → archive |
| 选择 2 或 "只格式化" / "仅格式化" | format |
| 选择 3 或 "只分析" / "仅分析" | analyze |
| 直接调用 `/obsidian-markdown-formatter:analyze` | 直接进入 analyze |
| 直接调用 `/obsidian-markdown-formatter:format` | 直接进入 format |
| 直接调用 `/obsidian-markdown-formatter:archive` | 直接进入 archive |

---

## analyze 子 skill 设计

### 职责

读取文档内容，通过 AI 分析决定 category、tags、description 和目标目录。

### 输入

- 一个或多个 .md 文件路径

### 输出

每个文件的分析结果：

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

- `action` 值：`move`（需要移动）/ `no_move`（已在正确位置）/ `skip`（系统文件，跳过）

### 三步决策流程

1. **扫描现有目录**：Glob 扫描知识库现有目录结构，建立"目录 → 主题"映射
2. **内容分析**：读取文档正文，提取核心主题、关键词、领域
3. **匹配决策**：
   - 匹配到现有目录 → 直接归入
   - 无匹配 → AI 建议新目录名，放在合理的父目录下

### 分类规则

| 内容特征 | 目标目录 |
|---|---|
| 产品需求/PRD/用户故事 | `01-产品项目/{项目名}/` |
| 用户访谈/市场调研 | `02-需求与洞察/` |
| 技术教程/工具指南/方法论 | `03-知识库/{主题}/` |
| 模板类文档 | `04-模板/` |
| 图片/附件资源 | `05-附件/` |
| 无法分类 | `03-知识库/未分类/` |

### 特殊处理

- **系统文件**（CLAUDE.md、对话历史.md、任务清单.md）：`action: skip`
- **已在正确位置的文档**：`action: no_move`，只输出 frontmatter 建议
- **confidence: low** 的文档：在归档计划中标记，让用户单独确认

---

## format 子 skill 设计

### 职责

执行 5 Phase 格式化，消费 analyze 结果填充 frontmatter。

### 5 Phase 流程（保留现有逻辑，增强标注）

| Phase | 内容 | v2 变化 |
|---|---|---|
| Phase 1: 提取与解析 | 分离 frontmatter 和正文 | 不变 |
| Phase 2: Frontmatter 规范 | 补全字段、规范格式 | **增强**：消费 analyze 结果，所有字段必须有值 |
| Phase 3: 正文格式化 | 标题/列表/表格/代码块等 8 项 | 不变 |
| Phase 4: 可读性增强 | Emoji 标签 + 标题层级 | 不变 |
| Phase 5: 完整性校验 | 逐项检查 | **增强**：校验所有字段不为空 |

### frontmatter 统一规范

**所有文档使用相同的 9 个字段**，去掉 video-note 专用字段：

```yaml
---
title: "文档标题"           # 必填，从 H1 或文件名提取
aliases: []                 # 保留空数组
tags:                       # 必填，AI 从内容提取，至少 2 个
  - 标签1
  - 标签2
category: "AI视频生成"       # 必填，AI 分析决定，不允许空
created: 2026-02-24         # 必填，取文件创建日期
modified: 2026-02-24        # 必填，每次格式化更新
description: "一句话摘要"    # 必填，AI 从内容生成，不允许空
status: complete            # 必填，默认 complete
type: note                  # 必填，默认 note
cssclasses: []              # 保留空数组
---
```

### 字段必填规则

| 字段 | 规则 | 来源 |
|---|---|---|
| `title` | 必须有值 | H1 标题 > 文件名 |
| `aliases` | 允许空数组 `[]` | 保留原有 |
| `tags` | 至少 2 个标签 | analyze AI 提取 > 正文 #tag > 关键词提取 |
| `category` | 必须有值 | analyze AI 决定 |
| `created` | 必须有值 | 原有值 > 文件创建日期 > 当前日期 |
| `modified` | 必须有值 | 每次格式化更新为当前日期 |
| `description` | 必须有值 | analyze AI 生成 > 正文前 100 字 |
| `status` | 必须有值 | 原有值 > 默认 `complete` |
| `type` | 必须有值 | 原有值 > 默认 `note` |
| `cssclasses` | 允许空数组 `[]` | 保留原有 |

### 正文格式化规则

保留现有 8 个子项不变：

1. 标题规范（H-1 ~ H-7）
2. 列表规范（L-1 ~ L-7）
3. 表格规范（T-1 ~ T-5）
4. 代码块规范（C-1 ~ C-8）
5. 引用规范（Q-1 ~ Q-5）
6. 链接与图片规范（LK-1 ~ LK-5）
7. 行内格式规范（I-1 ~ I-6）
8. 空行与间距规范（S-1 ~ S-5）

### 可读性增强规则

保留现有 Emoji 标题标签和多级标题梳理规则不变。

---

## archive 子 skill 设计

### 职责

根据 analyze 的归档决策，将格式化后的文档移动到目标目录。

### 工作流

```
接收 analyze 的归档计划
    │
    ▼
展示归档计划表
    │
    ▼
用户确认（Y / 编辑 / 跳过某些文件）
    │
    ▼
执行移动：
  1. 目标目录不存在 → 自动创建
  2. 目标文件已存在 → 提示冲突，用户选择（覆盖/重命名/跳过）
  3. 移动成功 → 记录日志
```

### 归档计划表展示

```
📂 归档计划（共 8 个文件需要移动）

| # | 文件 | 当前位置 | → | 目标位置 | 信心 |
|---|------|---------|---|---------|------|
| 1 | 利用词序等级优化画面三法.md | AI视频生成/ | → | 不移动（已就位） | - |
| 2 | Claude Code SKill 构建指南.md | Claude Code/ | → | 不移动（已就位） | - |
| 3 | 别再用提示词去AI味了.md | 行业研究/ | → | AI视频生成/ | 高 |
| 4 | 新文档.md | 根目录 | → | PM方法论/ | 中 |

✅ 不移动: 2 个（已在正确位置）
📦 待移动: 2 个
⚠️ 低信心: 0 个

确认执行？(Y/n/编辑)
```

### 冲突处理

| 场景 | 处理方式 |
|---|---|
| 目标目录不存在 | 自动创建 |
| 目标文件已存在且内容相同 | 跳过，提示"已存在" |
| 目标文件已存在且内容不同 | 提示用户选择：覆盖 / 重命名(加时间戳后缀) / 跳过 |

### 安全规则

- **系统文件永不移动**：CLAUDE.md、对话历史.md、任务清单.md、仪表盘.md
- **移动前必须用户确认**，不自动执行
- **不删除源文件的备份**（用 Bash mv 命令原子移动）

---

## 批量模式设计

### 流程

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
[analyze] 批量分析所有文件
    │
    ▼
展示完整归档计划表
    │
    ▼
用户确认
    │
    ▼
[format] 批量格式化 + [archive] 批量归档
    │
    ▼
完成报告卡片
```

### 进度展示

保留现有卡片式进度展示规则（每 5 个文件更新一次进度条）。

### 限制

- 单次最多 1000 个文件
- 超过限制时警告并询问

---

## 与其他 skill 的协作

| 场景 | 流转 |
|---|---|
| 抖音视频入库 | douyin-content-analyzer → obsidian-knowledge-writer → formatter（格式化+归档） |
| 知识文档入库 | obsidian-knowledge-writer → formatter（格式化+归档） |
| 知识库整理 | 直接调用 formatter 完整模式 |
| 文档格式规范 | 直接调用 formatter 仅格式化模式 |

---

## 需要清理的内容

1. 删除对 `obsidian-frontmatter-standard.md` 的引用（文件不存在）
2. 去掉 video-note 专用字段（video_type、duration、language、difficulty、source）
3. 去掉 `type` 字段的 `video-note` 枚举值，统一为 `note | article | reference`
4. 删除 README.md（skill 不需要 README，SKILL.md 即为文档）
