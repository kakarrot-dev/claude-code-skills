# Obsidian Markdown Formatter v2 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Upgrade obsidian-markdown-formatter from a single skill to a sub-skill team (analyze/format/archive) with AI-powered categorization, unified frontmatter, and smart archiving.

**Architecture:** 3 sub-skills (analyze, format, archive) coordinated by a main router skill. The main skill shows a menu card for mode selection. analyze reads content and decides category/tags/target directory. format applies 5-phase markdown formatting with enhanced frontmatter. archive moves files after user confirmation.

**Tech Stack:** Pure prompt-based skills (SKILL.md + skill.json), no scripts needed.

**Reference:** Design doc at `docs/plans/2026-02-24-obsidian-markdown-formatter-v2-design.md`

---

### Task 1: Create sub-skill directory structure and skill.json files

**Files:**
- Create: `skills/obsidian-markdown-formatter/analyze/skill.json`
- Create: `skills/obsidian-markdown-formatter/format/skill.json`
- Create: `skills/obsidian-markdown-formatter/archive/skill.json`

**Step 1: Create analyze/skill.json**

```json
{
  "name": "obsidian-markdown-formatter:analyze",
  "description": "AI 内容分析：读取文档内容，智能判断 category/tags/description 和目标归档目录"
}
```

**Step 2: Create format/skill.json**

```json
{
  "name": "obsidian-markdown-formatter:format",
  "description": "Markdown 格式化：5 Phase 格式化流程，统一 frontmatter + 正文规范 + 可读性增强"
}
```

**Step 3: Create archive/skill.json**

```json
{
  "name": "obsidian-markdown-formatter:archive",
  "description": "智能归档：根据分析结果将文档移动到正确目录，展示归档计划并等待用户确认"
}
```

**Step 4: Commit**

```bash
git add skills/obsidian-markdown-formatter/analyze/skill.json skills/obsidian-markdown-formatter/format/skill.json skills/obsidian-markdown-formatter/archive/skill.json
git commit -m "feat(formatter): create sub-skill directory structure"
```

---

### Task 2: Write main SKILL.md (router + menu card)

**Files:**
- Modify: `skills/obsidian-markdown-formatter/SKILL.md` (complete rewrite)
- Modify: `skills/obsidian-markdown-formatter/skill.json` (update description)

**Step 1: Update skill.json description**

```json
{
  "name": "obsidian-markdown-formatter",
  "description": "Obsidian 知识库文档格式化工具（主入口），支持 AI 分析 + 格式化 + 智能归档三种模式"
}
```

**Step 2: Write new main SKILL.md**

The main SKILL.md should contain ONLY:

1. Frontmatter (name + description)
2. Overview: tool purpose, sub-skill team table
3. Entry card: ASCII card with 3 modes
4. Smart routing rules: table mapping user input → sub-skill invocation
5. Mode descriptions: what each mode does
6. Batch mode flow: how directory input triggers batch processing
7. Integration: how other skills can call formatter

**DO NOT include any formatting rules in the main SKILL.md** — those belong in format/SKILL.md.

Content outline for main SKILL.md:

````markdown
---
name: obsidian-markdown-formatter
description: Obsidian 知识库文档格式化工具（主入口），支持 AI 分析 + 格式化 + 智能归档三种模式
---

# Obsidian Markdown Formatter v2

## 概述

Obsidian 知识库文档的一站式处理工具，包含 3 个子 skill 协作：

| 子 Skill | 职责 |
|---|---|
| `obsidian-markdown-formatter:analyze` | AI 内容分析 → category/tags/description/目标目录 |
| `obsidian-markdown-formatter:format` | 5 Phase Markdown 格式化 + frontmatter 统一 |
| `obsidian-markdown-formatter:archive` | 展示归档计划 → 用户确认 → 移动文件 |

## 启动

展示入口卡片：

（include the full ASCII card from design doc）

## 智能路由

（routing table from design doc）

## 模式 1：完整处理

流程：analyze → format → archive
1. 调用 analyze 子 skill 分析所有文件
2. 展示分析结果和归档计划
3. 用户确认后，调用 format 格式化
4. 调用 archive 执行移动

## 模式 2：仅格式化

直接调用 format 子 skill，不分析不移动。

## 模式 3：仅分析

调用 analyze 子 skill，展示分类建议，不修改任何文件。

## 批量模式

（batch flow from design doc）

## 输入识别

（file vs directory detection logic, exclusion rules）

## 与其他 skill 的协作

（integration table from design doc）
````

**Step 3: Commit**

```bash
git add skills/obsidian-markdown-formatter/SKILL.md skills/obsidian-markdown-formatter/skill.json
git commit -m "feat(formatter): rewrite main SKILL.md as router with menu card"
```

---

### Task 3: Write analyze/SKILL.md

**Files:**
- Create: `skills/obsidian-markdown-formatter/analyze/SKILL.md`

**Step 1: Write analyze SKILL.md**

Content must include:

1. **Frontmatter**: name + description
2. **职责**: Read document content, AI-analyze to determine category/tags/description/target_dir
3. **输入**: file paths (single or multiple)
4. **三步决策流程**:
   - Step 1: Glob scan existing vault directories, build "directory → topic" mapping
   - Step 2: Read document content, extract core topic/keywords/domain
   - Step 3: Match to existing directory or suggest new one
5. **分类规则表**: content features → target directory mapping (from design doc)
6. **输出格式**: JSON structure per file with title/category/tags/description/target_dir/confidence/action
7. **特殊处理**: system files (skip), already-correct files (no_move), low confidence (mark)
8. **知识库根路径**: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/`
9. **系统文件白名单**: CLAUDE.md, 对话历史.md, 任务清单.md, 仪表盘.md
10. **批量模式**: how to handle multiple files, output as summary table

**Step 2: Commit**

```bash
git add skills/obsidian-markdown-formatter/analyze/
git commit -m "feat(formatter): add analyze sub-skill for AI content classification"
```

---

### Task 4: Write format/SKILL.md

**Files:**
- Create: `skills/obsidian-markdown-formatter/format/SKILL.md`

**Step 1: Write format SKILL.md**

This is the **core formatting engine**, migrated from the current SKILL.md with these changes:

1. **Remove** the router/menu/workflow sections (now in main SKILL.md)
2. **Remove** video-note specific fields (video_type, duration, language, difficulty, source)
3. **Remove** reference to `obsidian-frontmatter-standard.md` (doesn't exist)
4. **Update** Phase 2 frontmatter rules:
   - `category`: MUST have a value (from analyze result or AI inference), never `""`
   - `tags`: MUST have at least 2 tags (from analyze result or content extraction)
   - `description`: MUST have a value (from analyze result or first 100 chars), never `""`
   - `type`: values are `note | article | reference` only (remove `video-note`)
5. **Update** Phase 5 checklist: add "all required fields have non-empty values"
6. **Update** output example: show category with real value instead of `""`
7. **Keep** all Phase 3 (8 sub-items) and Phase 4 rules intact
8. **Add** section on "consuming analyze results": when analyze data is provided, use it for frontmatter fields
9. **Keep** batch progress display rules
10. **Keep** error handling rules

Content structure:

```
---
name: obsidian-markdown-formatter:format
description: 5 Phase Markdown 格式化 + frontmatter 统一
---

# Markdown 格式化引擎

## 核心原则
（only-format-not-content + batch-elegant-display）

## 输入
（file paths + optional analyze results）

## 工作流
（5 Phase overview）

## Phase 1: 提取与解析
（same as current）

## Phase 2: Frontmatter 规范
（UPDATED: unified 9 fields, all required, no video-note fields）

## Phase 3: 正文 Markdown 格式化
（SAME: all 8 sub-items H-1~H-7, L-1~L-7, T-1~T-5, C-1~C-8, Q-1~Q-5, LK-1~LK-5, I-1~I-6, S-1~S-5）

## Phase 4: 可读性增强
（SAME: emoji table + heading hierarchy）

## Phase 5: 完整性校验
（UPDATED: add non-empty field check）

## 完整处理示例
（UPDATED: show real category value）

## 批量模式进度展示
（SAME: card-style progress）

## 错误处理
（SAME）

## 工具使用
（SAME: Read, Glob, Write, Bash）
```

**Step 2: Verify no rules are lost**

Compare the new format/SKILL.md against the current SKILL.md:
- All H-* rules present
- All L-* rules present
- All T-* rules present
- All C-* rules present (including nested code block examples)
- All Q-* rules present
- All LK-* rules present
- All I-* rules present
- All S-* rules present
- Emoji table complete
- Progress display rules complete

**Step 3: Commit**

```bash
git add skills/obsidian-markdown-formatter/format/
git commit -m "feat(formatter): add format sub-skill with enhanced frontmatter rules"
```

---

### Task 5: Write archive/SKILL.md

**Files:**
- Create: `skills/obsidian-markdown-formatter/archive/SKILL.md`

**Step 1: Write archive SKILL.md**

Content must include:

1. **Frontmatter**: name + description
2. **职责**: Move formatted documents to target directories based on analyze results
3. **输入**: List of analyze results (file → target_dir mappings)
4. **归档计划表**: ASCII table format showing current location → target location + confidence
5. **确认机制**: Display plan → user confirms (Y/edit/skip) → execute
6. **目录创建**: Auto-create target dirs if they don't exist
7. **冲突处理**:
   - Same content → skip
   - Different content → ask user (overwrite/rename/skip)
8. **安全规则**:
   - System files never moved (CLAUDE.md, 对话历史.md, 任务清单.md, 仪表盘.md)
   - Must have user confirmation before any move
   - Use `mv` for atomic moves
9. **完成报告**: Summary of moved/skipped/failed files
10. **工具使用**: Bash (mv, mkdir), Read (conflict detection)

**Step 2: Commit**

```bash
git add skills/obsidian-markdown-formatter/archive/
git commit -m "feat(formatter): add archive sub-skill for smart file organization"
```

---

### Task 6: Clean up old files

**Files:**
- Delete: `skills/obsidian-markdown-formatter/README.md`

**Step 1: Delete README.md**

The skill team doesn't need a separate README — the main SKILL.md serves as documentation.

```bash
git rm skills/obsidian-markdown-formatter/README.md
```

**Step 2: Commit**

```bash
git commit -m "chore(formatter): remove redundant README.md"
```

---

### Task 7: Update project CLAUDE.md

**Files:**
- Modify: `skills/obsidian-markdown-formatter/../../CLAUDE.md` (project root `.claude/CLAUDE.md` is not in skills, but the project-level CLAUDE.md at repo root)

**Step 1: Update the obsidian-markdown-formatter section in the project CLAUDE.md**

Find the current entry:
```
**6. obsidian-markdown-formatter** (`/obsidian-markdown-formatter`)
- Markdown 格式化工具
- 批量对 Obsidian 知识库文档进行标准 Markdown 格式化
...
```

Replace with:
```
**6. obsidian-markdown-formatter** (`/obsidian-markdown-formatter`)
- Obsidian 知识库文档格式化工具（v2，1主skill + 3子skill）
- 支持三种模式：完整处理 / 仅格式化 / 仅分析
- 子 skill 团队：
  - `obsidian-markdown-formatter:analyze` - AI 内容分析，智能分类和标签生成
  - `obsidian-markdown-formatter:format` - 5 Phase Markdown 格式化 + frontmatter 统一
  - `obsidian-markdown-formatter:archive` - 展示归档计划，确认后移动文件到正确目录
```

Also update the directory structure tree to show the new sub-directories.

Also update the "知识库工具" table and "格式规范流程" diagram.

**Step 2: Commit**

```bash
git add .claude/CLAUDE.md
git commit -m "docs: update CLAUDE.md for formatter v2 sub-skill team"
```

---

### Task 8: Verification and final commit

**Step 1: Verify directory structure**

```bash
find skills/obsidian-markdown-formatter -type f | sort
```

Expected output:
```
skills/obsidian-markdown-formatter/SKILL.md
skills/obsidian-markdown-formatter/analyze/SKILL.md
skills/obsidian-markdown-formatter/analyze/skill.json
skills/obsidian-markdown-formatter/archive/SKILL.md
skills/obsidian-markdown-formatter/archive/skill.json
skills/obsidian-markdown-formatter/format/SKILL.md
skills/obsidian-markdown-formatter/format/skill.json
skills/obsidian-markdown-formatter/skill.json
```

**Step 2: Verify each skill.json has correct name**

- Main: `obsidian-markdown-formatter`
- Analyze: `obsidian-markdown-formatter:analyze`
- Format: `obsidian-markdown-formatter:format`
- Archive: `obsidian-markdown-formatter:archive`

**Step 3: Verify format/SKILL.md contains all formatting rules**

Check for presence of:
- H-1 through H-7
- L-1 through L-7
- T-1 through T-5
- C-1 through C-8
- Q-1 through Q-5
- LK-1 through LK-5
- I-1 through I-6
- S-1 through S-5
- Emoji mapping table (20+ entries)
- Phase 5 checklist

**Step 4: Verify no reference to deleted/nonexistent files**

Search for `obsidian-frontmatter-standard.md` — should not appear in any file.
Search for `video-note` — should not appear in any file.
Search for `video_type` — should not appear in any file.

**Step 5: Run git status to confirm clean state**

```bash
git status
```

Expected: clean working tree, all changes committed.
