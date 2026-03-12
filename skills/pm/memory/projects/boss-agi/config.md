# boss-agi 项目配置

## 基本信息
- **项目名称：** boss-agi
- **项目描述：** 清海 — 超级 AI 企业助理，多通道智能助理（飞书+Telegram），主动感知公司状态、跟进任务、提醒异常，需要决策时升级给老板
- **仓库地址：** git@gitlab.e-idear.com:enginer/boss-agi.git
- **产品定位：** B端企业内部 AI 助理

## 技术栈
- **语言：** Python 3.10+
- **包管理：** uv
- **数据库：** MongoDB + Qdrant（向量索引）
- **AI 模型：** Anthropic Claude（httpx 直连，不用官方 SDK）
- **向量嵌入：** OpenAI Embeddings
- **通道：** Telegram Bot、飞书 Bot
- **Lint：** ruff（100 字符行宽）

## 目录结构
- **主应用路径：** `scripts/`
- **技能定义：** `skills/`
- **文档站：** `docs/`（VitePress，srcDir: `src`）
- **运行时目录：** `data/`、`knowledge/`（不提交）

## 分支策略
- **主分支：** main

## 文档输出
- **文档根目录：** `docs/src/`（VitePress 内容目录）
- **5 个栏目：**
  - 项目追踪（团队日报） → `docs/src/项目追踪/`
  - 产品文档（需求/架构，不涉及代码） → `docs/src/产品文档/`
  - 技术文档（技术规范/代码文档） → `docs/src/技术文档/`
  - 系列教程（AI 知识教程） → `docs/src/系列教程/`
  - 前沿论文（AI 论文解读） → `docs/src/前沿论文/`
- **文件命名：** 中文目录名 + 中文文件名
