# 报告格式规范

**版本**: v1.1
**更新日期**: 2026-03-28

---

## 一、项目日报格式

### 文件命名与目录结构
- 目录：`YYYY-MM-DD/`
- 文件：`YYYY-MM-DD/日报.md`

### 文档结构
```markdown
---
version: {项目版本号}
title: YYYY-MM-DD 项目日报
author: {通过 git config user.name 获取}
lastUpdated: YYYY-MM-DD
---

# YYYY-MM-DD 项目日报

**日期**: YYYY-MM-DD (DayOfWeek)
**提交数**: XX commits (分支标注，如 main: 7, v2: 11)
**参与人员**: X 人

## 团队产出概览

### {姓名} (X commits, +XXX -XXX, 分支名)

**{工作主题一}**
- {高度归纳的工作描述}
- {关键子步骤}

**{工作主题二}**
- {高度归纳的工作描述}

### {姓名2} (X commits, +XXX -XXX, 分支名)

...

## 代码变动统计

| 分支 | 提交数 | 新增行数 | 删除行数 | 净增长 |
|------|--------|----------|----------|--------|
| main | X | +XXX | -XXX | +XXX |
| v2 | X | +XXX | -XXX | +XXX |
| 合计 | X | +XXX | -XXX | +XXX |

## 活跃模块

| 模块 | 变动次数 | 主要贡献者 |
|------|---------|-----------|
| {模块名} | X | {姓名} |

## AI 观察

{仅有值得关注的信号时输出，分析团队协作模式、技术方向、风险点等}
```

### 写作原则
- 必须包含完整 frontmatter（version/title/author/lastUpdated）
- author 字段通过 `git config user.name` 动态获取，不要抄已有文档
- 简报风，像人写给领导的工作汇报
- 个人产出按主题归纳，不按日期罗列
- 去掉技术细节（hash、文件路径）
- 多分支开发时标注分支名
- 数据精确但表达简洁

---

## 二、文档变更格式

### 文件命名与目录结构
- 目录：`YYYY-MM-DD/`
- 文件：`YYYY-MM-DD/文档变更.md`

### 文档结构
```markdown
# YYYY-MM-DD 文档变更

**统计周期**: YYYY-MM-DD HH:MM ~ YYYY-MM-DD HH:MM

| 时间 | 作者 | 变更说明 |
|------|------|----------|
| YYYY-MM-DD HH:MM | {作者} | {commit message 第一行}<br>{详细说明（可选）} |
```

### 注意事项
- 不使用 frontmatter
- 按时间倒序排列
- 文件路径去掉 `docs/src/` 前缀
- 多行说明用 `<br>` 分隔

---

## 三、版本变更格式

### 文件命名与目录结构
- 目录：`YYYY-MM-DD/`
- 文件：`YYYY-MM-DD/版本变更.md`

### 文档结构
```markdown
# YYYY-MM-DD 版本变更

**统计周期**: YYYY-MM-DD HH:MM ~ YYYY-MM-DD HH:MM

## {分支名} 分支

| 时间 | 作者 | 类型 | 说明 |
|------|------|------|------|
| YYYY-MM-DD HH:MM | {作者} | feat/fix/refactor | {commit message} |

## {分支名2} 分支

本周期 {分支名2} 分支无代码提交，所有变更均为文档更新。
```

### 过滤规则
- 跳过 merge commit
- 保留 feat/fix/refactor/perf/chore/docs
- 多分支时分组展示

---

## 四、功能迭代格式

### 文件命名
`YYYY-MM-DD-功能迭代-v{版本号}.md`

### 文档结构
```markdown
# v{版本号} 功能迭代

**发布日期**: {YYYY-MM-DD}

## 新功能
- {功能描述}

## 问题修复
- {修复描述}

## 体验优化
- {优化描述}
```

### 版本号规则
- 遵循 semver 规范
- 从 commit message 推断版本变化
