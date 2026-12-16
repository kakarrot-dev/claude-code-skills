<div align="center">
  <img src=".github/assets/logo.svg" alt="Claude Code Skills 标志" width="88" height="88">
  <h1>Claude Code Skills</h1>
  <p>在 Claude Code 里调用个人技能，完成内容创作、知识整理、产品开发和技术调研。</p>
  <a href="#安装"><img src="https://img.shields.io/badge/Claude_Code-Skills-2c6f75?style=flat-square" alt="安装 Claude Code Skills"></a>
  <a href="#skills-一览"><img src="https://img.shields.io/badge/主技能-17-b7791f?style=flat-square" alt="17 个主技能"></a>
  <a href="#关键子-skill-流水线"><img src="https://img.shields.io/badge/子技能-32-403d36?style=flat-square" alt="32 个子技能"></a>
</div>

从 [Skills 一览](#skills-一览) 选一个任务。按[安装说明](#安装)将技能链接到 `~/.claude/skills` 后，在 Claude Code 中输入 `/pm` 即可启动产品工作流。

## 目录

- [安装](#安装)
- [使用](#使用)
- [Skills 一览](#skills-一览)
- [仓库结构](#仓库结构)
- [开发指南](#开发指南)
- [贡献规范](#贡献规范)
- [License](#license)

## 安装

> [!NOTE]
> `make link` 会保留 `~/.claude/skills/` 下已有的同名文件、目录和链接。指向当前仓库对应目录的链接可以重复使用。

先克隆仓库，查看 `skills/` 下的目录名。只想浏览源码可以停在这里。

```bash
git clone https://github.com/kakarrot-dev/claude-code-skills.git ~/Developer/claude-code-skills
ls ~/Developer/claude-code-skills/skills/
```

把技能和共享工具目录 `_shared` 链接到 Claude Code。

```bash
cd ~/Developer/claude-code-skills && make link
```

看到 `All skills linked successfully!` 就可以开始使用。遇到 `Conflict` 时，脚本会列出冲突路径，继续链接其他项，最后以非零状态退出。逐个核对这些路径，保留所需内容，解决冲突后重新运行 `make link`。

## 使用

安装完成后，在 Claude Code 中输入 `/` 浏览所有 skill，或直接调用：

```
/pm
/ai-paper-scout
/xiaohongshu-replicator
```

常用 Make 命令：

| 命令 | 说明 |
|------|------|
| `make link` | 链接技能和共享工具，[保留并报告同名冲突](#安装) |
| `make new` | 脚手架创建新 skill |
| `make validate` | 用 `jq` 检查 `skill.json`，并确认 `SKILL.md` 非空 |
| `make test` | 目前只运行 `make validate` |
| `make help` | 查看所有命令 |

## Skills 一览

### AI 内容创作

| Skill | 说明 |
|-------|------|
| `image-prompt-generator` | 为 Gemini Image / Flux / Midjourney 生成摄影级提示词，支持多参考图分析 |
| `video-prompt-generator` | 为 Kling / Seedance / Veo / Sora 生成电影级视频提示词 |
| `image-generator` | 通过 Poe API 生成单张或批量图片，测试图片提示词 |
| `style-dna-builder` | 批量分析参考图、聚类去重，提取可复用的视觉基因 |
| `xiaohongshu-replicator` | 小红书笔记全流程生成：选题、文案、生图、审核、封面 |

### 知识库管理

| Skill | 说明 |
|-------|------|
| `obsidian-knowledge-writer` | 从视频、文章、网页生成结构化 Obsidian 文档 |
| `obsidian-markdown-formatter` | 对已有 Markdown 文档执行 AI 分析、格式化和智能归档 |
| `obsidian-article-translator` | 英文 Markdown 翻译为简体中文，完整保留 Obsidian 元素 |
| `douyin-content-analyzer` | 抖音/TikTok 视频 Whisper 转录，自动接入知识写入流程 |
| `audio-transcriber` | 通用音频 Whisper 转录工具 |

### 产品开发

| Skill | 说明 |
|-------|------|
| `pm` | 产品工作流协调器，4 模式（`new` / `iterate` / `review` / `develop`）；`review` 支持截图取证（macOS）+ 快速 / 完整 双清单 |
| `apm` | AI 教育产品经理工作流，第一性原理重定义业务，8 阶段链式（业务定义 → 需求 → 设计 → 评审 → 原型架构 → 原型 → 测试安全 Gate → PRD），原型验证、PRD 交付 |
| `daily-report` | 基于 Git 提交生成日报，附文档、版本、功能迭代追踪 |
| `git-commit-analyzer` | 独立的 Git 提交分析与代码报告生成 |
| `demo-doc-generator` | 自动截图 Demo 页面并生成产品文档与用户指南，支持 localhost / Figma / 本地图片 |

### 调研与元工具

| Skill | 说明 |
|-------|------|
| `ai-paper-scout` | 分析项目技术栈，搜索 arXiv / PwC / HuggingFace / Semantic Scholar 论文，输出落地方案 |
| `skill-creator` | 元 skill，用于创建、修改、优化和评测其他 skill |

### 关键子 skill 流水线

- **`pm`** — `modes/{new,iterate,review,develop}` 编排四个工作模式；`shared/{brainstorm,html-review,implementation-spec,demo-builder,screenshot}` 为可复用的工作单元。HTML 评审稿是 PRD 的唯一权威源。
- **`apm`** — AI 教育垂直版 PM：`stages/{1..8}` 链式编排（业务定义 → … → PRD）；`shared/{dialogue-engine,html-review,implementation-spec,demo-builder,product-review,screenshot}` 为可复用工作单元。原型用于验证需求/流程/边界，PRD 为最终交付。
- **`xiaohongshu-replicator`** — `plan` → `copy` → `generate` → `review` → `cover`
- **`style-dna-builder`** — `scan` → `analyze-visual` → `analyze-items` → `analyze-aesthetics` → `cluster`
- **`demo-doc-generator`** — `capture` / `figma-capture` → `product-spec` / `user-guide`
- **`obsidian-markdown-formatter`** — `analyze` → `format` → `archive`

## 仓库结构

```
claude-code-skills/
├── skills/              # Skill 源代码
│   ├── _shared/         # 共享工具与参考资料
│   └── <skill-name>/    # 每个 skill 一个目录
│       ├── SKILL.md     # YAML frontmatter + 提示词
│       ├── memory/      # 状态与缓存（可选）
│       ├── references/  # 参考文档（可选）
│       └── *.py / *.sh  # 脚本（可选）
├── docs/
│   ├── standards/       # 工程规范
│   └── plans/           # 设计文档
├── scripts/             # 自动化脚本
└── Makefile             # 常用命令
```

命名约定：

- 目录、文件、skill 名称统一使用 `kebab-case`
- 子 skill 使用冒号分隔：`parent:sub`
- 设计文档遵循：`docs/plans/YYYY-MM-DD-<topic>-design.md`
- 实施计划遵循：`docs/superpowers/plans/YYYY-MM-DD-<topic>.md`

## 开发指南

### Skill 结构

每个 skill 由一个 `SKILL.md` 定义，包含 YAML frontmatter：

```yaml
---
name: my-skill
description: 这个 skill 做什么。当需要 XX 时使用。
---

# 提示词内容...
```

`description` 决定了 Claude 何时触发该 skill，因此应当明确描述用途和触发条件。

### 子 skill

子 skill 隶属于某个父 skill，**必须**标记为不可直接调用：

```yaml
---
name: parent:sub-name
description: 子 skill 描述，由父入口路由调用。
user-invocable: false
---
```

**何时拆分子 skill：**

- 工作流有明确的阶段划分
- 步骤可以独立复用
- 单文件超过约 500 行

**何时不拆：**

- 单步操作
- 步骤强耦合、共享状态

### 开发流程

1. **设计** — 在 `docs/plans/YYYY-MM-DD-<skill-name>-design.md` 撰写设计文档
2. **实现** — 编写 `SKILL.md`（以及子 skill、脚本、参考文档）
3. **校验** — 运行 `make validate`，再手动核对 frontmatter
4. **测试** — 在 Claude Code 中调用 `/skill-name` 验证触发
5. **文档** — 更新本文档的 Skills 一览
6. **发布** — 提交并推送

## 贡献规范

### Commit 格式

```
<type>(<skill-name>): <描述>
```

`<type>` 取值：`feat` / `fix` / `refactor` / `docs` / `chore`。

示例：`feat(pm): 新增 review 模式`

### CI

改动 `skills/**`、`Makefile`、`scripts/validate-skill.sh` 或[校验工作流](.github/workflows/skill-test.yml)时，推送到 `main`、`feature/**` 或向 `main` 提交 PR 会触发 `make validate`。

本地和 CI 都检查 `skills/` 下的一级技能目录，跳过共享工具库 `_shared/`。每个主技能需要非空的 `SKILL.md` 和包含 `name`、`description` 的 `skill.json`。子技能的 `user-invocable` 需要[手动核对](docs/standards/testing-guide.md#22-校验内容)。

### 新增 / 重命名 / 删除 skill 的检查清单

- [ ] `SKILL.md` 存在且 frontmatter 合法
- [ ] 子 skill 标记 `user-invocable: false`
- [ ] `make validate` 通过
- [ ] 已运行 `make link` 并[核对安装结果](#安装)，没有未解决的同名冲突
- [ ] 在 Claude Code 中 `/skill-name` 能正常触发
- [ ] 已更新本文档的 Skills 一览

## License

保留所有权利。
