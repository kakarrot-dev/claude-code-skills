# PM Skill 迭代：整合项目日报功能

## 概述

将独立的 `project-progress` skill 整合为 PM skill 的模式 E（项目日报），作为子技能 `pm:progress`。同时修复日报中星期标注错误的 bug，新增时间戳游标机制确保每条 commit 都不遗漏。

## 迭代目标

1. 将 project-progress 整合为 PM 模式 E（pm:progress 子技能）
2. 删除独立的 project-progress skill
3. 充分利用 PM 记忆系统（自动读取项目配置，免确认）
4. 修复星期标注 bug（用系统命令计算，不靠 AI 推算）
5. 新增时间戳游标机制，防止 commit 遗漏

## 架构变更

### 新增子技能 pm:progress

```
skills/pm/
├── SKILL.md                  # 主入口，新增模式 E 路由
├── architect/
├── ai-architect/
├── designer/
├── developer/
├── progress/                 # 新增
│   ├── skill.json            # name: "pm:progress"
│   └── SKILL.md              # 从 project-progress 迁移 + 增强
└── memory/
```

### 删除独立 skill

```
skills/project-progress/      # 整个删除
```

### PM 主入口变更

`pm/SKILL.md` 新增模式 E：

```
模式 E：项目日报
适用：生成团队代码提交日报
流程：读取项目配置 → 读取游标 → 采集 git log → AI 分析 → 输出报告 → 更新游标
```

路由判断：用户提到"日报"、"进度"、"提交记录"等关键词 → 模式 E

子技能调度列表新增：`pm:progress` - 项目日报生成器

## 时间戳游标机制

### 游标文件

路径：`memory/projects/{项目名}/progress-cursor.md`

内容格式：
```markdown
# 日报游标

- last_until: 2026-03-11T19:05:00+08:00
- last_commit: 311921f8
- last_report: docs/daily-reports/2026-03-11.md
```

### 生成逻辑

**有游标时（常规日报）：**
- `--since` = `last_until`（上次日报截止时间）
- `--until` = 当前时间
- 自动执行，不询问时间范围

**无游标时（首次）：**
- 要求用户指定起始时间（如"3月10号至今"）
- `--since` = 用户指定时间
- `--until` = 当前时间

**生成完成后：**
- 更新游标文件（写入本次 `--until` 时间和最新 commit hash）

### 游标恢复

游标文件丢失时，可从上一份日报文件名推算截止日期作为兜底。

## PM 记忆系统集成

### 启动时自动读取

pm:progress 被调度时，从主入口接收项目配置：

- **项目名** → 报告标题、游标文件路径
- **仓库路径** → git log 执行目录（不再需要用户确认仓库）
- **文档输出路径** → 日报保存位置（从 config.md 读取，无配置则默认 `docs/daily-reports/`）

### 新项目适配

PM 记忆中无该项目 config.md 时，走 PM 已有的新项目引导流程配置完成后再执行。

### 不写入记忆

日报生成不往 decisions.md / lessons.md 写内容，只维护游标文件。

## 日报内容修正

### 星期标注修复

数据采集阶段用 shell 命令获取每个提交日期的星期：

```bash
date -j -f "%Y-%m-%d" "{提交日期}" "+%A"
```

映射为中文星期（Monday→周一 等），直接写入报告。禁止 AI 自行推断星期。

### 报告模板微调

1. **标题格式**：
   - 单天：`项目日报 | {项目名} | {日期}`
   - 跨天：`项目日报 | {项目名} | {起始日期}~{结束日期}`
2. **日期分组标注**：`3/11 周三` 中的星期必须来自系统计算

### 不变部分

- 按作者分组、语义归纳、模块识别、AI 观察等分析逻辑
- VitePress 渲染规范
- 边界处理（无提交、merge commit、大仓库）

## 文件变更清单

| 操作 | 文件 | 说明 |
|------|------|------|
| 新建 | `skills/pm/progress/skill.json` | 子技能配置 |
| 新建 | `skills/pm/progress/SKILL.md` | 日报生成逻辑（从 project-progress 迁移 + 增强） |
| 修改 | `skills/pm/SKILL.md` | 新增模式 E 路由 + pm:progress 调度 |
| 删除 | `skills/project-progress/skill.json` | 移除独立 skill |
| 删除 | `skills/project-progress/SKILL.md` | 移除独立 skill |
| 修改 | `CLAUDE.md` | 更新 skill 列表，project-progress → pm:progress |
