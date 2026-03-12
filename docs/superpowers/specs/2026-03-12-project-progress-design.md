# project-progress Skill 设计文档

> 日期：2026-03-12
> 状态：已确认

## 概述

独立 Skill，从本地 Git 仓库分析团队代码提交记录，生成 AI 智能日报，用于向上级汇报项目进展和团队产出。

## 核心需求

- **场景**：项目日报，向上级汇报团队每日产出
- **数据源**：本地 Git 仓库（git log），GitLab 项目
- **输出**：Markdown 文件，AI 智能摘要
- **仓库支持**：先单仓库，后续扩展多仓库

## 技术方案

**方案 A：纯 Prompt 驱动**（已选定）

- 零依赖，无脚本维护
- Claude 直接通过 `git log` 命令采集数据
- 利用 AI 语义理解归纳每个人的工作内容
- 适合团队 < 20 人、日均 commit < 100 的场景

## Skill 结构

```
skills/project-progress/
├── skill.json          # name: "project-progress"
└── SKILL.md            # 完整行为定义
```

## 启动流程

1. 用户调用 `/project-progress`
2. 检测 cwd 是否是 Git 仓库
   - 是 → 自动使用当前仓库
   - 否 → 询问仓库路径
3. 询问报告时间范围（默认"今天"，支持自定义）
4. 执行数据采集 → AI 分析 → 生成报告

## 数据采集

```bash
# 获取指定时间范围内所有提交
git log --since="YYYY-MM-DD 00:00" --until="YYYY-MM-DD 23:59" \
  --format="%H|%an|%ae|%ad|%s" --date=short --all

# 每个 commit 的改动统计
git diff --stat <commit>^..<commit>
```

采集字段：
- 作者姓名 + 邮箱（去重同一人不同设备提交）
- 提交时间
- commit message（核心语义来源）
- 增/删行数、涉及文件

## 报告输出格式

```markdown
# 项目日报 - {项目名} - {日期}

## 📊 今日概览
> {1-2 句话总结，可直接转发给上级}

- 活跃成员：X 人
- 总提交：X 次
- 代码变动：+XXX / -XXX 行
- 主要推进模块：模块A、模块B

## 👥 个人产出

### 张三（zhangsan@company.com）
**提交 X 次 | +XX / -XX 行**

- 完成了用户登录模块的表单验证逻辑
- 修复了密码重置流程的边界情况
- 涉及文件：src/auth/*, src/utils/validator.ts

## 🔍 模块动态
| 模块 | 变动文件数 | 贡献者 | 状态 |
|------|-----------|--------|------|
| auth/ | 5 | 张三 | 活跃推进 |
| order/ | 3 | 李四 | 活跃推进 |

## 💡 AI 观察
> {识别风险信号、管理洞察}
```

**保存路径**：`{仓库根目录}/docs/daily-reports/YYYY-MM-DD.md`

## 边界处理

- 当天无提交 → 生成"今日无代码提交"简报
- 仓库无 remote → 正常工作（只用本地 git log）
- commit message 为英文 → AI 翻译为中文摘要

## 后续扩展

- 支持多仓库汇总到一份报告
- 支持 GitLab API 获取 MR/Pipeline 数据
- 支持周报/Sprint 回顾模式
