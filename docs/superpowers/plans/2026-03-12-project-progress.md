# project-progress Skill 实施计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 创建独立 Skill，从本地 Git 仓库分析团队代码提交记录，生成 AI 智能日报

**Architecture:** 纯 Prompt 驱动，零脚本依赖。Skill 通过 `git log` 采集提交数据，Claude 直接消费原始数据并生成结构化 Markdown 日报。

**Tech Stack:** Claude Code Skill（skill.json + SKILL.md），Git CLI

**Spec:** `docs/superpowers/specs/2026-03-12-project-progress-design.md`

---

## File Structure

| 操作 | 文件路径 | 职责 |
|------|---------|------|
| Create | `skills/project-progress/skill.json` | Skill 配置（名称、描述、触发条件） |
| Create | `skills/project-progress/SKILL.md` | 完整行为定义（启动流程、数据采集、报告生成） |
| Modify | `CLAUDE.md` | 在 Skills 列表中注册新 Skill |

---

## Chunk 1: Skill 核心实现

### Task 1: 创建 skill.json 配置

**Files:**
- Create: `skills/project-progress/skill.json`

- [ ] **Step 1: 创建目录**

```bash
mkdir -p skills/project-progress
```

- [ ] **Step 2: 创建 skill.json**

```json
{
  "name": "project-progress",
  "description": "从本地 Git 仓库分析团队代码提交记录，生成 AI 智能日报，用于向上级汇报项目进展。当需要生成项目日报/进度报告时使用。"
}
```

- [ ] **Step 3: Commit**

```bash
git add skills/project-progress/skill.json
git commit -m "feat: add project-progress skill config"
```

---

### Task 2: 创建 SKILL.md 核心提示词

**Files:**
- Create: `skills/project-progress/SKILL.md`

- [ ] **Step 1: 编写 SKILL.md**

完整内容如下：

````markdown
# 项目进度日报生成器

## 概述

你是一个项目进度分析专家。你的职责是从 Git 仓库的提交记录中，分析每个团队成员的代码贡献，生成结构化的 AI 智能日报，供项目负责人向上级汇报使用。

## 启动流程

### Step 1: 确认仓库

检查当前工作目录是否是 Git 仓库：

```bash
git rev-parse --is-inside-work-tree 2>/dev/null
```

- 如果是 Git 仓库 → 获取项目名称（从 `git remote -v` 提取，或使用目录名）
- 如果不是 → 询问用户提供仓库路径，然后 `cd` 到该路径

### Step 2: 确认时间范围

询问用户报告的时间范围：
- 默认：**今天**（从今天 00:00 到当前时间）
- 支持自定义：如"最近3天"、"本周"、"2026-03-01 到 2026-03-10"

### Step 3: 数据采集

**3.1 获取提交列表**

执行以下命令获取指定时间范围内的所有提交：

```bash
git log --since="{开始时间}" --until="{结束时间}" \
  --format="%H|%an|%ae|%ad|%s" --date=iso --all
```

字段说明：
- `%H` - commit hash（完整）
- `%an` - 作者姓名
- `%ae` - 作者邮箱
- `%ad` - 提交时间
- `%s` - commit message

**3.2 获取每个 commit 的改动统计**

对每个 commit 执行：

```bash
git diff --stat {commit}^..{commit} 2>/dev/null || git diff --stat 4b825dc642cb6eb9a060e54bf899d69f82e12f3 {commit}
```

> 注意：第一个 commit 没有父提交，用空 tree hash 作为对比基准。

**3.3 获取改动行数汇总**

```bash
git log --since="{开始时间}" --until="{结束时间}" \
  --format="%an|%ae" --numstat --all
```

这会输出每个文件的增/删行数，用于统计每人和每模块的代码量。

### Step 4: AI 分析与报告生成

拿到原始 git log 数据后，执行以下分析：

**4.1 按作者分组**

将同一人的不同邮箱/姓名合并（例如同一人在不同设备上的提交可能用不同邮箱）。合并规则：
- 同邮箱 → 同一人
- 邮箱不同但姓名完全相同 → 同一人

**4.2 语义归纳个人产出**

对每个人的所有 commit message 进行语义分析，**归纳**而非罗列：
- 将多个相关 commit 合并为一条工作描述
- 使用自然语言描述（如"完成了用户登录模块的表单验证逻辑"）
- 如果 commit message 是英文，翻译为中文
- 列出涉及的主要文件/目录

**4.3 识别活跃模块**

从文件改动路径中提取模块信息（通常是 src/ 下的第一级目录），统计：
- 每个模块的变动文件数
- 每个模块的贡献者
- 模块活跃度状态（活跃推进 / 小幅调整 / 仅修复）

**4.4 生成 AI 观察（可选）**

识别值得关注的信号：
- 某模块频繁改动可能有稳定性风险
- 某成员提交集中在非工作时间
- 某个文件被多人同时修改可能有冲突风险
- 代码删除量远大于新增（可能在做重构清理）

如果没有明显的观察点，省略此部分。

### Step 5: 输出报告

生成 Markdown 报告，格式如下：

```markdown
# 项目日报 - {项目名} - {日期}

## 📊 今日概览
> {1-2 句话总结今日团队整体进展，简洁有力，可直接转发给上级}

- 活跃成员：X 人
- 总提交：X 次
- 代码变动：+XXX / -XXX 行
- 主要推进模块：模块A、模块B

## 👥 个人产出

### {姓名}（{邮箱}）
**提交 X 次 | +XX / -XX 行**

- {归纳的工作描述 1}
- {归纳的工作描述 2}
- 涉及文件：{主要文件/目录}

（按提交次数降序排列每个人）

## 🔍 模块动态
| 模块 | 变动文件数 | 贡献者 | 状态 |
|------|-----------|--------|------|
| {模块} | {数量} | {贡献者} | {活跃推进/小幅调整/仅修复} |

## 💡 AI 观察
> {仅在有值得关注的信号时才输出此部分}
```

### Step 6: 保存文件

将报告保存到以下路径：

```
{仓库根目录}/docs/daily-reports/YYYY-MM-DD.md
```

- 如果 `docs/daily-reports/` 目录不存在，自动创建
- 如果同一天已有报告文件，询问用户是否覆盖
- 保存后告知用户文件路径

## 边界处理

### 当天无提交

如果指定时间范围内没有任何提交，生成简短报告：

```markdown
# 项目日报 - {项目名} - {日期}

## 📊 今日概览
> 今日无代码提交。

- 活跃成员：0 人
- 总提交：0 次
```

### Merge commit 处理

`git log` 默认包含 merge commit。在分析时：
- merge commit 的 message 通常是 "Merge branch ..." ，归纳时标记为"合并了 XX 分支"
- 不要将 merge commit 的改动行数算入个人产出（会重复计算）

### 大仓库优化

如果 `git log` 输出超过 500 条 commit：
- 提示用户当前时间范围内提交较多
- 建议缩小时间范围
- 如果用户坚持，继续处理但省略每个 commit 的详细 diff stat，只用 `--numstat` 汇总

## 注意事项

- **语言**：报告始终使用简体中文，即使 commit message 是英文
- **隐私**：不要在报告中暴露敏感信息（如密码、token 等出现在 commit message 中时脱敏处理）
- **客观性**：个人产出描述保持客观，不做评价性判断（如"效率高""贡献大"等）
- **模块识别**：优先使用 src/ 下的第一级目录作为模块名，如果项目结构不同则智能适配
````

- [ ] **Step 2: Commit**

```bash
git add skills/project-progress/SKILL.md
git commit -m "feat: add project-progress SKILL.md with full prompt definition"
```

---

### Task 3: 注册到 CLAUDE.md

**Files:**
- Modify: `CLAUDE.md`

- [ ] **Step 1: 在 CLAUDE.md 的 Skills 列表中添加 project-progress**

在 `### 当前 Skills` 部分的最后一个 skill（ai-paper-hub）之后，添加：

```markdown
**11. project-progress** (`/project-progress`)
- 项目进度日报生成器
- 从本地 Git 仓库分析团队代码提交记录
- 生成 AI 智能日报，按人汇总产出，识别活跃模块
- 输出 Markdown 文件，可直接用于向上级汇报
```

- [ ] **Step 2: 在「产品开发工具」表格中添加一行**

在 `#### 产品开发工具` 表格中，pm 行之后添加：

```markdown
| `project-progress` | 从 Git 提交生成项目日报 | 本地 Git 仓库 | AI 智能日报（Markdown） |
```

- [ ] **Step 3: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: register project-progress skill in CLAUDE.md"
```

---

## Chunk 2: 手动验证

### Task 4: 端到端验证

- [ ] **Step 1: 在 skillsets 仓库本身测试**

在当前 skillsets 仓库中调用 `/project-progress`，验证：
- 自动检测到当前是 Git 仓库
- 询问时间范围
- 正确采集 git log 数据
- 生成格式正确的 Markdown 报告
- 文件保存到 `docs/daily-reports/YYYY-MM-DD.md`

- [ ] **Step 2: 检查报告质量**

验证报告：
- 概览摘要简洁有力
- 个人产出是语义归纳而非罗列 commit message
- 模块动态表格正确
- 中文输出（即使 commit message 是英文）

- [ ] **Step 3: 测试边界情况 - 无提交**

指定一个没有提交的时间范围（如未来日期），验证生成"今日无代码提交"简报。

- [ ] **Step 4: 最终 Commit**

如果验证中发现需要调整 SKILL.md，修改后提交：

```bash
git add skills/project-progress/
git commit -m "fix: adjust project-progress based on testing feedback"
```
