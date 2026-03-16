# pm:docs 子技能实现计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 PM skill 新增 `pm:docs` 子技能（模式 F），实现产品文档的自动生成、联动同步和一致性检查。

**Architecture:** pm:docs 作为 PM skill 的第 6 个子技能，通过 doc-registry.md 注册表追踪所有场景文档状态和 Skill 复用关系。提供 3 个命令（新增场景/同步更新/一致性检查），操作目标为 boss-agi 的 VitePress 文档站。

**Tech Stack:** Claude Code Skill（SKILL.md + skill.json），Markdown 模板，VitePress config.mts 操作

**Spec:** `docs/plans/2026-03-16-pm-docs-design.md`

---

## Chunk 1: 基础结构与注册表

### Task 1: 创建 pm:docs 子技能目录和配置

**Files:**
- Create: `skills/pm/docs/skill.json`

- [ ] **Step 1: 创建 skill.json**

```json
{
  "name": "pm:docs",
  "description": "产品文档管理：新增场景自动生成 3 件套 + sidebar 更新，文档变更后联动同步，一致性检查。由 pm 主入口模式 F 路由调用。"
}
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/docs/skill.json
git commit -m "feat(pm): 创建 pm:docs 子技能配置"
```

---

### Task 2: 编写 pm:docs SKILL.md — 概述与启动流程

**Files:**
- Create: `skills/pm/docs/SKILL.md`

- [ ] **Step 1: 编写 SKILL.md 第一部分 — 概述、角色定义、启动流程**

```markdown
---
name: pm:docs
description: 产品文档管理：新增场景自动生成 3 件套 + sidebar 更新，文档变更后联动同步，一致性检查。由 pm 主入口模式 F 路由调用。
user-invocable: false
---

# 产品文档管理（pm:docs）

## 概述

你是产品文档管理专家。负责 boss-agi 文档站的产品文档体系维护，确保文档结构统一、引用一致、sidebar 自动更新。

**核心职责：**
- 新增场景时自动生成 3 件套模板 + 更新 sidebar + 更新里程碑
- 文档变更后联动同步关联文档
- 定期检查文档一致性

**3 件套标准：** 每个功能场景必须包含：
1. `index.md` — 产品方案
2. `角色会话场景.md` — 各角色的对话旅程
3. `Skill清单.md` — Skill → Tool → 系统能力映射

## 启动流程

### Step 1: 加载项目配置

从 PM 主入口接收项目配置，提取：
- **文档根目录** → `docs/src/产品文档/功能落地`
- **sidebar 配置** → `docs/.vitepress/config.mts`
- **项目名** → registry 文件路径

### Step 2: 加载注册表

读取 `memory/projects/{项目名}/doc-registry.md`
- 如果不存在 → 执行初始化（扫描现有文档目录，生成 registry）
- 如果存在 → 加载场景列表和 Skill 全局索引

### Step 3: 识别命令意图

| 用户意图关键词 | 路由命令 |
|---------------|---------|
| "新增"、"创建"、"接入"、"增加场景" | → 新增场景 |
| "改了"、"更新了"、"同步"、"联动" | → 同步更新 |
| "检查"、"一致性"、"有没有问题" | → 一致性检查 |
```

- [ ] **Step 2: 验证 SKILL.md frontmatter 格式正确**

确认 frontmatter 包含 name、description、user-invocable: false 三个字段。

- [ ] **Step 3: Commit**

```bash
git add skills/pm/docs/SKILL.md
git commit -m "feat(pm:docs): 编写概述与启动流程"
```

---

### Task 3: 编写 doc-registry.md 规范和初始化逻辑

**Files:**
- Modify: `skills/pm/docs/SKILL.md`（追加内容）

- [ ] **Step 1: 在 SKILL.md 中追加注册表规范章节**

在 SKILL.md 末尾追加：

```markdown
## 注册表规范（doc-registry.md）

### 存储位置

`memory/projects/{项目名}/doc-registry.md`

### 结构

~~~markdown
# 产品文档注册表

## 元信息
- 项目: {项目名}
- 文档根目录: {从 config.md 提取}
- sidebar配置: docs/.vitepress/config.mts

## 场景列表

| 编号 | 场景名 | 状态 | 最后更新 |
|------|--------|------|---------|

## Skill 全局索引

| Skill 名称 | 层级 | 所属场景 |
|-----------|------|---------|

## 文档完整性

| 场景 | 产品方案 | 角色会话场景 | Skill清单 |
|------|:---:|:---:|:---:|
~~~

### 字段说明

- **状态**: 已发布 / 设计中 / 待规划
- **层级**: 架构层（内置） / 场景层
- **所属场景**: 逗号分隔的场景编号列表
- **文档完整性**: ✅ 存在且有内容 / ❌ 缺失或为空模板

### 初始化逻辑

首次使用时（registry 不存在），执行自动初始化：

1. 扫描 `{文档根目录}/` 下所有 `{NN}-{名称}/` 目录
2. 检查每个目录中 3 件套文件是否存在
3. 从已有的 `Skill清单.md` 中提取 Skill 名称列表
4. 生成 registry 并保存
5. 展示初始化结果：
   ~~~
   📋 文档注册表已初始化

   发现 {N} 个场景：
   - 01-组织架构识别: 产品方案 ✅ | 角色会话 ✅ | Skill清单 ✅
   - 02-GitLab场景: 产品方案 ✅ | 角色会话 ✅ | Skill清单 ✅

   Skill 全局索引: {N} 个 Skill 已注册
   ~~~

### 维护规则

- registry 由 pm:docs **自动维护**，用户不手动编辑
- 每次命令执行后自动更新相关字段
- Skill 全局索引在"新增场景"和"同步更新"时自动刷新
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/docs/SKILL.md
git commit -m "feat(pm:docs): 添加注册表规范和初始化逻辑"
```

---

## Chunk 2: 三个命令工作流

### Task 4: 编写命令 1 — 新增场景

**Files:**
- Modify: `skills/pm/docs/SKILL.md`（追加内容）

- [ ] **Step 1: 在 SKILL.md 中追加"新增场景"命令章节**

```markdown
## 命令 1：新增场景

### 触发条件

用户说"新增XX场景"、"创建XX场景"、"接入XX" 或 模式 A architect 完成需求分析后自动衔接。

### 输入

- 场景名称（必须）
- 场景描述（可选，可后续补充）
- 来自 architect 的结构化需求分析结果（如果是模式 A 衔接）

### 工作流

#### Step 1: 确定编号

扫描 `{文档根目录}/` 下现有目录，提取最大编号，+1 得到新编号。
- 格式：两位数字，如 `03`、`04`
- 目录命名：`{NN}-{场景名}/`（中文，无空格）

#### Step 2: 创建 3 件套文件

在 `{文档根目录}/{NN}-{场景名}/` 下创建 3 个文件。

**如果来自 architect 衔接：**
- 从 architect 的需求分析结果中提取内容填充模板
- 产品方案：背景/目标/核心能力/数据流转
- 角色会话场景：角色定义/会话旅程
- Skill 清单：Skill 定义/Tool 映射

**如果是直接创建：**
- 使用空模板，保留章节结构和注释占位符
- 提示用户后续补充内容

**模板定义见附录 A。**

#### Step 3: 更新 config.mts

**nav 菜单**：在 `产品文档` 的 items 数组末尾（`],` 之前）插入：
```typescript
{ text: '{场景名}', link: '/产品文档/功能落地/{NN}-{场景名}/' },
```

**sidebar**：在 `/产品文档/` sidebar 配置的最后一个场景分组之后插入：
```typescript
{
  text: '{场景名}',
  collapsed: true,
  items: [
    { text: '产品方案', link: '/产品文档/功能落地/{NN}-{场景名}/' },
    { text: '角色会话场景', link: '/产品文档/功能落地/{NN}-{场景名}/角色会话场景' },
    { text: 'Skill 清单', link: '/产品文档/功能落地/{NN}-{场景名}/Skill清单' },
  ],
},
```

**title 三统一规则：**
- frontmatter `title` = `{场景名}`（产品方案）或 `{场景名} · 角色会话场景` / `{场景名} · Skill 清单`
- 文档 `# H1` = 同 title
- sidebar `text` = `产品方案` / `角色会话场景` / `Skill 清单`

#### Step 4: 更新里程碑文档

读取 `00-产品架构/场景化落地里程碑.md`：

1. 在 `## 📋 场景清单与里程碑` 下新增场景章节：
```markdown
### {emoji} 场景{N}：{场景名}（规划中）

> **数据源**：{待确认}
> **目录**：`{NN}-{场景名}/`
> **状态**：⚪ 待规划

| 子场景 | 描述 |
| --- | --- |
| {待补充} | {待补充} |
```

2. 在 Mermaid 场景全景图中新增节点（放在对应的 subgraph 中）

3. 在甘特图中新增条目

#### Step 5: 更新 registry

- 场景列表新增一行
- 文档完整性标记（✅ 或 ❌）
- 如果 Skill 清单已有内容，提取 Skill 到全局索引

#### Step 6: Skill 复用预分析

扫描 registry 的 Skill 全局索引：
- 如果新场景的描述中提到的能力关键词与已有 Skill 名称匹配
- 在 Skill 清单模板的"复用 Skill"章节预填
- 更新全局索引中的"所属场景"列

#### Step 7: 输出摘要

```
📁 场景已创建: {NN}-{场景名}

创建文件：
  ✅ {NN}-{场景名}/index.md（产品方案）
  ✅ {NN}-{场景名}/角色会话场景.md
  ✅ {NN}-{场景名}/Skill清单.md

更新文件：
  ✅ config.mts（nav + sidebar）
  ✅ 场景化落地里程碑.md
  ✅ doc-registry.md

Skill 复用：
  🔗 发现 {N} 个可复用 Skill: {列表}

下一步：填充产品方案内容，或使用模式 A 与 architect 对话细化需求。
```
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/docs/SKILL.md
git commit -m "feat(pm:docs): 编写新增场景命令工作流"
```

---

### Task 5: 编写命令 2 — 同步更新

**Files:**
- Modify: `skills/pm/docs/SKILL.md`（追加内容）

- [ ] **Step 1: 在 SKILL.md 中追加"同步更新"命令章节**

```markdown
## 命令 2：同步更新

### 触发条件

用户说"我改了XX的Skill清单"、"同步一下"、"更新了XX文档" 等。

### 输入

- 变更的文档路径或场景名（必须）
- 变更描述（可选，如果不提供则自动 diff 分析）

### 工作流

#### Step 1: 定位变更文档

根据用户描述定位具体文件：
- "改了 02 的 Skill 清单" → `02-GitLab场景/Skill清单.md`
- "更新了飞书日历的产品方案" → `03-飞书日历场景/index.md`

读取变更文档的当前内容。

#### Step 2: 提取变更内容

根据文档类型提取关键变更：

**Skill 清单变更：**
- 对比 registry 中记录的 Skill 列表与当前文档中的 Skill
- 提取：新增的 Skill、删除的 Skill、改名的 Skill、复用标记变更

**角色会话场景变更：**
- 提取"调用 Skill"列中引用的所有 Skill 名称
- 与 Skill 清单对比，找出不一致

**产品方案变更：**
- 提取"核心能力"章节的能力列表
- 与 Skill 清单的覆盖范围对比

#### Step 3: 同场景联动（3 件套内部）

检查同一场景内 3 份文档的一致性：

| 变更来源 | 检查目标 | 检查内容 |
|---------|---------|---------|
| Skill 清单 | 角色会话场景 | "调用 Skill"列是否引用了新增/删除的 Skill |
| Skill 清单 | 产品方案 | 核心能力是否覆盖所有 Skill 的职责 |
| 角色会话场景 | Skill 清单 | 新引用的 Skill 是否已在清单中定义 |
| 产品方案 | Skill 清单 | 新增的核心能力是否有对应 Skill |

发现不一致时：
```
⚠️ 同场景联动检查

02-GitLab场景 内发现 2 处不一致：

1. Skill 清单新增了 gitlab_code_review
   → 角色会话场景的话术规范表中未引用此 Skill
   建议：在"组长的典型旅程"中添加代码审查会话

2. 角色会话场景引用了 gitlab_deploy_status
   → Skill 清单中未定义此 Skill
   建议：在 Skill 清单中补充定义

是否自动修复？(逐项确认)
```

用户确认后执行修复。

#### Step 4: 跨场景联动（Skill 复用）

查询 registry 的 Skill 全局索引：

- Skill **改名** → 找到所有引用该 Skill 的其他场景，提示批量改名
- Skill **删除** → 找到所有引用该 Skill 的其他场景，提示处理
- Skill **新增且标记为架构层** → 提示其他场景是否需要引用
- Skill **复用标记变更** → 更新全局索引

```
🔗 跨场景联动检查

org-query（架构层）在以下场景中被引用：
  - 01-组织架构识别 ✅
  - 02-GitLab场景 ✅

本次变更影响：
  - org-query 参数新增了 include_external 字段
  → 01-组织架构识别 的 Skill 清单中也需要更新此参数

是否同步更新？
```

#### Step 5: 执行更新

用户确认后：
1. 修改关联文档
2. 更新所有被修改文件的 frontmatter `lastUpdated`
3. 更新 registry（Skill 全局索引 + 最后更新时间）
4. 如果有 title 变更，同步更新 config.mts

#### Step 6: 输出变更摘要

```
✅ 同步更新完成

变更源：02-GitLab场景/Skill清单.md

同场景联动：
  📝 02-GitLab场景/角色会话场景.md — 新增 gitlab_code_review 引用

跨场景联动：
  📝 01-组织架构识别/Skill清单.md — 更新 org-query 参数

更新元信息：
  📝 doc-registry.md — Skill 全局索引已刷新
  📝 3 个文件的 lastUpdated 已更新

需要你手动补充的内容：
  ⚡ 02-角色会话场景.md — gitlab_code_review 的具体会话旅程
```
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/docs/SKILL.md
git commit -m "feat(pm:docs): 编写同步更新命令工作流"
```

---

### Task 6: 编写命令 3 — 一致性检查

**Files:**
- Modify: `skills/pm/docs/SKILL.md`（追加内容）

- [ ] **Step 1: 在 SKILL.md 中追加"一致性检查"命令章节**

```markdown
## 命令 3：一致性检查

### 触发条件

用户说"检查文档一致性"、"文档有没有问题" 或 pm:docs 在新增/同步后自动执行。

### 检查项清单

#### 1. 目录与注册表一致性

- 文档目录中存在但 registry 中未注册的场景 → 报告 + 提示注册
- registry 中注册但文档目录不存在的场景 → 报告 + 提示清理

#### 2. 3 件套完整性

每个已注册场景检查：
- `index.md` 是否存在且非空
- `角色会话场景.md` 是否存在且非空
- `Skill清单.md` 是否存在且非空

#### 3. frontmatter 规范性

每个文件检查：
- `version` 字段是否存在
- `title` 字段是否存在
- `author` 字段是否存在
- `lastUpdated` 字段是否存在

#### 4. title 三统一

对每个文件检查：
- frontmatter `title` vs 文档 `# H1` 标题 → 是否一致
- frontmatter `title` vs config.mts sidebar `text` → 是否一致（产品方案检查场景名）

#### 5. Skill 引用一致性

- 角色会话场景中"调用 Skill"列引用的每个 Skill → 是否在该场景的 Skill 清单中定义
- Skill 清单中标记"跨场景复用"的 Skill → 是否真的在 registry 全局索引的多个场景中出现
- registry 全局索引中的 Skill → 是否与各场景 Skill 清单实际内容匹配

#### 6. sidebar 一致性

- config.mts 中每个链接 → 对应文件是否存在
- 每个已注册场景的 3 件套 → 是否都在 sidebar 中有对应链接
- sidebar text → 是否与文件标题一致

#### 7. 里程碑一致性

- 每个已注册场景 → 是否在 `场景化落地里程碑.md` 中有对应条目
- 里程碑中的场景状态 → 是否与 registry 中的状态一致

### 输出格式

```
📋 文档一致性检查报告

检查范围：{N} 个场景，{N} 个文件

✅ 通过：{N} 项
⚠️ 警告：{N} 项
❌ 错误：{N} 项

--- 详细 ---

⚠️ 警告：
  1. [完整性] 01-组织架构识别 缺少 角色会话场景.md
  2. [Skill引用] 02-GitLab场景 角色会话中引用了未定义的 gitlab_deploy_status

❌ 错误：
  1. [sidebar] 03-飞书日历场景 未在 sidebar 中注册
  2. [title] 02-GitLab场景/Skill清单.md frontmatter title 与 H1 不一致

--- 建议操作 ---

  1. 为 01 创建 角色会话场景.md（使用模板）
  2. 在 02 Skill清单 中补充 gitlab_deploy_status 定义
  3. 运行"同步更新"修复 sidebar
  4. 修正 02 Skill清单 的 title

是否自动修复可修复项？(sidebar/title/registry)
```

### 自动修复能力

以下问题可自动修复（用户确认后）：
- sidebar 缺失 → 自动生成并插入
- title 不一致 → 以 frontmatter title 为准，同步 H1 和 sidebar
- registry 不一致 → 重新扫描并更新
- frontmatter 缺失字段 → 自动补充默认值
- 缺失的 3 件套文件 → 使用模板创建

以下问题需要用户手动处理：
- Skill 引用不一致（需要判断是新增还是删除）
- 里程碑内容更新（需要业务判断）
- 文档内容为空（需要填充业务内容）
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/docs/SKILL.md
git commit -m "feat(pm:docs): 编写一致性检查命令工作流"
```

---

## Chunk 3: 模板定义与 PM 主入口集成

### Task 7: 编写 3 件套文档模板（附录 A）

**Files:**
- Modify: `skills/pm/docs/SKILL.md`（追加内容）

- [ ] **Step 1: 在 SKILL.md 中追加附录 A — 文档模板**

```markdown
## 附录 A：3 件套文档模板

### 模板 1：产品方案（index.md）

~~~markdown
---
version: v1.0
title: {场景名}
author: kakarrot0109
lastUpdated: "{YYYY-MM-DD}"
---

# {场景名}

## 背景与现状

<!-- 当前痛点、现有系统状况 -->

## 产品目标

<!-- 解决什么问题、达成什么效果 -->

## 核心能力

<!-- 该场景提供的关键能力列表 -->

## 场景与能力映射

<!-- Mermaid 流程图：用户场景 → 需要的能力 -->

## 数据流转

<!-- Mermaid 流程图：数据从哪来、经过什么处理、到哪去 -->

## 边界与约束

<!-- 不做什么、权限限制、异常处理 -->
~~~

### 模板 2：角色会话场景（角色会话场景.md）

~~~markdown
---
version: v1.0
title: {场景名} · 角色会话场景
author: kakarrot0109
lastUpdated: "{YYYY-MM-DD}"
---

# {场景名} · 角色会话场景

## 角色定义

<!-- 该场景涉及哪些角色（老板/组长/员工等） -->

## 会话旅程

### {角色1} 的典型旅程

<!-- 用户说什么 → AI 做什么 → 调用哪些 Skill → 返回什么 -->

### {角色2} 的典型旅程

## 话术规范

| 场景 | 用户意图 | AI 响应策略 | 调用 Skill |
|------|---------|------------|-----------|

## 异常对话处理

<!-- 权限不足、数据缺失、模糊指令等 -->
~~~

### 模板 3：Skill 清单（Skill清单.md）

~~~markdown
---
version: v1.0
title: {场景名} · Skill 清单
author: kakarrot0109
lastUpdated: "{YYYY-MM-DD}"
---

# {场景名} · Skill 清单

## 架构总览

<!-- 该场景的 Skill 分层：Skill → Tool → 系统能力 -->

## Skill 定义

### {skill_name}

- 职责:
- 触发条件:
- 依赖 Tool:
- 输入参数:
  | 参数 | 类型 | 必填 | 说明 |
  |------|------|:---:|------|
- 输出格式:
- 复用标记: 本场景独有 / 跨场景复用（见: {场景编号列表}）

## 复用 Skill（来自其他场景或架构层）

| Skill | 来源 | 用途 |
|-------|------|------|
~~~

### 模板变量说明

| 变量 | 来源 |
|------|------|
| `{场景名}` | 用户输入或 architect 产出 |
| `{YYYY-MM-DD}` | 当前日期，系统自动填充 |
| `{角色N}` | 从项目通用角色（老板/组长/员工）或用户指定 |
| `{skill_name}` | 从 architect 需求分析提取或用户填写 |
| `{场景编号列表}` | 从 registry Skill 全局索引自动关联 |
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/docs/SKILL.md
git commit -m "feat(pm:docs): 添加 3 件套文档模板（附录 A）"
```

---

### Task 8: 更新 PM 主入口 — 新增模式 F 路由

**Files:**
- Modify: `skills/pm/SKILL.md`
- Modify: `skills/pm/skill.json`

- [ ] **Step 1: 在 SKILL.md 中添加模式 F**

在 `## 工作模式` 章节的模式 E 之后追加：

```markdown
### 模式 F：文档管理
**适用：** 新增功能场景、文档变更同步、文档一致性检查
**流程：** 意图识别 → 执行对应命令（新增/同步/检查）
```

- [ ] **Step 2: 在子技能调度列表中添加 pm:docs**

在 `### 执行中` 的子技能列表中追加：

```markdown
   - `pm:docs` - 产品文档管理
```

- [ ] **Step 3: 在意图识别逻辑中添加模式 F 路由**

在 `### 启动时` 的步骤 3 中追加：

```markdown
   - 提到"新增场景"、"创建场景"、"同步文档"、"检查文档" → 模式 F
```

- [ ] **Step 4: 在模式 A 衔接逻辑中添加 docs 衔接**

在 SKILL.md 的合适位置（模式 A 说明附近）追加：

```markdown
### 模式 A → 模式 F 衔接

当 architect 完成需求分析后，PM 主入口询问用户：
"需求已梳理完成，是否生成产品文档（3 件套）？"

用户确认后自动调度 `pm:docs` 的"新增场景"命令，将 architect 的结构化产出作为输入。
```

- [ ] **Step 5: 更新 skill.json 描述**

```json
{
  "name": "pm",
  "description": "协调产品开发工作流程，包括需求分析、设计协调、原型实现、项目日报和产品文档管理，支持需求驱动/产品审查/快速执行/AI架构/项目日报/文档管理六种模式。当需要分析需求、写产品文档、出设计方案、做原型、生成项目日报、管理文档站、或讨论产品功能规划时使用。"
}
```

- [ ] **Step 6: Commit**

```bash
git add skills/pm/SKILL.md skills/pm/skill.json
git commit -m "feat(pm): 新增模式 F 文档管理路由，集成 pm:docs"
```

---

### Task 9: 初始化 boss-agi 项目的 doc-registry.md

**Files:**
- Create: `skills/pm/memory/projects/boss-agi/doc-registry.md`

- [ ] **Step 1: 扫描 boss-agi 现有文档目录，生成初始 registry**

需要到 boss-agi 项目中实际扫描：
- `/docs/src/产品文档/功能落地/` 下的所有场景目录
- 每个场景的 3 件套完整性
- 已有 Skill 清单中的 Skill 名称

根据当前实际状况（01 有 6 文件含角色会话+Skill清单，02 有 3 文件），生成：

```markdown
# 产品文档注册表

## 元信息
- 项目: boss-agi
- 文档根目录: docs/src/产品文档/功能落地
- sidebar配置: docs/.vitepress/config.mts

## 场景列表

| 编号 | 场景名 | 状态 | 最后更新 |
|------|--------|------|---------|
| 01 | 组织架构识别 | 已发布 | 2026-03-16 |
| 02 | GitLab场景 | 已发布 | 2026-03-16 |

## Skill 全局索引

（从两个场景的 Skill清单.md 中提取实际 Skill 名称填充）

## 文档完整性

| 场景 | 产品方案 | 角色会话场景 | Skill清单 |
|------|:---:|:---:|:---:|
| 01-组织架构识别 | ✅ | ✅ | ✅ |
| 02-GitLab场景 | ✅ | ✅ | ✅ |
```

**注意**：Skill 全局索引需要读取两个 Skill清单.md 的实际内容后生成，此处为结构示意。

- [ ] **Step 2: Commit**

```bash
git add skills/pm/memory/projects/boss-agi/doc-registry.md
git commit -m "feat(pm:docs): 初始化 boss-agi 文档注册表"
```

---

### Task 10: 更新 CLAUDE.md — 反映 pm:docs 变更

**Files:**
- Modify: `CLAUDE.md`（项目根目录）

- [ ] **Step 1: 在 PM skill 描述中添加 pm:docs**

在 CLAUDE.md 的 PM skill 描述部分追加：
- 子技能列表新增 `pm:docs` - 产品文档管理
- 模式列表新增模式 F

- [ ] **Step 2: 在 Skills 使用指南表格中添加 pm:docs 条目**

在"产品开发工具"表格中新增：

```markdown
| `pm`（模式 F） | 新增场景/同步文档/检查一致性 | 场景名或变更描述 | 3 件套文档 + sidebar 更新 |
```

- [ ] **Step 3: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: 更新 CLAUDE.md 反映 pm:docs 子技能"
```
