# Skillsets - Claude Code Skills 管理仓库

个人 Claude Code Skills 的开发、测试和管理仓库。

## 项目结构

```
skillsets/
├── skills/              # Skills 源代码（16个）
│   ├── _shared/                     # 共享工具库
│   ├── ai-paper-scout/              # AI 论文调研器（新增）
│   ├── audio-transcriber/           # 音频转录器
│   ├── git-commit-analyzer/         # Git 提交分析器
│   ├── image-generator/             # AI 图片生成器
│   ├── daily-report/                # 项目日报生成器（已重构）
│   ├── douyin-content-analyzer/     # 抖音视频转录分析（已重构）
│   ├── xiaohongshu-replicator/      # 小红书笔记生成（已重构）
│   ├── image-prompt-generator/      # 图片提示词生成器
│   ├── video-prompt-generator/      # 视频提示词生成器
│   ├── pm/                          # 产品管理工作流（已重构）
│   ├── obsidian-article-translator/ # 英文 Markdown 文章翻译为简体中文
│   ├── obsidian-knowledge-writer/   # 知识库文档生成
│   ├── obsidian-markdown-formatter/ # Markdown 格式化
│   ├── style-dna-builder/           # 视觉风格 DNA 提取
│   ├── demo-doc-generator/          # 前端 Demo 文档生成器
│   └── skill-creator/              # Skill 创建器
├── docs/                # 文档
│   ├── standards/       # 工程规范（新增）
│   └── plans/           # 设计文档
├── scripts/             # 自动化脚本
└── Makefile            # 快捷命令
```

## 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/kakarrot0109/Claude-Code-Skills.git ~/Developer/skillsets
cd ~/Developer/skillsets

# 创建符号链接到 ~/.claude/skills
make link
```

### 日常使用

```bash
# 创建新 skill
make new

# 校验所有 skills
make validate

# 运行测试
make test

# 查看所有命令
make help
```

## Skills 一览

**总计**: 16 个主 skill + 22 个子 skill

### 🆕 新增独立 Skills

| Skill | 描述 | 调用方式 |
|-------|------|---------|
| `ai-paper-scout` | AI 论文调研器，搜索前沿论文并生成项目落地方案 | `/ai-paper-scout` |
| `audio-transcriber` | Whisper 音频转录，支持多语言 | `/audio-transcriber` |
| `git-commit-analyzer` | Git 提交分析，代码报告生成 | `/git-commit-analyzer` |
| `image-generator` | 统一的 AI 图片生成接口 | `/image-generator` |

### AI 创作工具

| Skill | 描述 | 调用方式 |
|-------|------|---------|
| `image-prompt-generator` | 为 Gemini Image 等模型生成摄影级提示词，支持多参考图分析 | `/image-prompt-generator` |
| `video-prompt-generator` | 电影级视频提示词，支持 Kling/Seedance/Veo/Sora | `/video-prompt-generator` |
| `style-dna-builder` | 批量分析参考图 → 去重聚类 → 提取视觉基因 | `/style-dna-builder` |
| `xiaohongshu-replicator` | 小红书桌搭灵感图生成：分析→文案→生图→审核→封面 | `/xiaohongshu-replicator` |

**style-dna-builder 子 skill：**
`scan`（扫描去重）· `analyze-visual`（3D 空间分析）· `analyze-items`（物品识别）· `analyze-aesthetics`（设计美学）· `cluster`（聚类写入）

**xiaohongshu-replicator 子 skill：**
`analyze-note`（文案分析）· `analyze-images`（配图分析）· `generate-copy`（文案生成）· `generate-prompts`（提示词生成）· `generate-images`（批量生图）· `review`（审核选图）

### 文档生成工具

| Skill | 描述 | 调用方式 |
|-------|------|---------|
| `demo-doc-generator` | 前端 Demo 文档生成器，支持 localhost / Figma / 本地设计图 | `/demo-doc-generator` |

**demo-doc-generator 子 skill：**
`capture`（页面探测+截图）· `figma-capture`（Figma/本地图片模式）· `product-spec`（产品文档生成）· `user-guide`（用户操作说明）

### 产品开发工具

| Skill | 描述 | 调用方式 |
|-------|------|---------|
| `pm` | 产品开发流程协调器 v6.0 - 4 模式 + 3 工具，HTML 评审稿为 PRD 唯一权威源 | `/pm` |
| `daily-report` | 项目日报生成器，Git 提交 → 日报+文档变更+版本变更+功能迭代 | `/daily-report` |

**pm 子 skill（11 个）：**

模式（产品视角）：
`modes/new`（0→1 新功能）· `modes/iterate`（1→∞ 迭代）· `modes/review`（产品验收）· `modes/develop`（原型开发）

共享工作单元：
`shared/brainstorm`（产品视角头脑风暴）· `shared/html-review`（HTML 评审稿）· `shared/implementation-spec`（实施文档）· `shared/demo-builder`（demo 代码）

独立工具（直接调用）：
`tools/progress-report`（项目日报）· `tools/competitive-analysis`（竞品分析）· `tools/ai-architecture`（AI 架构设计）

### 知识库工具

| Skill | 描述 | 调用方式 |
|-------|------|---------|
| `douyin-content-analyzer` | 抖音视频 Whisper 转录，自动调用 knowledge-writer 生成文档 | `/douyin-content-analyzer` |
| `obsidian-knowledge-writer` | 通用知识库写入：内容分析→结构化文档→保存到 Obsidian | `/obsidian-knowledge-writer` |
| `obsidian-markdown-formatter` | 批量格式化已有文档，规范属性和排版 | `/obsidian-markdown-formatter` |
| `obsidian-article-translator` | 英文 Markdown 文章翻译为简体中文，完整保留 Obsidian 元素 | `/obsidian-article-translator` |

**obsidian-markdown-formatter 子 skill：**
`analyze`（AI 内容分析）· `format`（Markdown 格式化）· `archive`（智能归档）

### 协作流程

```
📝 内容入库：抖音视频 → douyin-content-analyzer → obsidian-knowledge-writer → 知识文档
🎨 图片创作：参考图 → style-dna-builder → xiaohongshu-replicator → 笔记+配图
🎬 视频创作：图片 → video-prompt-generator → Kling/Sora 提示词
📋 格式规范：已有文档 → obsidian-markdown-formatter → 规范文档
📄 文档生成：前端页面/Figma 设计稿 → demo-doc-generator → 产品文档+用户指南
🔬 论文调研：项目路径 → ai-paper-scout → 5篇论文落地方案（按项目记忆去重）
👔 产品开发：想法 → /pm（new/iterate）→ HTML 评审稿 → /pm develop → 实施文档 → 代码 demo
```

## Skill 开发流程

### 1. 设计阶段

创建设计文档：
```bash
docs/plans/YYYY-MM-DD-<skill-name>-design.md
```

### 2. 实现阶段

每个 skill 由 `SKILL.md` 定义（YAML frontmatter + 提示词内容）：

```yaml
---
name: my-skill
description: 这个 skill 做什么。当需要 XX 时使用。
---

# Skill 内容...
```

子 skill 需标记 `user-invocable: false`：

```yaml
---
name: team:sub-skill
description: 子 skill 描述。由主入口路由调用。
user-invocable: false
---
```

### 3. 测试阶段

```bash
# 校验格式
make validate

# 在 Claude Code 中测试
/<skill-name>
```

### 4. 部署阶段

```bash
git add skills/<skill-name>/
git commit -m "feat: add <skill-name> skill"
git push
```

## CI/CD

GitHub Actions 自动运行：
- SKILL.md 存在性和 frontmatter 检查
- 子 skill `user-invocable: false` 标记检查

每次推送到 `main` 或创建 PR 时自动触发。

## License

Private repository - All rights reserved

---

## 📦 2026-03-27 重构成果

### 标准工程化改造

- ✅ 重构 3 个大型 skills，平均减少 54% 行数
- ✅ 提取 3 个独立 skills，提高复用性
- ✅ 建立共享工具库（`_shared/`）
- ✅ 制定工程规范（`docs/standards/`）

### 详细报告

- [重构计划](docs/plans/2026-03-27-skillsets-refactoring-plan.md)
- [完成报告](docs/plans/2026-03-27-refactoring-completion-report.md)

---

**当前 Skills：** 16 个主 skill + 29 个子 skill
**最后更新：** 2026-05-06
