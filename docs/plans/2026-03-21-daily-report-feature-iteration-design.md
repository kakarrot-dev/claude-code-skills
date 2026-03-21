# daily-report 功能迭代文档设计

## 概述

为 daily-report skill 新增第 4 份输出文档——**功能迭代**，从 git commit 中提取用户可感知的产品变更，以标准 semver 版本号组织，生成类似软件版本更新日志的产品级文档。

## 核心设计

### 版本号推算

游标文件新增 `current_version` 字段（首次默认 `0.1.0`）。每次生成时扫描本次所有 commit message，按优先级递增版本号：

| commit 类型 | 版本递增 | 示例 |
|---|---|---|
| 含 `BREAKING CHANGE` 或 `!:` | major（1.0.0 → 2.0.0） | `feat!: 重写认证系统` |
| `feat` | minor（1.0.0 → 1.1.0） | `feat: 新增导出功能` |
| `fix` / `perf` | patch（1.0.0 → 1.0.1） | `fix: 修复登录闪退` |
| 仅 `chore` / `refactor` / `docs` / `test` | 不生成功能迭代文档 | `chore: 更新依赖` |

- 同一批 commit 中有多种类型时，取最高级别（breaking > feat > fix）
- 版本号只递增一次，不叠加

### 跳过条件

本次 commit 全部是 chore/refactor/docs/test，无用户可感知变更时，跳过功能迭代文档，其他三份照常生成。

### 文档内容

产品视角，面向终端用户，不出现模块名、文件名、commit hash。

内容分三个分类：
- **新功能**：`feat` 类型 commit
- **问题修复**：`fix` 类型 commit
- **体验优化**：`perf` + 其他改善类 commit
- 空分类直接省略

每条用产品语言重写 commit message。

### 输出模板

文件路径：`{文档输出路径}/项目追踪/YYYY-MM-DD-功能迭代.md`

不使用 frontmatter，直接以 H1 开头（与文档变更、版本变更保持一致）：

```markdown
# v1.4.0 功能迭代 | {项目名} | {M/D}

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

### 与现有流程的集成

**生成时机**：在 Step 7（版本变更）之后，新增 Step 7.5。复用 Step 3.6 已采集的代码 commit 数据，不额外查询 git。

**游标更新**：Step 9 的游标文件新增字段：

```
- current_version: 1.4.0
```

**汇总页和 sidebar**：
- 新增 `功能迭代.md` 汇总页，记录每次版本号、日期、关键变更
- sidebar 的 `/项目追踪/` 下新增"功能迭代"分组
