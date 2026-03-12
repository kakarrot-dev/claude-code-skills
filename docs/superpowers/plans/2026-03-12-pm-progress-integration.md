# PM Progress Integration 实施计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将独立的 project-progress skill 整合为 PM skill 的模式 E（pm:progress 子技能），新增时间戳游标机制，修复星期标注 bug。

**Architecture:** 新增 `skills/pm/progress/` 子技能目录，SKILL.md 从原 project-progress 迁移并增强（游标机制 + 记忆集成 + 星期修复）。PM 主入口新增模式 E 路由。删除独立的 `skills/project-progress/`。

**Tech Stack:** Claude Code Skills（skill.json + SKILL.md），Git CLI，Shell date 命令

**Spec:** `docs/superpowers/specs/2026-03-12-pm-progress-integration-design.md`

---

## Task 1: 创建 pm:progress 子技能配置

**Files:**
- Create: `skills/pm/progress/skill.json`

- [ ] **Step 1: 创建 skill.json**

```json
{
  "name": "pm:progress",
  "description": "从 Git 仓库提交记录生成 AI 智能日报，自动接续上次覆盖范围，确保每条 commit 不遗漏。"
}
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/progress/skill.json
git commit -m "feat(pm): add progress sub-skill config"
```

---

## Task 2: 创建 pm:progress SKILL.md

从原 `skills/project-progress/SKILL.md` 迁移，增加三项增强：
1. 时间戳游标机制（替代手动指定时间范围）
2. PM 记忆系统集成（自动读取项目配置）
3. 星期标注修复（系统命令计算，禁止 AI 推算）

**Files:**
- Create: `skills/pm/progress/SKILL.md`
- Reference: `skills/project-progress/SKILL.md`（原始版本，迁移后删除）

- [ ] **Step 1: 编写 SKILL.md**

完整内容如下（基于原版增强）：

````markdown
# 项目日报生成器

## 概述

你是项目进度分析专家。从 Git 仓库提交记录分析团队代码贡献，生成结构化 AI 智能日报。

**核心增强（相比独立版本）：**
- 时间戳游标：自动接续上次日报覆盖范围，不遗漏任何 commit
- 记忆集成：从 PM 项目配置自动读取仓库路径、项目名、输出目录
- 星期修复：所有日期的星期标注必须用系统命令计算

## 启动流程

### Step 1: 接收项目配置

从 PM 主入口接收的项目配置中提取：
- **项目名** → 报告标题、游标文件路径
- **仓库路径** → git log 执行目录（`代码仓库` 或 `仓库地址` 字段）
- **文档输出路径** → 日报保存位置（从 config.md 的文档输出配置推断）

如果配置中未指定日报路径，默认使用 `{仓库根目录}/docs/daily-reports/`。

### Step 2: 读取游标，确定时间范围

检查游标文件 `memory/projects/{项目名}/progress-cursor.md`：

**有游标（非首次）：**
- `--since` = 游标中的 `last_until` 值
- `--until` = 当前时间
- 不询问用户，直接采集

**无游标（首次）：**
- 要求用户指定起始时间（如"3月10号至今"、"最近3天"）
- `--since` = 用户指定时间
- `--until` = 当前时间

### Step 3: 数据采集

**3.1 获取提交列表**

```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%H|%an|%ae|%ad|%s" --date=iso --all
```

字段：`%H` commit hash · `%an` 作者 · `%ae` 邮箱 · `%ad` 时间 · `%s` message

**3.2 获取每个提交日期的星期**

对采集到的每个不同日期，用系统命令获取星期：

```bash
date -j -f "%Y-%m-%d" "{提交日期}" "+%A"
```

映射表：Monday→周一 · Tuesday→周二 · Wednesday→周三 · Thursday→周四 · Friday→周五 · Saturday→周六 · Sunday→周日

**禁止 AI 自行推算星期，必须使用上述命令的输出结果。**

**3.3 获取改动行数汇总**

```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%an|%ae" --numstat --all
```

**3.4 获取每个 commit 的改动统计**

对每个 commit 执行：

```bash
git -C {仓库路径} diff --stat {commit}^..{commit} 2>/dev/null || \
  git -C {仓库路径} diff --stat 4b825dc642cb6eb9a060e54bf899d69f82e12f3 {commit}
```

> 第一个 commit 没有父提交，用空 tree hash 作为对比基准。

### Step 4: AI 分析与报告生成

**4.1 按作者分组**

合并同一人不同邮箱/姓名：
- 同邮箱 → 同一人
- 邮箱不同但姓名完全相同 → 同一人

**4.2 按实际提交日期分组**

将每个作者的 commit 按 **commit 时间戳中的日期** 分组，标注格式为 `{M/D} {星期}`，星期来自 Step 3.2 的系统计算结果。

**4.3 语义归纳个人产出**

对每个人每天的 commit message 进行语义分析，**归纳**而非罗列：
- 多个相关 commit 合并为一条工作描述
- 自然语言描述（如"完成了用户登录模块的表单验证逻辑"）
- commit message 是英文时翻译为中文
- 列出涉及的主要文件/目录

**4.4 识别活跃模块**

从文件改动路径提取模块信息（优先 src/ 下第一级目录），统计：
- 每个模块的变动文件数
- 每个模块的贡献者
- 模块活跃度（活跃推进 / 小幅调整 / 仅修复）

**4.5 生成 AI 观察（可选）**

识别值得关注的信号：
- 某模块频繁改动 → 稳定性风险
- 提交集中在非工作时间
- 同一文件被多人修改 → 冲突风险
- 删除量远大于新增 → 重构清理

无明显观察点则省略。

### Step 5: 输出报告

**写作原则：**
- 简报风，像人写给领导的工作汇报，重结果轻过程
- 个人产出高度归纳，不逐条罗列 commit message
- 去掉技术细节（hash、文件路径），只保留业务描述
- 数据精确但表达简洁

**VitePress 渲染规范：**
- 必须包含 YAML frontmatter（title、date、tags）
- 表格前后必须有空行
- 不使用 emoji 作为标题前缀
- AI 观察用 `::: tip AI 观察` 容器
- 用 `**粗体**` 强调关键信息

**报告模板：**

单天标题：`项目日报 | {项目名} | {日期}`
跨天标题：`项目日报 | {项目名} | {起始日期}~{结束日期}`

```
---
title: {标题}
date: {YYYY-MM-DD}
tags:
  - 日报
  - {项目名}
---

# {标题}

## 今日摘要

{1-2 句话总结团队整体进展，简洁有力，可直接复制转发。}

## 团队动态

| 成员 | 产出 | 改动 |
|------|------|------|
| {姓名} | {一句话归纳主要产出} | +XX / -XX 行 |

## 进展详情

**{姓名}**

**{M/D} {星期}（星期来自系统计算） — {当天工作主题}**

- {高度归纳的工作描述}
  - {关键子步骤}
- 涉及：`{模块A}`、`{模块B}`

::: tip AI 观察
{仅有值得关注的信号时输出，否则省略}
:::
```

**格式注意事项：**
1. frontmatter `---` 在文件第一行，无前置空行
2. 表格列数一致，表头和分隔行不省略
3. 子列表与父项之间不加空行
4. 模块名用行内代码包裹
5. `::: tip` 容器前后必须有空行

### Step 6: 保存文件并更新游标

**保存报告：**
- 路径：从项目配置推断（如 boss-agi → `docs/src/项目追踪/YYYY-MM-DD-日报.md`）
- 无配置时默认 `{仓库根目录}/docs/daily-reports/YYYY-MM-DD.md`
- 目录不存在时自动创建
- 同名文件已存在时询问是否覆盖

**更新游标：**

写入 `memory/projects/{项目名}/progress-cursor.md`：

```markdown
# 日报游标

- last_until: {本次 --until 的 ISO 8601 时间}
- last_commit: {本次范围内最新 commit 的短 hash}
- last_report: {报告文件路径}
```

## 边界处理

### 无提交

```
---
title: 项目日报 | {项目名} | {日期}
date: {YYYY-MM-DD}
tags:
  - 日报
  - {项目名}
---

# 项目日报 | {项目名} | {日期}

## 今日摘要

今日无代码提交。
```

无提交时**不更新游标**（保持上次值，下次继续从同一时间点采集）。

### Merge commit

- merge commit 归纳为"合并了 XX 分支"
- merge commit 的改动行数**不算入**个人产出（避免重复计算）

### 大仓库（500+ commit）

- 提示用户提交较多，建议缩小范围
- 用户坚持则省略逐个 diff stat，只用 `--numstat` 汇总

### 游标丢失恢复

游标文件不存在但项目有历史日报时，从最新日报文件名推算截止日期作为兜底。

## 注意事项

- **语言**：报告始终简体中文，英文 commit message 翻译
- **隐私**：脱敏处理（密码、token 等）
- **客观性**：不做评价性判断
- **模块识别**：优先 src/ 下第一级目录，项目结构不同时智能适配
````

- [ ] **Step 2: Commit**

```bash
git add skills/pm/progress/SKILL.md
git commit -m "feat(pm): add progress sub-skill with cursor mechanism"
```

---

## Task 3: 更新 PM 主入口

**Files:**
- Modify: `skills/pm/SKILL.md`

需要修改 4 处：

- [ ] **Step 1: 新增模式 E 到工作模式列表**

在 `### 模式 D：AI 架构设计` 之后添加：

```markdown
### 模式 E：项目日报
**适用：** 生成团队代码提交日报
**流程：** 读取项目配置 → 读取游标 → 采集 git log → AI 分析 → 输出报告 → 更新游标
```

- [ ] **Step 2: 更新快速开始和路由逻辑**

将 `推荐工作模式（A/B/C/D + 理由）` 改为 `推荐工作模式（A/B/C/D/E + 理由）`。

在路由判断逻辑中添加：
```
- 提到"日报"、"进度"、"提交记录"、"周报" → 模式 E
```

- [ ] **Step 3: 新增 pm:progress 到子技能调度列表**

在执行中的调度子技能列表添加：
```markdown
   - `pm:progress` - 项目日报生成器
```

- [ ] **Step 4: 更新状态卡 Emoji**

在汇报规范中添加：
```
📊 日报生成器
```

- [ ] **Step 5: 更新 description frontmatter**

将 frontmatter 中的 description 更新为包含模式 E：

```
description: 协调产品开发工作流程，包括需求分析、设计协调、原型实现和项目日报，支持需求驱动/产品审查/快速执行/AI架构/项目日报五种模式。
```

- [ ] **Step 6: Commit**

```bash
git add skills/pm/SKILL.md
git commit -m "feat(pm): add mode E routing for progress sub-skill"
```

---

## Task 4: 删除独立 project-progress skill

**Files:**
- Delete: `skills/project-progress/skill.json`
- Delete: `skills/project-progress/SKILL.md`

- [ ] **Step 1: 删除文件**

```bash
rm -rf skills/project-progress/
```

- [ ] **Step 2: Commit**

```bash
git add -u skills/project-progress/
git commit -m "refactor: remove standalone project-progress skill (migrated to pm:progress)"
```

---

## Task 5: 更新 CLAUDE.md

**Files:**
- Modify: `CLAUDE.md`

- [ ] **Step 1: 移除 project-progress 独立条目**

删除 `**11. project-progress**` 整个段落。

- [ ] **Step 2: 更新 PM skill 描述**

在 PM skill 描述中，将角色列表中新增一行：
```
  - `pm:progress` - 项目日报生成器
```

- [ ] **Step 3: 更新 Skills 使用指南表格**

在「产品开发工具」表格中，将 `project-progress` 行改为 `pm`（模式 E）：

| Skill | 使用场景 | 输入 | 输出 |
|-------|---------|------|------|
| `pm`（模式 E） | 从 Git 提交生成项目日报 | 本地 Git 仓库 | AI 智能日报（Markdown） |

- [ ] **Step 4: 更新目录结构**

在目录结构中：
- 删除 `project-progress/` 条目
- 在 pm/ 下添加 `progress/` 子目录

- [ ] **Step 5: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: update CLAUDE.md for pm:progress integration"
```
