# Git 分析方法论

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 一、数据采集命令

### 1.1 获取提交列表
```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%H|%an|%ae|%ad|%s" --date=iso --all
```

**字段说明**：
- `%H`: commit hash
- `%an`: 作者名
- `%ae`: 作者邮箱
- `%ad`: 提交时间
- `%s`: commit message

### 1.2 获取星期
```bash
date -j -f "%Y-%m-%d" "{提交日期}" "+%A"
```

**映射表**：
- Monday → 周一
- Tuesday → 周二
- Wednesday → 周三
- Thursday → 周四
- Friday → 周五
- Saturday → 周六
- Sunday → 周日

**禁止 AI 自行推算星期，必须使用系统命令。**

### 1.3 获取改动统计
```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%an|%ae" --numstat --all
```

### 1.4 获取单个 commit 改动
```bash
git -C {仓库路径} diff --stat {commit}^..{commit} 2>/dev/null || \
  git -C {仓库路径} diff --stat 4b825dc642cb6eb9a060e54bf899d69f82e12f3 {commit}
```

> 第一个 commit 没有父提交，用空 tree hash 作为对比基准。

---

## 二、数据分析

### 2.1 按作者分组
合并同一人不同邮箱/姓名：
- 同邮箱 → 同一人
- 邮箱不同但姓名完全相同 → 同一人

### 2.2 按日期分组
将每个作者的 commit 按提交时间戳中的日期分组。

### 2.3 语义归纳
对每个人每天的 commit message 进行语义分析：
- 多个相关 commit 合并为一条工作描述
- 自然语言描述
- 英文 commit 翻译为中文
- 列出涉及的主要文件/目录

### 2.4 识别活跃模块
从文件改动路径提取模块信息（优先 src/ 下第一级目录）。

---

## 三、文档变更采集

```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%H|%an|%ad|%s" --date=format:"%H:%M" --all -- docs/src/
```

获取文件变更明细：
```bash
git -C {仓库路径} diff-tree --no-commit-id -r --name-status {commit} -- docs/src/
```

---

## 四、版本变更采集

```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%H|%an|%ad|%s" --date=format:"%H:%M" --all -- . ':!docs/'
```

---

## 五、功能迭代采集（仅主分支）

```bash
git -C {仓库路径} log --since="{开始时间}" --until="{结束时间}" \
  --format="%H|%an|%ad|%s" --date=format:"%H:%M" --first-parent main -- . ':!docs/'
```

> 若主分支名为 `master`，替换 `main` 为 `master`。
