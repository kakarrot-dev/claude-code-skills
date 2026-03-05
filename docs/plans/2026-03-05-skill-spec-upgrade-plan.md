# Skill 规范升级实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将全部 9 个 skill（含 20 个子 skill）升级到最新 Claude Code Skill 规范，删除废弃的 skill.json，统一 frontmatter，拆分超长文件。

**Architecture:** 按操作类型分批执行——先批量删除 skill.json，再按团队并行更新 frontmatter（description 重写 + user-invocable 标记），最后拆分 3 个超长文件。每个团队的改动相互独立，可并行。

**Tech Stack:** Claude Code Skills (SKILL.md YAML frontmatter), Markdown

**Design doc:** `docs/plans/2026-03-05-skill-spec-upgrade-design.md`

---

## Task 1: 批量删除所有 skill.json

**Files:**
- Delete: 29 个 skill.json 文件（见下方完整列表）

**Step 1: 删除所有 skill.json**

```bash
rm skills/image-prompt-generator/skill.json
rm skills/video-prompt-generator/skill.json
rm skills/pm/skill.json
rm skills/pm/architect/skill.json
rm skills/pm/designer/skill.json
rm skills/pm/developer/skill.json
rm skills/douyin-content-analyzer/skill.json
rm skills/obsidian-knowledge-writer/skill.json
rm skills/obsidian-markdown-formatter/skill.json
rm skills/obsidian-markdown-formatter/analyze/skill.json
rm skills/obsidian-markdown-formatter/format/skill.json
rm skills/obsidian-markdown-formatter/archive/skill.json
rm skills/xiaohongshu-replicator/skill.json
rm skills/xiaohongshu-replicator/plan/skill.json
rm skills/xiaohongshu-replicator/copy/skill.json
rm skills/xiaohongshu-replicator/generate/skill.json
rm skills/xiaohongshu-replicator/review/skill.json
rm skills/xiaohongshu-replicator/cover/skill.json
rm skills/style-dna-builder/skill.json
rm skills/style-dna-builder/scan/skill.json
rm skills/style-dna-builder/analyze-visual/skill.json
rm skills/style-dna-builder/analyze-items/skill.json
rm skills/style-dna-builder/analyze-aesthetics/skill.json
rm skills/style-dna-builder/cluster/skill.json
rm skills/demo-doc-generator/skill.json
rm skills/demo-doc-generator/capture/skill.json
rm skills/demo-doc-generator/figma-capture/skill.json
rm skills/demo-doc-generator/product-spec/skill.json
rm skills/demo-doc-generator/user-guide/skill.json
```

**Step 2: 验证没有残留**

Run: `find skills/ -name "skill.json" | wc -l`
Expected: `0`

**Step 3: Commit**

```bash
git add -u skills/
git commit -m "chore: remove all deprecated skill.json files

Migrate to SKILL.md YAML frontmatter as per latest Claude Code Skill spec.
All 29 skill.json files removed; configuration now lives in SKILL.md frontmatter."
```

---

## Task 2: 更新独立 skill 的 frontmatter（image-prompt-generator / video-prompt-generator / douyin-content-analyzer / obsidian-knowledge-writer）

这 4 个 skill 没有子 skill，只需更新 description。

**Files:**
- Modify: `skills/image-prompt-generator/SKILL.md` (frontmatter only)
- Modify: `skills/video-prompt-generator/SKILL.md` (frontmatter only)
- Modify: `skills/douyin-content-analyzer/SKILL.md` (frontmatter only)
- Modify: `skills/obsidian-knowledge-writer/SKILL.md` (frontmatter only)

**Step 1: 更新 image-prompt-generator frontmatter**

替换 SKILL.md 前几行的 frontmatter 为：

```yaml
---
name: image-prompt-generator
description: 为 AI 图像生成模型（Gemini Image 等）创建摄影级提示词，支持多参考图分析、主体一致性控制和反 AI 美学处理。当需要生成高质量图片提示词时使用。
---
```

**Step 2: 更新 video-prompt-generator frontmatter**

```yaml
---
name: video-prompt-generator
description: 从图片生成 AI 视频提示词，支持 Kling/Seedance/Veo/Sora 等平台，提供智能场景分析、电影级运动物理和双语结构化输出。当需要图生视频提示词时使用。
---
```

**Step 3: 更新 douyin-content-analyzer frontmatter**

```yaml
---
name: douyin-content-analyzer
description: 对抖音/TikTok 视频进行音频提取和 Whisper 转录，并自动调用 obsidian-knowledge-writer 生成知识库文档。当需要从短视频中提取内容时使用。
---
```

**Step 4: 更新 obsidian-knowledge-writer frontmatter**

```yaml
---
name: obsidian-knowledge-writer
description: 从视频转录、文章等内容生成结构化 Obsidian 知识库文档，支持 AI 深度分析、智能分类和自动索引。当需要将内容转化为知识文档时使用。
---
```

**Step 5: Commit**

```bash
git add skills/image-prompt-generator/SKILL.md skills/video-prompt-generator/SKILL.md skills/douyin-content-analyzer/SKILL.md skills/obsidian-knowledge-writer/SKILL.md
git commit -m "feat: update frontmatter descriptions for standalone skills

Rewrite descriptions in third person with 'what it does' + 'when to use'.
Covers: image-prompt-generator, video-prompt-generator,
douyin-content-analyzer, obsidian-knowledge-writer."
```

---

## Task 3: 更新 pm 团队 frontmatter（主 + 3 子 skill）

pm 的 3 个子 skill（architect/designer/developer）**没有** SKILL.md frontmatter，需要新增。

**Files:**
- Modify: `skills/pm/SKILL.md` (frontmatter only)
- Modify: `skills/pm/architect/SKILL.md` (添加 frontmatter)
- Modify: `skills/pm/designer/SKILL.md` (添加 frontmatter)
- Modify: `skills/pm/developer/SKILL.md` (添加 frontmatter)

**Step 1: 更新 pm 主入口 frontmatter**

```yaml
---
name: pm
description: 协调产品开发工作流程，包括需求分析、设计协调和原型实现，支持需求驱动/产品审查/快速执行三种模式。当需要产品规划或功能设计时使用。
---
```

**Step 2: 为 pm/architect/SKILL.md 添加 frontmatter**

在文件最开头（第 1 行之前）插入：

```yaml
---
name: pm:architect
description: 挖掘和结构化产品需求，执行深度完整度分析，产出需求架构文档。由 pm 主入口路由调用。
user-invocable: false
---

```

注意：原文件第 1 行是 `# 需求架构师`，frontmatter 插入后它变成第 6 行。

**Step 3: 为 pm/designer/SKILL.md 添加 frontmatter**

在文件最开头插入：

```yaml
---
name: pm:designer
description: 搜索参考方案，设计视觉和交互方案，注重细节打磨和品质感。由 pm 主入口路由调用。
user-invocable: false
---

```

**Step 4: 为 pm/developer/SKILL.md 添加 frontmatter**

在文件最开头插入：

```yaml
---
name: pm:developer
description: 编写原型代码，将设计方案快速落地为可交互的真实页面。由 pm 主入口路由调用。
user-invocable: false
---

```

**Step 5: Commit**

```bash
git add skills/pm/
git commit -m "feat: add frontmatter to pm skill team

Add YAML frontmatter to 3 sub-skills (architect/designer/developer)
that previously had none. Update main pm description.
All sub-skills marked user-invocable: false."
```

---

## Task 4: 更新 obsidian-markdown-formatter 团队 frontmatter

**Files:**
- Modify: `skills/obsidian-markdown-formatter/SKILL.md`
- Modify: `skills/obsidian-markdown-formatter/analyze/SKILL.md`
- Modify: `skills/obsidian-markdown-formatter/format/SKILL.md`
- Modify: `skills/obsidian-markdown-formatter/archive/SKILL.md`

**Step 1: 更新主入口 frontmatter**

```yaml
---
name: obsidian-markdown-formatter
description: 对 Obsidian 知识库文档执行 AI 分析、格式规范和智能归档，支持完整处理/仅格式化/仅分析三种模式。当需要批量规范化文档格式时使用。
---
```

**Step 2: 更新 analyze frontmatter**

```yaml
---
name: obsidian-markdown-formatter:analyze
description: 从文档内容智能判断分类和标签，支持三层信心等级和归档决策，用于知识库整理的分析阶段。由主入口路由调用。
user-invocable: false
---
```

**Step 3: 更新 format frontmatter**

```yaml
---
name: obsidian-markdown-formatter:format
description: 对 Markdown 文档执行 5 阶段格式化（frontmatter 统一、排版规范、可读性增强），确保知识库排版一致性。由主入口路由调用。
user-invocable: false
---
```

**Step 4: 更新 archive frontmatter**

```yaml
---
name: obsidian-markdown-formatter:archive
description: 根据分析结果将文档移动到正确的知识库目录，展示归档计划并等待用户确认后执行。由主入口路由调用。
user-invocable: false
---
```

**Step 5: Commit**

```bash
git add skills/obsidian-markdown-formatter/
git commit -m "feat: update obsidian-markdown-formatter team frontmatter

Rewrite descriptions, add user-invocable: false to 3 sub-skills."
```

---

## Task 5: 更新 xiaohongshu-replicator 团队 frontmatter

**Files:**
- Modify: `skills/xiaohongshu-replicator/SKILL.md`
- Modify: `skills/xiaohongshu-replicator/plan/SKILL.md`
- Modify: `skills/xiaohongshu-replicator/copy/SKILL.md`
- Modify: `skills/xiaohongshu-replicator/generate/SKILL.md`
- Modify: `skills/xiaohongshu-replicator/review/SKILL.md`
- Modify: `skills/xiaohongshu-replicator/cover/SKILL.md`

**Step 1: 更新主入口 frontmatter**

```yaml
---
name: xiaohongshu-replicator
description: 1:1 复刻小红书桌搭灵感图笔记，协调选题策划、文案生成、批量生图、审核选图、封面合成全流程。当需要生成小红书桌搭内容时使用。
---
```

**Step 2: 更新 plan frontmatter**

```yaml
---
name: xiaohongshu-replicator:plan
description: 执行选题策划，三源查询风格 DNA、设计库和物品库，组装每张图的动态执行食谱。由主入口路由调用。
user-invocable: false
---
```

**Step 3: 更新 copy frontmatter**

```yaml
---
name: xiaohongshu-replicator:copy
description: 基于选题方案生成小红书起粉文案，遵循五节点规范和心理钩子体系。由主入口路由调用。
user-invocable: false
---
```

**Step 4: 更新 generate frontmatter**

```yaml
---
name: xiaohongshu-replicator:generate
description: 消费 plan 输出的执行指令包，组装提示词并调用 Poe API 批量生成候选配图。由主入口路由调用。
user-invocable: false
---
```

**Step 5: 更新 review frontmatter**

```yaml
---
name: xiaohongshu-replicator:review
description: 从候选图中评估视觉质量、风格一致性和产品自然度，推荐最佳发布组合。由主入口路由调用。
user-invocable: false
---
```

**Step 6: 更新 cover frontmatter**

```yaml
---
name: xiaohongshu-replicator:cover
description: 基于笔记文案和配图生成带文字排版的高点击率封面图，支持多种封面模板。由主入口路由调用。
user-invocable: false
---
```

**Step 7: Commit**

```bash
git add skills/xiaohongshu-replicator/
git commit -m "feat: update xiaohongshu-replicator team frontmatter

Rewrite descriptions, add user-invocable: false to 5 sub-skills."
```

---

## Task 6: 更新 style-dna-builder 团队 frontmatter

**Files:**
- Modify: `skills/style-dna-builder/SKILL.md`
- Modify: `skills/style-dna-builder/scan/SKILL.md`
- Modify: `skills/style-dna-builder/analyze-visual/SKILL.md`
- Modify: `skills/style-dna-builder/analyze-items/SKILL.md`
- Modify: `skills/style-dna-builder/analyze-aesthetics/SKILL.md`
- Modify: `skills/style-dna-builder/cluster/SKILL.md`

**Step 1: 更新主入口 frontmatter**

```yaml
---
name: style-dna-builder
description: 从桌搭参考图中提取视觉基因，批量分析后聚类生成 design-library、item-library 和 style-dna 三份知识资产。当需要从参考图学习设计风格时使用。
---
```

**Step 2: 更新 scan frontmatter**

```yaml
---
name: style-dna-builder:scan
description: 扫描 inbox 目录图片并通过 MD5 哈希去重，输出待分析图片列表。由主入口路由调用。
user-invocable: false
---
```

**Step 3: 更新 analyze-visual frontmatter**

```yaml
---
name: style-dna-builder:analyze-visual
description: 对单张图片执行 3D 空间视角分析，提取技术真实感、光线系统、构图模式和空间布局。由主入口路由调用。
user-invocable: false
---
```

**Step 4: 更新 analyze-items frontmatter**

```yaml
---
name: style-dna-builder:analyze-items
description: 识别单张图片中的物品，提取品牌、3D 坐标、视觉权重、预算估算和物品间关系。由主入口路由调用。
user-invocable: false
---
```

**Step 5: 更新 analyze-aesthetics frontmatter**

```yaml
---
name: style-dna-builder:analyze-aesthetics
description: 分析单张图片的设计美学，提取情绪基因、色彩体系、空间美学和设计流派。由主入口路由调用。
user-invocable: false
---
```

**Step 6: 更新 cluster frontmatter**

```yaml
---
name: style-dna-builder:cluster
description: 基于三维分析结果自动聚类，写入 style-dna 并递增更新 design-library 和 item-library。由主入口路由调用。
user-invocable: false
---
```

**Step 7: Commit**

```bash
git add skills/style-dna-builder/
git commit -m "feat: update style-dna-builder team frontmatter

Rewrite descriptions, add user-invocable: false to 5 sub-skills."
```

---

## Task 7: 更新 demo-doc-generator 团队 frontmatter

**Files:**
- Modify: `skills/demo-doc-generator/SKILL.md`
- Modify: `skills/demo-doc-generator/capture/SKILL.md`
- Modify: `skills/demo-doc-generator/figma-capture/SKILL.md`
- Modify: `skills/demo-doc-generator/product-spec/SKILL.md`
- Modify: `skills/demo-doc-generator/user-guide/SKILL.md`

**Step 1: 更新主入口 frontmatter**

```yaml
---
name: demo-doc-generator
description: 对前端 Demo 页面进行自动探测和分层截图，生成产品文档和用户操作说明，支持 localhost/Figma/本地设计图三种输入源。当需要从前端页面生成文档时使用。
---
```

**Step 2: 更新 capture frontmatter**

```yaml
---
name: demo-doc-generator:capture
description: 对 localhost 页面执行自动探测、识别可交互元素、智能分组和分层截图，输出 manifest.json。由主入口路由调用。
user-invocable: false
---
```

**Step 3: 更新 figma-capture frontmatter**

```yaml
---
name: demo-doc-generator:figma-capture
description: 从 Figma 设计稿或本地设计图提取页面结构和截图，输出与 capture 兼容的 manifest.json。由主入口路由调用。
user-invocable: false
---
```

**Step 4: 更新 product-spec frontmatter**

```yaml
---
name: demo-doc-generator:product-spec
description: 基于截图和 manifest.json 生成面向团队的产品规格文档，包含业务流程图和数据流转图。由主入口路由调用。
user-invocable: false
---
```

**Step 5: 更新 user-guide frontmatter**

```yaml
---
name: demo-doc-generator:user-guide
description: 基于截图和 manifest.json 生成面向终端用户的 Step-by-Step 操作手册。由主入口路由调用。
user-invocable: false
---
```

**Step 6: Commit**

```bash
git add skills/demo-doc-generator/
git commit -m "feat: update demo-doc-generator team frontmatter

Rewrite descriptions, add user-invocable: false to 4 sub-skills."
```

---

## Task 8: 拆分 video-prompt-generator/SKILL.md（1278 行 → ≤450 行）

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`
- Create: `skills/video-prompt-generator/realism-system.md`
- Create: `skills/video-prompt-generator/film-aesthetics.md`
- Create: `skills/video-prompt-generator/motion-physics.md`
- Create: `skills/video-prompt-generator/character-consistency.md`
- Create: `skills/video-prompt-generator/time-compensation.md`
- Create: `skills/video-prompt-generator/platform-reference.md`

**Step 1: 读取当前 SKILL.md 全文**

Run: 读取 `skills/video-prompt-generator/SKILL.md` 全部 1278 行，识别以下内容段的精确行号范围：
- 真实感三重系统（Realism Trinity System）
- 电影美学研究框架
- 运动物理框架
- 人物一致性工作流
- 时间补偿机制
- 平台特性对比/参考表

**Step 2: 将各段内容提取到独立文件**

对每个段落：
1. 将该段内容完整复制到对应的新 .md 文件
2. 在新文件开头加标题说明来源

**Step 3: 精简 SKILL.md**

将提取出的段落替换为一级引用链接：

```markdown
## 参考资料

以下参考手册在需要时由 Claude 按需加载：

- 真实感三重系统详见 [realism-system.md](realism-system.md)
- 电影美学框架详见 [film-aesthetics.md](film-aesthetics.md)
- 运动物理框架详见 [motion-physics.md](motion-physics.md)
- 人物一致性工作流详见 [character-consistency.md](character-consistency.md)
- 时间补偿机制详见 [time-compensation.md](time-compensation.md)
- 平台特性对比详见 [platform-reference.md](platform-reference.md)
```

**Step 4: 验证行数**

Run: `wc -l skills/video-prompt-generator/SKILL.md`
Expected: ≤ 450 行

**Step 5: Commit**

```bash
git add skills/video-prompt-generator/
git commit -m "refactor: split video-prompt-generator SKILL.md into progressive disclosure

Extract 6 reference docs from 1278-line SKILL.md:
- realism-system.md, film-aesthetics.md, motion-physics.md
- character-consistency.md, time-compensation.md, platform-reference.md
Main SKILL.md now ≤450 lines with one-level-deep links."
```

---

## Task 9: 拆分 demo-doc-generator/figma-capture/SKILL.md（521 行 → ≤350 行）

**Files:**
- Modify: `skills/demo-doc-generator/figma-capture/SKILL.md`
- Create: `skills/demo-doc-generator/figma-capture/incremental-detection.md`
- Create: `skills/demo-doc-generator/figma-capture/local-image-mode.md`

**Step 1: 读取当前 SKILL.md 全文**

读取 `skills/demo-doc-generator/figma-capture/SKILL.md` 全部 521 行，识别：
- inputMeta 推断规则表 + 增量检测逻辑（Phase C 相关）的精确行号
- Phase D-F 本地图片模式详细规范的精确行号

**Step 2: 提取 incremental-detection.md**

将增量检测逻辑（inputMeta 推断规则、变更摘要表、diff 对比流程）提取到 `incremental-detection.md`。

**Step 3: 提取 local-image-mode.md**

将 Phase D-F 本地图片模式详细规范提取到 `local-image-mode.md`。

**Step 4: 在 SKILL.md 中替换为链接**

```markdown
## 增量检测

增量检测详见 [incremental-detection.md](incremental-detection.md)

## 本地图片模式

本地图片模式详见 [local-image-mode.md](local-image-mode.md)
```

**Step 5: 验证行数**

Run: `wc -l skills/demo-doc-generator/figma-capture/SKILL.md`
Expected: ≤ 350 行

**Step 6: Commit**

```bash
git add skills/demo-doc-generator/figma-capture/
git commit -m "refactor: split figma-capture SKILL.md into progressive disclosure

Extract incremental-detection.md and local-image-mode.md.
Main SKILL.md now ≤350 lines."
```

---

## Task 10: 拆分 pm/architect/SKILL.md（462 行 → ≤300 行）

**Files:**
- Modify: `skills/pm/architect/SKILL.md`
- Create: `skills/pm/architect/completeness-framework.md`
- Create: `skills/pm/architect/document-templates.md`

**Step 1: 读取当前 SKILL.md 全文**

读取 `skills/pm/architect/SKILL.md` 全部 462 行，识别：
- 产品完整度分析框架（详细维度表）的精确行号
- 文档模板（需求架构文档模板/审查报告模板）的精确行号

**Step 2: 提取 completeness-framework.md**

将产品完整度分析框架的详细维度表提取到独立文件。

**Step 3: 提取 document-templates.md**

将文档模板提取到独立文件。

**Step 4: 在 SKILL.md 中替换为链接**

```markdown
## 参考资料

- 产品完整度分析框架详见 [completeness-framework.md](completeness-framework.md)
- 文档模板详见 [document-templates.md](document-templates.md)
```

**Step 5: 验证行数**

Run: `wc -l skills/pm/architect/SKILL.md`
Expected: ≤ 300 行

**Step 6: Commit**

```bash
git add skills/pm/architect/
git commit -m "refactor: split pm:architect SKILL.md into progressive disclosure

Extract completeness-framework.md and document-templates.md.
Main SKILL.md now ≤300 lines."
```

---

## Task 11: 最终验证

**Step 1: 验证无 skill.json 残留**

Run: `find skills/ -name "skill.json" | wc -l`
Expected: `0`

**Step 2: 验证所有 SKILL.md 有 frontmatter**

Run: `for f in $(find skills/ -name "SKILL.md"); do head -1 "$f" | grep -q "^---" || echo "MISSING: $f"; done`
Expected: 无输出（全部有 frontmatter）

**Step 3: 验证子 skill 有 user-invocable: false**

Run: `for f in skills/pm/architect/SKILL.md skills/pm/designer/SKILL.md skills/pm/developer/SKILL.md skills/obsidian-markdown-formatter/analyze/SKILL.md skills/obsidian-markdown-formatter/format/SKILL.md skills/obsidian-markdown-formatter/archive/SKILL.md skills/xiaohongshu-replicator/plan/SKILL.md skills/xiaohongshu-replicator/copy/SKILL.md skills/xiaohongshu-replicator/generate/SKILL.md skills/xiaohongshu-replicator/review/SKILL.md skills/xiaohongshu-replicator/cover/SKILL.md skills/style-dna-builder/scan/SKILL.md skills/style-dna-builder/analyze-visual/SKILL.md skills/style-dna-builder/analyze-items/SKILL.md skills/style-dna-builder/analyze-aesthetics/SKILL.md skills/style-dna-builder/cluster/SKILL.md skills/demo-doc-generator/capture/SKILL.md skills/demo-doc-generator/figma-capture/SKILL.md skills/demo-doc-generator/product-spec/SKILL.md skills/demo-doc-generator/user-guide/SKILL.md; do grep -q "user-invocable: false" "$f" || echo "MISSING: $f"; done`
Expected: 无输出（全部包含）

**Step 4: 验证所有 SKILL.md ≤ 500 行**

Run: `for f in $(find skills/ -name "SKILL.md"); do lines=$(wc -l < "$f"); if [ "$lines" -gt 500 ]; then echo "OVER: $f ($lines lines)"; fi; done`
Expected: 无输出（全部 ≤ 500 行）

**Step 5: 验证拆分文件存在且被引用**

Run:
```bash
# video-prompt-generator 参考文件
ls skills/video-prompt-generator/realism-system.md skills/video-prompt-generator/film-aesthetics.md skills/video-prompt-generator/motion-physics.md skills/video-prompt-generator/character-consistency.md skills/video-prompt-generator/time-compensation.md skills/video-prompt-generator/platform-reference.md

# figma-capture 参考文件
ls skills/demo-doc-generator/figma-capture/incremental-detection.md skills/demo-doc-generator/figma-capture/local-image-mode.md

# pm:architect 参考文件
ls skills/pm/architect/completeness-framework.md skills/pm/architect/document-templates.md
```
Expected: 全部存在，无 "No such file" 错误
