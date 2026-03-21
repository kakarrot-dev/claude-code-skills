# Skillsets 项目

这是一个 Claude Code Skills 开发仓库，用于创建、管理和测试自定义 Claude skills。

## 项目概述

本项目采用系统化的方法开发 Claude skills，遵循设计→实现→测试→部署的完整工作流。

### 当前 Skills

**1. image-prompt-generator** (`/image-prompt-generator`)
- 图片提示词生成器
- 为 AI 图像生成模型（Gemini Image 等）创建摄影级提示词
- 支持多参考图智能分析，输出双语提示词

**2. video-prompt-generator** (`/video-prompt-generator`)
- 视频提示词生成器
- 从图片生成 AI 视频提示词（支持 Kling/Seedance/Veo/Sora）
- 智能场景分析，电影级提示词，双语输出

**3. pm** (`/pm`)
- AI 产品经理 Skill 团队（v4.0 - 多项目支持）
- 自动检测当前项目（cwd），首次使用引导配置
- 项目配置存储在 `memory/projects/{项目名}/config.md`
- 包含 6 个角色：
  - 产品经理 - 主入口，协调者，项目发现
  - `pm:architect` - 需求架构师
  - `pm:ai-architect` - AI 架构师（上下文工程/RAG/记忆系统/Agent/输出质量/成本性能）
  - `pm:designer` - 产品设计师
  - `pm:developer` - 原型工程师
  - `pm:progress` - 已迁移为独立 skill `daily-report`

**4. douyin-content-analyzer** (`/douyin-content-analyzer`)
- 抖音视频分析器
- 专门处理抖音/TikTok 视频：提取音频 → Whisper 转录
- 转录完成后调用 `obsidian-knowledge-writer` 生成知识文档

**5. obsidian-knowledge-writer** (`/obsidian-knowledge-writer`)
- 知识库文档生成器（内容 → 新文档）
- 从各种内容（视频转录、文章等）生成结构化知识库文档
- 核心功能：
  - 智能内容分析（Claude）
  - 自动主题分类和标签生成
  - 生成 8 模块完整知识结构
  - 保存到 OneDrive 并更新索引
- 可被其他 skill 调用（如 `douyin-content-analyzer`）

**6. obsidian-markdown-formatter** (`/obsidian-markdown-formatter`)
- Obsidian 知识库文档格式化工具（v2，1主skill + 3子skill）
- 支持三种模式：完整处理 / 仅格式化 / 仅分析
- 子 skill 团队：
  - `obsidian-markdown-formatter:analyze` - AI 内容分析，智能分类和标签生成
  - `obsidian-markdown-formatter:format` - 5 Phase Markdown 格式化 + frontmatter 统一
  - `obsidian-markdown-formatter:archive` - 展示归档计划，确认后移动文件到正确目录

**7. xiaohongshu-replicator** (`/xiaohongshu-replicator`)
- 小红书笔记复刻器（v2，1主skill + 6子skill）
- 专为桌面电竞房赛道设计
- 输入：参考笔记文件夹（note.md + 图片）
- 输出：全套新笔记（note.md + 配图提示词 + AI生成图片 + 审核报告）
- 子 skill 团队：
  - `xiaohongshu-replicator:analyze-note` - 分析文案结构（8维度）
  - `xiaohongshu-replicator:analyze-images` - 分析配图风格，生成视觉锚定卡 + 外形锁定卡
  - `xiaohongshu-replicator:generate-copy` - 生成起粉文案（五节点规范）
  - `xiaohongshu-replicator:generate-prompts` - 生成多图配图提示词（一致性控制）
  - `xiaohongshu-replicator:generate-images` - 调用 Poe API（nano-banana-pro）生成图片
  - `xiaohongshu-replicator:review` - 四维度审核（外形/多图/文案/摄影质感）

**8. style-dna-builder** (`/style-dna-builder`)
- 视觉基因提取专家团队（1主skill + 5子skill）
- 从桌搭参考图中学习设计风格+物品清单+物品摆放+摄影构图
- 输入：inbox/ 中的参考图片
- 输出：三份知识资产（design-library.md + item-library.md + style-dna.md）
- 子 skill 团队：
  - `style-dna-builder:scan` - 扫描 inbox + MD5 去重
  - `style-dna-builder:analyze-visual` - 3D 空间分析：技术真实感+光线+构图+3D布局
  - `style-dna-builder:analyze-items` - 物品识别：清单+3D坐标+权重+预算
  - `style-dna-builder:analyze-aesthetics` - 设计美学：情绪+色彩体系+空间美学
  - `style-dna-builder:cluster` - 聚类 + 写入三份知识资产

**9. demo-doc-generator** (`/demo-doc-generator`)
- 前端 Demo 文档生成器
- 对任何 localhost 前端页面进行自动探测、分层截图、文档生成
- 支持三种输入源：localhost URL / Figma 设计稿 / 本地设计图
- 支持增量更新：设计稿变更后只更新变化部分
- 包含 4 个子 skill：
  - `demo-doc-generator:capture` - 页面探测 + 分层截图（localhost 模式）
  - `demo-doc-generator:figma-capture` - 设计稿结构提取 + 截图（Figma / 本地图片模式）
  - `demo-doc-generator:product-spec` - 产品文档生成（业务流程图 + 数据流转图）
  - `demo-doc-generator:user-guide` - 用户操作说明生成（Step by Step）

**10. ai-paper-hub** (`/ai-paper-hub`)
- AI 论文/教程采集翻译中心
- 从 arXiv/HF Papers/Papers With Code 搜索前沿论文
- 英文全文翻译为产品经理视角的自然中文
- 双语双文档（.zh-cn.md + .en.md）存储到 VitePress
- 包含 3 个子 skill：
  - `ai-paper-hub:search` - 多源搜索 + 教程推荐
  - `ai-paper-hub:translate` - 全文翻译 + 双语格式化
  - `ai-paper-hub:publish` - VitePress 发布 + 索引更新

**11. daily-report** (`/daily-report`)
- 项目日报生成器（独立 skill，从 pm:progress 迁移）
- 从 Git 提交记录生成项目日报、文档变更、版本变更、功能迭代四份追踪文档
- 支持时间戳游标自动接续、AI 智能分析
- 功能迭代文档以 semver 版本号组织，AI 产品视角的版本更新日志

### Skills 使用指南

#### AI 创作工具

| Skill | 使用场景 | 输入 | 输出 |
|-------|---------|------|------|
| `image-prompt-generator` | 需要生成 AI 图片 | 参考图 + 需求描述 | Gemini Image 提示词 |
| `video-prompt-generator` | 需要生成 AI 视频 | 图片 + 场景描述 | Kling/Sora 视频提示词 |
| `xiaohongshu-replicator` | 1:1仿写复刻小红书笔记 | 参考笔记文件夹 | note.md + 配图 |
| `style-dna-builder` | 从参考图学习设计风格 | inbox/ 参考图 | design-library + item-library + style-dna |

#### 文档生成工具

| Skill | 使用场景 | 输入 | 输出 |
|-------|---------|------|------|
| `demo-doc-generator` | 从前端Demo生成产品文档和用户手册 | localhost URL | 截图 + 产品文档 + 用户指南 |

#### 产品开发工具

| Skill | 使用场景 | 输入 | 输出 |
|-------|---------|------|------|
| `pm` | 产品需求分析、设计协调 | 产品需求或想法 | 需求文档/设计方案/原型 |
| `pm`（模式 E） | 从 Git 提交生成项目日报 | 本地 Git 仓库 | AI 智能日报（Markdown） |
| `daily-report` | 生成日报+文档变更+版本变更+功能迭代 | 本地 Git 仓库 | 四份追踪文档（Markdown） |

#### 知识库工具

| Skill | 使用场景 | 输入 | 输出 |
|-------|---------|------|------|
| `douyin-content-analyzer` | 分析抖音/TikTok 视频 | 视频文件 | 转录文本 + 知识文档 |
| `obsidian-knowledge-writer` | 从内容生成知识文档 | 视频/文章/转录等 | 结构化知识文档 |
| `obsidian-markdown-formatter` | 格式化 + 分析 + 归档已有文档 | 现有 .md 文件 | 格式规范的文档 + 智能归档 |
| `ai-paper-hub` | 搜索/翻译 AI 论文和教程 | 关键词/URL/PDF | 双语 Markdown 文档（VitePress） |

#### Skills 协作关系

```
📝 内容生成流程：
抖音视频 → douyin-content-analyzer (转录)
                ↓ 调用
         obsidian-knowledge-writer (生成文档)
                ↓ 输出
         OneDrive/知识库/{主题}/文档.md

📋 格式规范流程：
已有文档 → obsidian-markdown-formatter (3 子skill)
                ├── analyze (AI 分析分类)
                ├── format (5 Phase 格式化)
                └── archive (智能归档)
                ↓ 输出
         格式规范 + 正确归档的文档.md

🎨 AI 创作流程：
参考图 → image-prompt-generator → Gemini Image 提示词
图片 → video-prompt-generator → Kling/Sora 视频提示词

🧬 视觉基因 → 生图流程：
参考图 → style-dna-builder (5子skill分析)
                ↓ 输出三份知识资产
         design-library.md（全局设计模式库）
         item-library.md（全局物品库）
         clusters/{风格}/style-dna.md（风格基因）
                ↓ 被消费
         xiaohongshu-replicator:plan（三源查询+动态食谱）
                ↓ 执行指令包
         xiaohongshu-replicator:generate（组装提示词+生图）

🎯 产品开发流程：
产品想法 → pm (产品经理团队) → 需求文档/设计/原型
```

#### 常见问题

**Q: 我有抖音视频，应该用哪个 skill？**
A: 使用 `/douyin-content-analyzer`，它会自动转录并调用 `obsidian-knowledge-writer` 生成文档。

**Q: 我有其他视频（非抖音），应该用哪个？**
A: 直接使用 `/obsidian-knowledge-writer`，它支持所有视频格式。

**Q: 我的知识库文档格式混乱，怎么规范？**
A: 使用 `/obsidian-markdown-formatter` 批量格式化。

**Q: obsidian-knowledge-writer 和 obsidian-markdown-formatter 有什么区别？**
A:
- `obsidian-knowledge-writer`：从内容**生成新文档**（内容分析 + 结构化）
- `obsidian-markdown-formatter`：对**已有文档**进行**格式规范**（不改内容）

**Q: 可以单独使用 obsidian-knowledge-writer 吗？**
A: 可以！它是独立的 skill，可以直接调用处理各种内容（视频、文章等）。

## 目录结构

```
skillsets/
├── CLAUDE.md                          # 项目说明（本文件）
├── .gitignore                         # Git 忽略规则
├── skills/                            # Skills 实现目录
│   ├── image-prompt-generator/        # 图片提示词生成器
│   │   ├── skill.json
│   │   └── SKILL.md
│   ├── video-prompt-generator/        # 视频提示词生成器
│   │   ├── skill.json
│   │   └── SKILL.md
│   ├── pm/                           # PM Skill 团队
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   ├── architect/
│   │   ├── ai-architect/
│   │   ├── designer/
│   │   ├── developer/
│   │   ├── progress/
│   │   └── memory/
│   ├── douyin-content-analyzer/       # 抖音视频分析器
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   ├── config.yaml
│   │   ├── simple_analyze.py          # 转录脚本
│   │   └── douyin_analysis/           # 输出目录
│   ├── obsidian-knowledge-writer/     # 知识库文档生成器
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   ├── config.yaml
│   │   └── scripts/                   # 处理脚本
│   ├── style-dna-builder/             # 视觉基因提取团队
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   ├── scan/
│   │   ├── analyze-visual/
│   │   ├── analyze-items/
│   │   ├── analyze-aesthetics/
│   │   └── cluster/
│   ├── xiaohongshu-replicator/        # 小红书灵感图生成器
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   ├── plan/
│   │   ├── copy/
│   │   ├── generate/
│   │   ├── review/
│   │   └── cover/
│   └── obsidian-markdown-formatter/   # Markdown 格式化工具（v2 团队）
│       ├── skill.json
│       ├── SKILL.md
│       ├── analyze/
│       │   ├── skill.json
│       │   └── SKILL.md
│       ├── format/
│       │   ├── skill.json
│       │   └── SKILL.md
│       └── archive/
│           ├── skill.json
│           └── SKILL.md
├── demo-doc-generator/            # 前端Demo文档生成器
│   ├── skill.json
│   ├── SKILL.md
│   ├── setup.sh
│   ├── capture/
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   └── scripts/
│   │       ├── capture.py
│   │       └── requirements.txt
│   ├── figma-capture/             # 新增：Figma/本地图片模式
│   │   ├── skill.json
│   │   └── SKILL.md
│   ├── product-spec/
│   │   ├── skill.json
│   │   └── SKILL.md
│   └── user-guide/
│       ├── skill.json
│       └── SKILL.md
└── docs/                              # 文档目录
    └── plans/                         # 设计文档
        ├── YYYY-MM-DD-{skill-name}-design.md
        └── ...
```

## Skill 开发流程

### 1. 设计阶段

在开始编码前，**必须**先创建设计文档：

```bash
# 创建设计文档
docs/plans/YYYY-MM-DD-{skill-name}-design.md
```

**设计文档应包含：**
- 概述和目标
- 核心需求（功能需求、质量需求）
- 使用场景和示例
- 交互流程设计
- 输入输出格式
- 技术方案和架构
- 测试计划

**重要：** 设计文档需要经过评审和确认后再进入实现阶段。

### 2. 实现阶段

#### 创建 Skill 结构

```bash
# 单一 skill
skills/{skill-name}/
├── skill.json          # 配置文件（name, description）
└── SKILL.md            # Skill 提示词（完整的行为定义）

# Skill 团队（多个协作 skills）
skills/{team-name}/
├── skill.json          # 主入口配置
├── SKILL.md           # 主入口提示词
├── {sub-skill-1}/
│   ├── skill.json
│   └── SKILL.md
└── {sub-skill-2}/
    ├── skill.json
    └── SKILL.md
```

#### skill.json 规范

```json
{
  "name": "skill-name",
  "description": "简短的一句话描述（会显示在 skill 列表中）"
}
```

**命名规范：**
- 单一 skill: `skill-name`
- Skill 团队: `team-name` (主入口) + `team-name:sub-skill` (子 skill)
- 使用小写字母和连字符
- 描述应该清晰说明 skill 的用途和触发场景

#### SKILL.md 编写指南

**SKILL.md 是 skill 的核心**，包含完整的提示词和行为定义。

**必需内容：**
1. **概述** - 简要说明 skill 的目的和职责
2. **启动流程** - 用户调用后的第一步交互
3. **工作流程** - 详细的执行步骤和逻辑
4. **输入输出** - 期望的输入格式和输出格式
5. **示例** - 典型的使用场景和对话示例
6. **注意事项** - 特殊规则、限制、错误处理

**最佳实践：**
- 使用清晰的标题层级
- 提供具体的示例和模板
- 明确说明用户交互点
- 定义清晰的成功标准
- 包含错误处理指南

### 3. 测试阶段

**测试驱动开发（TDD）：**

在实现 skill 后，必须进行测试验证：

1. **功能测试** - 验证核心功能是否按预期工作
2. **交互测试** - 测试用户对话流程是否流畅
3. **边界测试** - 测试异常输入和边界情况
4. **集成测试** - 如果是 skill 团队，测试协作流程

**测试方法：**
```bash
# 在 Claude Code 中调用 skill
/skill-name

# 或使用完整路径测试
/team-name:sub-skill
```

**验证清单：**
- [ ] Skill 能正确启动
- [ ] 交互流程符合设计
- [ ] 输出格式正确
- [ ] 错误处理得当
- [ ] 用户体验流畅

### 4. 部署阶段

测试通过后，提交代码：

```bash
# 提交新 skill
git add skills/{skill-name}/
git commit -m "feat: add {skill-name} skill"

# 提交 skill 更新
git add skills/{skill-name}/
git commit -m "feat: update {skill-name} - {具体改动}"
```

## Git 工作流程

### 分支策略

- **main** - 稳定版本，已测试通过的 skills
- **feature/** - 功能开发分支

### 提交规范

```bash
# 新增 skill
feat: add {skill-name} skill

# 更新 skill
feat: update {skill-name} - {具体改动}

# 修复 bug
fix: fix {skill-name} {问题描述}

# 文档更新
docs: update {文档名称}

# 重构
refactor: reorganize {skill-name}

# 测试
test: add tests for {skill-name}

# 其他
chore: {描述}
```

### 开发流程

```bash
# 1. 创建功能分支
git checkout -b feature/{skill-name}

# 2. 创建设计文档
# docs/plans/YYYY-MM-DD-{skill-name}-design.md

# 3. 实现 skill
# skills/{skill-name}/skill.json
# skills/{skill-name}/SKILL.md

# 4. 测试验证
# 使用 Claude Code 测试 skill

# 5. 提交代码
git add .
git commit -m "feat: add {skill-name} skill"

# 6. 合并到 main
git checkout main
git merge feature/{skill-name}
```

## 开发规范

### 文件命名

- **Skill 配置**: `skill.json` (小写)
- **Skill 提示词**: `SKILL.md` (大写)
- **设计文档**: `YYYY-MM-DD-{skill-name}-design.md`
- **Skill 目录**: 使用小写字母和连字符

### 代码组织

**单一职责原则**
- 每个 skill 应该有明确的单一职责
- 如果功能过于复杂，考虑拆分为 skill 团队

**命名空间**
- Skill 团队使用命名空间: `team:sub-skill`
- 避免命名冲突

**文档先行**
- 先写设计文档，后写代码
- 设计文档应该详细到可以直接指导实现

### 质量标准

**提示词质量**
- 清晰明确，避免歧义
- 提供具体示例和模板
- 包含完整的错误处理
- 考虑边界情况

**用户体验**
- 交互流程自然流畅
- 及时的反馈和确认
- 清晰的错误提示
- 合理的默认值

**可维护性**
- 良好的文档注释
- 清晰的结构组织
- 易于测试和调试

## 重要注意事项

### ⚠️ 必须遵守

1. **设计先行** - 没有设计文档不要开始实现
2. **测试验证** - 未测试的 skill 不要合并到 main
3. **命名规范** - 严格遵守命名规范，保持一致性
4. **文档完整** - skill.json 和 SKILL.md 必须同时存在

### 💡 最佳实践

1. **迭代开发** - 从最小可用版本开始，逐步完善
2. **用户反馈** - 及时收集和处理用户反馈
3. **版本管理** - 使用 Git 做好版本管理和回滚准备
4. **知识积累** - 将经验和教训记录在文档中

### 🚫 避免事项

1. **避免过度设计** - 不要添加不需要的功能
2. **避免硬编码** - 使用配置和参数而不是硬编码
3. **避免假设** - 明确说明所有前提条件和假设
4. **避免低质量提示词** - 模糊、歧义、不完整的提示词会导致 skill 行为异常

## Skill 团队开发

当多个 skills 需要协作时，使用 skill 团队模式：

### 团队结构

```
skills/{team-name}/
├── skill.json              # 主入口
├── SKILL.md               # 路由逻辑和菜单
├── {sub-skill-1}/
│   ├── skill.json         # name: "team:sub-1"
│   └── SKILL.md
└── {sub-skill-2}/
    ├── skill.json         # name: "team:sub-2"
    └── SKILL.md
```

### 主入口职责

- 提供友好的菜单界面
- 智能路由到对应的子 skill
- 管理协作流程
- 处理上下文传递

### 子 Skill 职责

- 专注单一功能
- 接收明确的输入
- 产生标准化的输出
- 支持独立调用

### 协作模式

```
用户 → 主入口 → 判断意图 → 调用子 skill
                ↓
        完成后询问 → 用户确认 → 调用下一个子 skill
```

## 参考资源

### 现有 Skills 示例

**单一 Skill 示例：**
- `skills/image-prompt-generator/` - 图片提示词生成器
- `skills/video-prompt-generator/` - 视频提示词生成器

**Skill 团队示例：**
- `skills/pm/` - PM 产品经理团队（5 个协作 skills）
- `skills/obsidian-markdown-formatter/` - 格式化工具团队（3 个子 skill）

**带脚本的 Skill 示例：**
- `skills/douyin-content-analyzer/` - 包含 Python 转录脚本
- `skills/obsidian-knowledge-writer/` - 包含完整处理脚本

### 设计文档示例

- `docs/plans/2026-02-10-image-prompt-generator-design.md`
- `docs/plans/2026-02-10-pm-skills-team-design.md`
- `docs/plans/2026-02-13-video-knowledge-extractor-design.md`

### Skills 工作流示例

**典型场景：Skills 协作**
```
抖音视频.mp4
    ↓
[douyin-content-analyzer] 执行转录
    ↓
    调用 ↓
[obsidian-knowledge-writer] 生成文档
    ↓
知识库文档.md（已规范格式）
    ↓
如需进一步格式化 ↓
[obsidian-markdown-formatter] 批量规范化
```

## 获取帮助

遇到问题时：

1. 查看现有 skills 的实现
2. 阅读相关的设计文档
3. 参考 Claude Code 官方文档
4. 在团队内讨论和评审

---

**记住：高质量的 skill 来自于清晰的设计、完整的实现和充分的测试。**
