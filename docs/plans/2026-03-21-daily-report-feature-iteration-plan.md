# daily-report 功能迭代文档 实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 daily-report skill 新增第 4 份输出文档"功能迭代"，AI 从 commit 中提取产品级变更，以 semver 版本号组织输出。

**Architecture:** 在现有 SKILL.md 中插入 Step 7.5，复用 Step 3.6 采集的代码 commit 数据。游标文件新增 current_version 字段维护版本号连续性。

**Tech Stack:** Markdown skill 文件编辑，无代码依赖。

**设计文档:** `docs/plans/2026-03-21-daily-report-feature-iteration-design.md`

---

### Task 1: 更新概述和 frontmatter

**Files:**
- Modify: `skills/daily-report/SKILL.md:1-20`
- Modify: `skills/daily-report/skill.json`

**Step 1: 更新 skill.json description**

将 description 中的"三份"改为"四份"，新增"功能迭代"：

```json
{
  "name": "daily-report",
  "description": "从 Git 提交记录生成项目日报、文档变更、版本变更、功能迭代四份追踪文档，支持时间戳游标自动接续、AI 智能分析。当需要生成日报、查看团队进度、分析代码提交记录时使用。"
}
```

**Step 2: 更新 SKILL.md frontmatter 的 description**

同步修改 frontmatter 中的 description，与 skill.json 保持一致。

**Step 3: 更新概述段落**

将第 10 行 `**一次性生成三份追踪文档**` 改为 `**一次性生成四份追踪文档**`。

在第 14 行（版本变更）之后新增：
```markdown
4. **功能迭代**（`YYYY-MM-DD-功能迭代.md`）— AI 产品视角的版本更新日志（semver）
```

将核心特性中的"三份文档"改为"四份文档"。

**Step 4: Commit**

```bash
git add skills/daily-report/skill.json skills/daily-report/SKILL.md
git commit -m "feat(daily-report): 更新概述，三份文档扩展为四份"
```

---

### Task 2: 新增 Step 7.5 功能迭代生成逻辑

**Files:**
- Modify: `skills/daily-report/SKILL.md` — 在 Step 7（第 302 行 ` ``` ` 结束后）和 Step 8（第 304 行）之间插入

**Step 1: 在 Step 7 和 Step 8 之间插入以下内容**

```markdown
### Step 7.5: 生成功能迭代文档

复用 Step 3.6 采集的代码 commit 数据，不额外查询 git。

**7.5.1 判断是否生成**

扫描本次所有 commit message，提取 conventional commit 类型。如果全部是 `chore` / `refactor` / `docs` / `test`（无用户可感知变更），**跳过本步骤**，其他三份文档照常生成。

**7.5.2 版本号推算**

读取游标中的 `current_version`（首次默认 `0.1.0`）。按优先级递增：

| commit 类型 | 版本递增 | 示例 |
|---|---|---|
| 含 `BREAKING CHANGE` 或 `!:` | major（1.0.0 → 2.0.0） | `feat!: 重写认证系统` |
| `feat` / `feat(scope):` | minor（1.0.0 → 1.1.0） | `feat: 新增导出功能` |
| `fix` / `perf` | patch（1.0.0 → 1.0.1） | `fix: 修复登录闪退` |

同一批 commit 中有多种类型时，取最高级别（breaking > feat > fix）。版本号只递增一次，不叠加。

**7.5.3 内容分类**

将 commit 按以下规则分为三类：

- **新功能**：`feat` 类型
- **问题修复**：`fix` 类型
- **体验优化**：`perf` 类型 + 其他有用户可感知改善的 commit

每条用产品语言重写 commit message：
- 面向终端用户描述，不出现模块名、文件名、commit hash
- 英文 commit message 翻译为中文
- 多个相关 commit 可合并为一条描述
- 空分类直接省略

**7.5.4 文档模板**

文件路径：`{文档输出路径}/项目追踪/YYYY-MM-DD-功能迭代.md`

**不使用 frontmatter**，直接以 H1 开头：

```markdown
# v{版本号} 功能迭代 | {项目名} | {M/D}

## 新功能

- 新增XX功能，支持用户进行XX操作
- 上线XX模块，提供XX能力

## 问题修复

- 修复了XX场景下的XX问题
- 解决了XX操作时偶发的XX异常

## 体验优化

- 优化了XX流程的响应速度
- 改善了XX页面的交互体验
```
```

**Step 2: Commit**

```bash
git add skills/daily-report/SKILL.md
git commit -m "feat(daily-report): 新增 Step 7.5 功能迭代生成逻辑"
```

---

### Task 3: 更新 Step 8 汇总页和 sidebar

**Files:**
- Modify: `skills/daily-report/SKILL.md:304-325`

**Step 1: 更新 8.1 汇总页部分**

将"三个汇总页"改为"四个汇总页"，新增：
```markdown
- `功能迭代.md` — 新增一行，包含版本号、日期、关键变更摘要
```

**Step 2: 更新 8.2 sidebar 部分**

新增：
```markdown
- **功能迭代** 分组：新增 `{ text: 'v{版本号}', link: '/项目追踪/YYYY-MM-DD-功能迭代' }`
```

**Step 3: Commit**

```bash
git add skills/daily-report/SKILL.md
git commit -m "feat(daily-report): Step 8 新增功能迭代汇总页和 sidebar"
```

---

### Task 4: 更新 Step 9 游标格式

**Files:**
- Modify: `skills/daily-report/SKILL.md:327-343`

**Step 1: 更新游标模板**

在游标模板中新增 `current_version` 字段：

```markdown
# 日报游标

- last_until: {本次 --until 的 ISO 8601 时间}
- last_commit: {本次范围内最新 commit 的短 hash}
- last_report: {报告文件路径}
- current_version: {当前版本号，如 1.4.0}
```

**Step 2: Commit**

```bash
git add skills/daily-report/SKILL.md
git commit -m "feat(daily-report): Step 9 游标新增 current_version 字段"
```

---

### Task 5: 更新边界处理

**Files:**
- Modify: `skills/daily-report/SKILL.md:345-387`

**Step 1: 在"无提交"边界处理中补充说明**

在"无提交时**不更新游标**"后追加：功能迭代文档也不生成。

**Step 2: 新增"无可感知变更"边界处理**

在"游标丢失恢复"之后新增：

```markdown
### 无用户可感知变更

本次 commit 全部是 chore/refactor/docs/test 时：
- 功能迭代文档**不生成**
- 版本号**不递增**（游标中 current_version 保持不变）
- 其他三份文档照常生成
```

**Step 3: Commit**

```bash
git add skills/daily-report/SKILL.md
git commit -m "feat(daily-report): 补充功能迭代相关边界处理"
```

---

### Task 6: 更新项目 CLAUDE.md

**Files:**
- Modify: `/Users/kakarrot/Developer/skillsets/.claude/CLAUDE.md`

**Step 1: 更新 daily-report 在 CLAUDE.md 中的描述**

找到 CLAUDE.md 中 pm skill 的 `pm:progress` 描述（已迁移为 daily-report），确认描述是否需要更新。如已有 daily-report 相关描述，将"三份"改为"四份"，补充"功能迭代"。

**Step 2: Commit**

```bash
git add .claude/CLAUDE.md
git commit -m "docs: 更新 CLAUDE.md 中 daily-report 描述"
```

---

### Task 7: 验证

**Step 1: 通读修改后的 SKILL.md**

完整阅读 `skills/daily-report/SKILL.md`，检查：
- [ ] 概述中"四份文档"表述一致
- [ ] Step 7.5 位置正确（在 Step 7 和 Step 8 之间）
- [ ] Step 8 汇总页和 sidebar 包含功能迭代
- [ ] Step 9 游标模板包含 current_version
- [ ] 边界处理覆盖"无可感知变更"场景
- [ ] 无遗漏的"三份"字样

**Step 2: 检查 skill.json**

确认 description 已更新。
