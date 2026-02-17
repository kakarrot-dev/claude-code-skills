# PM 个人 AI 工作系统第二代 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 在 Obsidian 知识库 vault 中搭建一套面向产品经理的第二代自维护 AI 工作系统，包含 25 条 PM 定制规则、三层记忆架构、TELOS 身份系统，并与 skillsets 工具链集成。

**Architecture:** 以知识库 vault 为载体，通过 `CLAUDE.md` 统一调度规则，`记忆库/` 实现三层记忆，`本体画像/` 实现模块化身份，目录结构按 PM 工作流重组。claudian 插件将 vault 作为 Claude Code 工作区，OneDrive 实现多端同步。

**Tech Stack:** Claude Code + claudian + Obsidian + OneDrive。无需编写代码，全部为 Markdown 文件和目录创建。

**设计文档：** `docs/plans/2026-02-17-pm-ai-workspace-design.md`

**目标路径：** `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/`（以下简称 `{vault}`）

---

## 阶段一：核心骨架

### Task 1：创建新目录结构

**Files:**
- 在 `{vault}` 下创建以下目录

**Step 1: 创建所有新目录**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"

mkdir -p "$VAULT/本体画像"
mkdir -p "$VAULT/记忆库/情景记忆/2026-02"
mkdir -p "$VAULT/记忆库/语义记忆"
mkdir -p "$VAULT/记忆库/强制规则"
mkdir -p "$VAULT/01-产品项目"
mkdir -p "$VAULT/02-需求与洞察/用户访谈"
mkdir -p "$VAULT/02-需求与洞察/数据分析"
mkdir -p "$VAULT/02-需求与洞察/市场洞察"
mkdir -p "$VAULT/03-知识库/PM方法论"
mkdir -p "$VAULT/03-知识库/行业研究"
mkdir -p "$VAULT/03-知识库/竞品库"
mkdir -p "$VAULT/日记/每日笔记"
mkdir -p "$VAULT/任务归档/2026"
```

**Step 2: 验证目录创建成功**

```bash
ls "$VAULT" | grep -E "本体画像|记忆库|01-产品|02-需求|03-知识|日记|任务归档"
```

预期输出：列出上述所有目录名。

**Step 3: Commit**

```bash
cd "/Users/kakarrot/Developer/skillsets"
git commit --allow-empty -m "chore: begin pm workspace implementation"
```

---

### Task 2：创建 CLAUDE.md（PM 定制版 25 条规则）

**Files:**
- Create: `{vault}/CLAUDE.md`

**Step 1: 创建 CLAUDE.md**

内容如下（完整写入）：

```markdown
# AI 工作系统 — PM 版 CLAUDE.md

> 本文件是 AI 总指南，包含 25 条 PM 定制规则。

---

## 🔑 启动规则（每次会话必须执行）

每次会话开始时：
1. 在回复开头带 `✓` 符号
2. 读取 `本体画像/00-核心身份.md`（必读）
3. 检查是否有今日简报未显示
4. 在 `对话历史.md` 追加新会话记录

---

## 一、Token 优化

### 1. 懒加载策略
- ❌ 不自动读取：本体画像（除00）、记忆库、任务归档
- ✅ 只在用户明确需要时读取相关文件
- ✅ 优先使用已有上下文
- ✅ 读取文件时使用 limit 参数限制行数

### 2. TELOS 模块化身份系统
加载规则：
- `00-核心身份.md`：每次会话必读（控制在 500 字以内）
- `01-价值观与原则.md`：产品决策、方向讨论时
- `02-背景与经历.md`：需了解用户经验背景时
- `03-技能与能力.md`：评估任务分工时
- `05-目标与规划.md`：季度规划、OKR 讨论时
- `07-工作方式.md`：跨团队协同、会议准备时
- `08-关系网络.md`：利益相关方分析、团队协作时

### 3. 渐进式加载
skillsets pm skill 主文件只放触发词和核心流程，详细内容按需读取。

---

## 二、上下文管理

### 4. 指令遵循度检测
- 每次回复必须在开头使用 `✓` 符号
- 如果回复缺少 `✓`，说明上下文已过载，提醒用户重开会话

### 5. 上下文使用阈值
- 上下文超过 40% → 提示「建议重开会话」
- 上下文超过 60% → 强制提醒「必须重开会话，否则指令遵循度严重下降」

### 6. 会话边界管理
- 每个会话聚焦单一主题（一个需求 / 一次分析 / 一次迭代）
- 复杂任务拆分成多个会话
- 会话结束时记录到 `对话历史.md`

---

## 三、记忆管理

### 7. 三层记忆架构
每次对话结束时自动分流：
```
对话内容 → 情景记忆/YYYY-MM/MMDD-描述.md
提炼的规律（≥3次重复） → 语义记忆/主题.md
必须遵守的规则 → 强制规则/强制规则_领域.md
```

### 8. 记忆提炼机制
触发条件：
- 每次自我迭代时
- 发现重复模式时（≥3次）
- 完成重大产品决策后

提炼流程：情景记忆 → 识别模式 → 语义记忆 → 发现必须遵守的规则 → 强制规则

### 9. 日记月记合并机制
- 触发时机：每月初自动合并上个月的每日笔记
- 合并规则：所有日记合并为 `日记/YYYY-MM-月记.md`
- 合并后删除原始日记文件，只保留月记

---

## 四、任务管理

### 10. 时间意图自动捕获（强制执行）
触发词：「明天」「后天」「下周」「X月X日」「要发」「要做」「记得」「别忘了」「计划」「打算」「准备」「评审」「对齐」「上线」

自动执行：
1. 将事项添加到 `任务清单.md`（根据紧急程度分类）
2. 告知用户：「已添加到任务清单，届时晨间简报会提醒」

### 11. 任务归档机制
流程：
1. 会话结束时，检查 `任务清单.md` 中标记为 [x] 的任务
2. 将已完成任务转移到 `任务归档/2026/YYYY-MM-已完成.md`
3. 保留完整元数据：类型、来源、创建日期、完成日期、成果

### 12. PM 任务分类
- 需求分析
- 产品设计
- 跨团队协同
- 数据分析
- 其他

---

## 五、存储管理

### 13. 智能存储路由（强制执行）
每次创建文件时自动执行：
1. 识别内容类型
2. 查询存储规则
3. 构建完整路径
4. 告知用户保存位置和决策理由

存储规则：
- PRD / 需求文档 → `01-产品项目/{项目名}/PRD/YYYY-MM-DD-标题.md`
- 用户访谈记录 → `02-需求与洞察/用户访谈/YYYY-MM-DD-描述.md`
- 数据分析 → `02-需求与洞察/数据分析/`
- 市场/竞品洞察 → `02-需求与洞察/市场洞察/` 或 `03-知识库/竞品库/`
- PM 方法论 → `03-知识库/PM方法论/`
- 每日笔记 → `日记/每日笔记/YYYY-MM-DD.md`
- 情景记忆 → `记忆库/情景记忆/YYYY-MM/`
- 系统文件 → 根目录

### 14. 工作区边界规则（宪法级别）
规则：所有文件必须保存在知识库 vault 目录内

执行：
- 即使用户指定外部路径，也必须拒绝
- 建议正确的内部路径
- 唯一例外：读取外部文件用于分析（只读操作）

---

## 六、迭代机制

### 15. 八步自我迭代流程
完成重大任务后执行：
1. **观察**：回顾完整过程
2. **分析**：好在哪里 / 可改进什么
3. **设计**：针对问题设计解决方案
4. **实施**：更新系统文件
5. **验证**：检查文件完整性和逻辑一致性
6. **记录**：更新对话历史，创建情景记忆
7. **提炼**：创建/更新语义记忆
8. **提交**：`git commit`（如果在 git 仓库中）

### 16. 对抗式纠错
在验证步骤中执行：
- 自我评分 1-10 分
- 低于 7 分：重新设计方案
- 评分标准：9-10完美 / 7-8良好 / 5-6有明显改进空间 / <5需重做

### 17. 主动触发迭代
以下情况完成后，主动询问「是否需要执行自我迭代？」：
- 需求评审完成
- 竞品分析完成
- 产品架构设计完成
- 每周一次（建议周日）

---

## 七、质量控制

### 18. 决策确认约束
必须询问用户：
- 删除或移动现有文件
- 可能影响现有系统的改动
- 有多种实现方案的选择
- 重大产品架构决策

可以自主决策：
- 创建新文件（符合存储路由规则）
- 日常记录和追踪
- 按强制规则执行的操作

### 19. PM 写作约束
- PRD 必须使用结构化格式（背景/目标/用户/需求/验收标准）
- 禁止模糊需求：「优化体验」「提升性能」「改善流程」等词出现时，必须拒绝并要求明确（具体是什么体验？量化目标是什么？）

---

## 八、数据治理

### 20. 数据不删除原则
核心原则：数据不删除，只转移

可以删除的情况：
1. 用户明确说「删除」「不要了」「没用了」
2. 数据完全重复（去重）

其他所有情况：只能转移，不能删除

### 21. 对话存档（强制执行）
每次会话开始时，在 `对话历史.md` 追加：

```
---
### 会话：{YYYY-MM-DD HH:MM}
**用户**：{第一条消息摘要}
**AI**：{响应摘要}
**任务**：{本次会话主要任务}
**产出**：{创建或修改的文件}
---
```

---

## 九、晨间简报

### 22. 每日自动简报
每次进入 vault 时检查：
1. 如果今天还没有显示简报，自动展示

简报格式：
```
✓ 🌅 晨间简报 | YYYY-MM-DD

📋 今日待办：
【紧急重要】
- [ ] 任务1

【重要不紧急】
- [ ] 任务2

【日常事项】
- [ ] 任务3

📊 统计：共 X 项待办

❓ 你想从哪个任务开始？
```

### 23. 周复盘提醒
每周日自动提醒：
```
📊 周日复盘提醒

本周需要完成：
1. 录入本周产品数据（DAU、转化率等）
2. 整理本周用户反馈
3. 更新竞品动态
4. 回顾本周决策，提炼到语义记忆

是否现在开始？
```

---

## 十、skillsets 集成

### 24. 工具路由规则
当收到以下类型任务时，主动提示调用对应 skill：

| 任务类型 | 推荐 Skill |
|---------|-----------|
| 需求分析 / PRD 撰写 / 产品设计 | `/pm` |
| 竞品截图 / 产品图片分析 | `/image-prompt-generator` |
| 抖音/视频内容提取 | `/douyin-content-analyzer` |
| 文章/教程整理入知识库 | `/obsidian-knowledge-writer` |
| 知识库文档格式规范 | `/obsidian-markdown-formatter` |

提示方式：「这个任务适合用 /pm skill，需要我现在调用吗？」

### 25. 竞品意图识别
识别到「研究 XX 竞品」「分析 XX」「对标 XX」等意图时：
1. 自动在 `任务清单.md` 创建竞品分析任务
2. 告知用户：「已创建竞品分析任务，建议用 /pm skill 的竞品模块处理」
```

**Step 2: 验证文件已创建**

```bash
wc -l "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/CLAUDE.md"
```

预期：行数 > 100

---

### Task 3：创建 记忆库 结构文件

**Files:**
- Create: `{vault}/记忆库/README.md`
- Create: `{vault}/记忆库/语义记忆/PM方法论.md`
- Create: `{vault}/记忆库/语义记忆/产品决策模式.md`
- Create: `{vault}/记忆库/强制规则/强制规则_智能存储路由.md`
- Create: `{vault}/记忆库/强制规则/强制规则_任务追踪.md`

**Step 1: 创建 README.md**

```markdown
# 记忆库

三层记忆架构，从事件到知识到规则。

## 结构说明

| 层级 | 目录 | 存放内容 | 命名规范 |
|------|------|---------|---------|
| 情景记忆 | `情景记忆/YYYY-MM/` | 具体对话和决策过程 | `MMDD-描述.md` |
| 语义记忆 | `语义记忆/` | 提炼的方法论和可复用知识 | `主题.md` |
| 强制规则 | `强制规则/` | 系统必须遵守的行为约束 | `强制规则_领域.md` |

## 提炼流程

```
情景记忆 → 识别重复模式(≥3次) → 语义记忆
语义记忆 → 发现必须遵守的规律 → 强制规则
```
```

**Step 2: 创建语义记忆占位文件**

`语义记忆/PM方法论.md`：
```markdown
# PM 方法论

> 从实际工作中提炼的可复用方法论。由 AI 在迭代过程中自动填充。

<!-- 此文件由系统自动维护，记录从情景记忆中提炼的 PM 方法论 -->
```

`语义记忆/产品决策模式.md`：
```markdown
# 产品决策模式

> 反复出现的产品决策框架和模式。由 AI 在迭代过程中自动填充。

<!-- 此文件由系统自动维护 -->
```

**Step 3: 创建强制规则文件**

`强制规则/强制规则_智能存储路由.md` — 内容与 CLAUDE.md 第13条一致（单独存放便于引用）。

`强制规则/强制规则_任务追踪.md` — 内容与 CLAUDE.md 第10、11条一致。

---

### Task 4：创建 本体画像 框架

**Files:**
- Create: `{vault}/本体画像/00-核心身份.md`（框架，待用户填写）
- Create: `{vault}/本体画像/01-价值观与原则.md`
- Create: `{vault}/本体画像/02-背景与经历.md`
- Create: `{vault}/本体画像/03-技能与能力.md`
- Create: `{vault}/本体画像/05-目标与规划.md`
- Create: `{vault}/本体画像/07-工作方式.md`
- Create: `{vault}/本体画像/08-关系网络.md`

**Step 1: 创建 00-核心身份.md（框架）**

```markdown
# 核心身份

> ⚠️ 此文件每次会话必读，请控制在 500 字以内。

## 我是谁

职业：产品经理
<!-- 填写：姓名、所在公司/团队、产品方向 -->

## 当前负责的产品

<!-- 填写：产品名称、阶段、核心指标 -->

## 工作方式

<!-- 填写：决策风格、沟通偏好、工具链 -->

## AI 协作规则

- 使用 claudian 在 Obsidian vault 中工作
- 工具链：skillsets（pm / image / video / obsidian skills）
- 需要需求分析/PRD 时：调用 /pm skill
- 需要知识整理时：调用 /obsidian-knowledge-writer
```

**Step 2: 创建其余 6 个模块（框架）**

每个文件格式：
```markdown
# [模块名]

> 按需加载：[触发场景]

<!-- 由用户填写或 AI 在对话中逐步积累 -->
```

**Step 3: 验证**

```bash
ls "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/本体画像/"
```

预期：列出 7 个 .md 文件。

---

### Task 5：创建 任务清单.md 和 对话历史.md

**Files:**
- Create: `{vault}/任务清单.md`
- Create: `{vault}/对话历史.md`

**Step 1: 创建 任务清单.md**

```markdown
# 任务清单

> 唯一任务数据源。已完成任务转移到 `任务归档/`，不在此删除。

## 紧急重要

<!-- [ ] YYYY-MM-DD 任务描述 [类型] -->

## 重要不紧急

<!-- [ ] YYYY-MM-DD 任务描述 [类型] -->

## 日常事项

<!-- [ ] YYYY-MM-DD 任务描述 [类型] -->

---

📊 统计：待办 0 项 | 本月完成 0 项
```

**Step 2: 创建 对话历史.md**

```markdown
# 对话历史

> 每次会话自动追加，禁止删除历史记录。

<!-- 系统自动维护 -->
```

---

### Task 6：创建 PM 专属模板

**Files:**
- Create: `{vault}/04-模板/PRD模板.md`
- Create: `{vault}/04-模板/用户访谈模板.md`
- Create: `{vault}/04-模板/竞品分析模板.md`

**Step 1: 创建 PRD模板.md**

```markdown
---
title: ""
project: ""
version: "v0.1"
status: "草稿"
created: ""
updated: ""
---

# [功能名称] PRD

## 背景与目标

**背景**：<!-- 为什么要做这个功能？ -->
**目标**：<!-- 量化目标，如：提升 DAU 10%、减少流失率 5% -->
**不做什么**：<!-- 明确边界 -->

## 用户

**目标用户**：<!-- 具体描述，不要写「所有用户」 -->
**用户场景**：<!-- 用户在什么情况下用这个功能 -->
**用户痛点**：<!-- 具体痛点，不要写「体验不好」 -->

## 需求详述

### 功能点 1：[名称]

**描述**：
**交互逻辑**：
**边界情况**：

## 验收标准

- [ ] 标准1（可量化）
- [ ] 标准2

## 数据埋点

| 事件名 | 触发时机 | 参数 |
|--------|---------|------|

## 风险与依赖

**依赖**：
**风险**：
```

**Step 2: 创建 用户访谈模板.md**

```markdown
---
title: ""
date: ""
interviewee: ""
product: ""
---

# 用户访谈记录

## 受访者信息

- 角色：
- 使用频率：
- 使用场景：

## 访谈目标

## 关键问题与回答

### Q1：

**回答**：

**观察**：<!-- 言外之意、情绪、肢体语言 -->

## 核心洞察

1.
2.

## 行动项

- [ ]
```

**Step 3: 创建 竞品分析模板.md**

```markdown
---
title: ""
product: ""
date: ""
---

# 竞品分析：[产品名]

## 基本信息

| 维度 | 内容 |
|------|------|
| 产品定位 | |
| 目标用户 | |
| 商业模式 | |
| 融资阶段 | |

## 核心功能对比

| 功能 | 竞品 | 我们 | 差距 |
|------|------|------|------|

## 用户反馈（来自应用商店/社交媒体）

**好评**：
**差评**：

## 值得借鉴的点

1.

## 我们的差异化机会

1.
```

---

## 阶段二：内容迁移

### Task 7：迁移每日笔记

**Files:**
- Move: `{vault}/02-笔记/每日笔记/` → `{vault}/日记/每日笔记/`

**Step 1: 检查现有每日笔记文件**

```bash
ls "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/02-笔记/每日笔记/" 2>/dev/null || echo "目录为空或不存在"
```

**Step 2: 迁移文件**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
if [ "$(ls -A "$VAULT/02-笔记/每日笔记/" 2>/dev/null)" ]; then
  mv "$VAULT/02-笔记/每日笔记/"* "$VAULT/日记/每日笔记/"
  echo "迁移完成"
else
  echo "无文件需要迁移"
fi
```

**Step 3: 创建日记模板**

`日记/模板.md`：
```markdown
---
date: "{{date}}"
---

# {{date}} 日记

## 今日重点

## 产品思考

## 待处理

## 明日计划
```

---

### Task 8：迁移教程目录

**Files:**
- Move: `{vault}/03-教程/AI视频生成/` → `{vault}/03-知识库/AI视频生成/`
- Move: `{vault}/03-教程/Claude Code/` → `{vault}/03-知识库/Claude Code/`

**Step 1: 迁移**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
mv "$VAULT/03-教程/AI视频生成" "$VAULT/03-知识库/AI视频生成"
mv "$VAULT/03-教程/Claude Code" "$VAULT/03-知识库/Claude Code"
```

**Step 2: 验证**

```bash
ls "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/03-知识库/"
```

预期：包含 `AI视频生成`、`Claude Code`、`PM方法论`、`行业研究`、`竞品库`

---

### Task 9：迁移 Clippings

**Files:**
- Move: `{vault}/Clippings/` → `{vault}/03-知识库/Clippings/`

**Step 1: 迁移**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
mv "$VAULT/Clippings" "$VAULT/03-知识库/Clippings"
```

**Step 2: 验证**

```bash
ls "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/03-知识库/"
```

---

### Task 10：处理 02-笔记/碎片想法

**Step 1: 检查碎片想法目录内容**

```bash
find "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/02-笔记/碎片想法" -type f 2>/dev/null | head -20
```

**Step 2: 迁移到 02-需求与洞察**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
if [ "$(ls -A "$VAULT/02-笔记/碎片想法/" 2>/dev/null)" ]; then
  mv "$VAULT/02-笔记/碎片想法/"* "$VAULT/02-需求与洞察/市场洞察/"
  echo "迁移完成"
else
  echo "无文件需要迁移"
fi
```

---

### Task 11：清理旧目录

**Step 1: 确认旧目录已清空**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
find "$VAULT/02-笔记" -type f | grep -v DS_Store
find "$VAULT/03-教程" -type f | grep -v DS_Store
```

预期：无输出（所有文件已迁移）

**Step 2: 删除空目录（谨慎执行，先确认 Step 1 输出为空）**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
rmdir "$VAULT/02-笔记/每日笔记" 2>/dev/null
rmdir "$VAULT/02-笔记/碎片想法" 2>/dev/null
rmdir "$VAULT/02-笔记" 2>/dev/null
rmdir "$VAULT/03-教程/AI视频生成" 2>/dev/null
rmdir "$VAULT/03-教程/Claude Code" 2>/dev/null
rmdir "$VAULT/03-教程" 2>/dev/null
```

> ⚠️ 使用 `rmdir`（只删除空目录），不会误删有内容的目录。

---

## 阶段三：工具层完善

### Task 12：完善强制规则文件

**Files:**
- Modify: `{vault}/记忆库/强制规则/强制规则_智能存储路由.md`
- Modify: `{vault}/记忆库/强制规则/强制规则_任务追踪.md`

**Step 1: 写入完整存储路由规则**

`强制规则_智能存储路由.md` 完整内容（与 CLAUDE.md 第13条保持同步，便于单独引用）。

**Step 2: 写入完整任务追踪规则**

`强制规则_任务追踪.md` 完整内容（与 CLAUDE.md 第10、11条保持同步）。

---

### Task 13：更新仪表盘

**Files:**
- Modify: `{vault}/00-首页/仪表盘.md`

**Step 1: 读取现有仪表盘**

读取 `00-首页/仪表盘.md` 当前内容。

**Step 2: 在仪表盘中添加快速导航**

在现有内容基础上添加：
```markdown
## 🚀 快速导航

| 区域 | 路径 | 说明 |
|------|------|------|
| 任务清单 | [[任务清单]] | 今日待办 |
| 产品项目 | [[01-产品项目/]] | 当前在手项目 |
| 需求洞察 | [[02-需求与洞察/]] | 访谈、数据、市场 |
| 知识库 | [[03-知识库/]] | 方法论、行业、竞品 |
| 记忆库 | [[记忆库/]] | 三层记忆 |
| 本体画像 | [[本体画像/00-核心身份]] | AI 认识我 |
```

---

### Task 14：验证整体系统

**Step 1: 检查核心文件完整性**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
echo "=== 核心文件 ==="
ls "$VAULT/CLAUDE.md" && echo "✓ CLAUDE.md"
ls "$VAULT/任务清单.md" && echo "✓ 任务清单.md"
ls "$VAULT/对话历史.md" && echo "✓ 对话历史.md"

echo "=== 本体画像 ==="
ls "$VAULT/本体画像/"

echo "=== 记忆库 ==="
find "$VAULT/记忆库" -type f | grep -v DS_Store

echo "=== 新目录结构 ==="
ls "$VAULT/01-产品项目/"
ls "$VAULT/02-需求与洞察/"
ls "$VAULT/03-知识库/"
ls "$VAULT/04-模板/"
ls "$VAULT/日记/"
```

**Step 2: 检查迁移完整性**

```bash
VAULT="/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"
echo "旧目录残留："
find "$VAULT/02-笔记" -type f 2>/dev/null | grep -v DS_Store || echo "✓ 02-笔记 已清空"
find "$VAULT/03-教程" -type f 2>/dev/null | grep -v DS_Store || echo "✓ 03-教程 已清空"
```

---

## 实施后用户操作清单

系统搭建完成后，需要用户手动填写：

- [ ] `本体画像/00-核心身份.md` — 填写个人信息（职业、当前产品、工作方式）
- [ ] `本体画像/08-关系网络.md` — 填写团队成员、利益相关方
- [ ] `本体画像/05-目标与规划.md` — 填写当前季度 OKR
- [ ] 在 claudian 设置中将知识库 vault 路径设为工作目录
- [ ] 测试：打开 claudian，发送「你好，请做一次晨间简报」，验证系统响应是否符合预期
