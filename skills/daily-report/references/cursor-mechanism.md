# 游标机制详解

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 概述

游标机制确保日报生成不遗漏任何 commit，通过记录上次采集的结束时间，下次自动从该时间点继续。

---

## 游标文件位置

`~/.claude/skills/daily-report/memory/projects/{项目名}/progress-cursor.md`

---

## 游标文件格式

```markdown
# {项目名} - 进度游标

- current_version: {当前版本号，如 v1.2.3}
- last_until: {上次采集的结束时间，ISO 8601 格式}
- last_report_date: {上次生成报告的日期，YYYY-MM-DD}
```

**示例**：
```markdown
# boss-agi - 进度游标

- current_version: v0.3.0
- last_until: 2026-03-26T18:30:00+08:00
- last_report_date: 2026-03-26
```

---

## 时间范围确定逻辑

### 首次运行（无游标）
1. 询问用户指定起始时间
2. `--since` = 用户指定时间
3. `--until` = 当前时间

### 后续运行（有游标）
1. 读取 `last_until` 值
2. `--since` = `last_until`
3. `--until` = 当前时间
4. 不询问用户，直接采集

---

## 游标更新时机

在 Step 10（更新游标）执行：
1. 读取当前游标文件
2. 更新 `last_until` 为本次采集的结束时间
3. 更新 `last_report_date` 为本次报告日期
4. 保留 `current_version` 不变（除非功能迭代文档更新了版本号）

---

## 边界处理

### 空提交
- 若时间范围内无提交，提示用户并跳过报告生成
- 不更新游标

### 时间重叠
- 游标机制自然避免重叠，`--since` 使用上次的 `--until`

### 跨天采集
- 支持跨多天采集
- 报告标题使用 `{起始日期}~{结束日期}` 格式
