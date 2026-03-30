---
name: daily-report
description: 从 Git 提交记录生成项目日报、文档变更、版本变更、功能迭代四份追踪文档，支持时间戳游标自动接续、AI 智能分析。当需要生成日报、查看团队进度、分析代码提交记录时使用。
---

# 项目日报生成器

## 概述

从 Git 仓库提交记录分析团队代码贡献，**一次性生成四份追踪文档**：

1. **项目日报** — AI 智能归纳的团队产出报告
2. **文档变更** — `docs/src/` 下的文档修改明细
3. **版本变更** — 代码提交记录（排除 `docs/`）
4. **功能迭代** — AI 产品视角的版本更新日志（semver）

**核心特性**：
- 时间戳游标：自动接续上次覆盖范围，不遗漏任何 commit
- 四份文档共享同一次数据采集，避免重复查询
- 自动更新汇总页，并维护功能迭代导航

**详细文档**：
- [游标机制详解](references/cursor-mechanism.md)
- [报告格式规范](references/report-formats.md)
- [Git 分析方法论](references/git-analysis-guide.md)
- [项目配置说明](references/project-config.md)

---

## 工作流程

### Step 1: 读取项目配置

**skill 的 memory 目录**: `~/.claude/skills/daily-report/memory/`

根据当前工作目录识别项目：
1. 尝试获取 git remote 名称：`git remote get-url origin`，提取仓库名
2. 若无 git remote，使用当前目录名

在 `memory/projects/{项目名}/config.md` 查找配置。

**有配置（非首次）**：读取项目名称、仓库路径、文档输出路径，直接进入 Step 2。

**无配置（首次）**：显示引导卡，通过对话收集三项信息并创建配置文件。详见 [项目配置说明](references/project-config.md)。

### Step 2: 读取游标，确定时间范围

检查游标文件 `memory/projects/{项目名}/progress-cursor.md`：

**有游标（非首次）**：
- `--since` = 游标中的 `last_until` 值
- `--until` = 当前时间
- 不询问用户，直接采集

**无游标（首次）**：
- 要求用户指定起始时间
- `--since` = 用户指定时间
- `--until` = 当前时间

详见 [游标机制详解](references/cursor-mechanism.md)。

### Step 3: 数据采集

执行以下 Git 命令采集数据：

1. 获取提交列表
2. 获取每个提交日期的星期（**必须用系统命令**）
3. 获取改动行数汇总
4. 获取每个 commit 的改动统计
5. 采集文档变更数据
6. 采集版本变更数据
7. 采集功能迭代数据（仅主分支）

详见 [Git 分析方法论](references/git-analysis-guide.md)。

### Step 4: AI 分析与报告生成

1. 按作者分组（合并同一人不同邮箱/姓名）
2. 按实际提交日期分组
3. 语义归纳个人产出
4. 识别活跃模块
5. 生成 AI 观察（可选）

### Step 5: 输出项目日报

按照 [报告格式规范](references/report-formats.md) 生成日报文档。

**写作原则**：
- 必须包含完整 frontmatter（version/title/author/lastUpdated）
- author 字段通过 `git config user.name` 动态获取
- 简报风，像人写给领导的工作汇报
- 个人产出按主题归纳，不按日期罗列
- 去掉技术细节，只保留业务描述
- 多分支开发时标注分支名

文件路径：`{文档输出路径}/项目追踪/YYYY-MM-DD/日报.md`

### Step 6: 生成文档变更记录

按时间倒序排列，文件路径去掉 `docs/src/` 前缀。

文件路径：`{文档输出路径}/项目追踪/YYYY-MM-DD/文档变更.md`

### Step 7: 生成版本变更记录

过滤规则：
- 跳过 merge commit
- 保留 feat/fix/refactor/perf/chore/docs
- 多分支时分组展示

文件路径：`{文档输出路径}/项目追踪/YYYY-MM-DD/版本变更.md`

### Step 8: 生成功能迭代文档

从主分支 commit 推断版本号变化（semver），生成产品视角的更新日志。

文件路径：`{文档输出路径}/功能迭代/YYYY-MM-DD-功能迭代-v{版本号}.md`

### Step 9: 更新汇总页

更新 `{文档输出路径}/index.md` 和 `{文档输出路径}/功能迭代/index.md`。

### Step 10: 更新游标

更新 `memory/projects/{项目名}/progress-cursor.md`：
- `last_until` = 本次采集的结束时间
- `last_report_date` = 本次报告日期
- `current_version` = 最新版本号（如有更新）

---

## 边界处理

### 空提交
若时间范围内无提交，提示用户并跳过报告生成，不更新游标。

### 首个 commit
第一个 commit 没有父提交，使用空 tree hash `4b825dc642cb6eb9a060e54bf899d69f82e12f3` 作为对比基准。

### 主分支识别
优先使用 `main`，若不存在则尝试 `master`。

---

## 注意事项

1. **星期计算**：必须使用系统命令 `date -j -f "%Y-%m-%d" "{日期}" "+%A"`，禁止 AI 推算
2. **VitePress 渲染**：表格前后必须有空行，frontmatter 在文件第一行
3. **语义归纳**：commit message 是英文时翻译为中文
4. **模块识别**：优先提取 src/ 下第一级目录作为模块名
