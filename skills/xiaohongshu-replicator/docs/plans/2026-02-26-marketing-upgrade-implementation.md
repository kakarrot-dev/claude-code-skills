# xiaohongshu-replicator 营销力升级实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 在保持灵感图定位的前提下，为 xiaohongshu-replicator 的 5 个子 skill 注入营销能力——钩子系统、多构图、新封面、转化链路、避坑检查。

**Architecture:** 模块增强法，逐个升级 plan/copy/generate/cover/review 子 skill 的 SKILL.md 指令文件，cover 子 skill 额外需要修改 Python 脚本新增 vote 和 before-after 两种封面布局。

**Tech Stack:** Markdown (SKILL.md 指令文件)、Python + Pillow (generate_cover.py)、pytest (测试)

**设计文档：** `docs/plans/2026-02-26-marketing-upgrade-design.md`

---

## Task 1: plan skill — 新增营销策略映射步骤

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/plan/SKILL.md:21-57` (在 Step 0 之后插入 Step 0.5)
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/plan/SKILL.md:188-260` (输出格式新增营销策略指令板块)

**Step 1: 在 Step 0 和 Step 1 之间插入 Step 0.5「营销策略映射」**

在 `plan/SKILL.md` 的 `### Step 0：已发布设计指纹扫描` 章节结束后（第 57 行 `6. **空间布局**` 之后），插入新章节：

```markdown
### Step 0.5：营销策略映射

**目的：** 根据内容角色 + 目标人群，映射本次笔记的文案策略、构图策略和封面策略，写入 plan.md 供下游 copy/generate/cover 消费。

**映射表：**

| 内容角色 | 推荐钩子类型 | 推荐内容结构 | 推荐构图分配（6 张） | 封面类型 |
|---|---|---|---|---|
| 风格合集 | 身份标签 + 场景代入 | 场景展示型 | 3 front-wide + 2 overhead-45 + 1 diagonal | grid / vote |
| 预算分级 | 损失厌恶 + 避坑警示 | 误区方案型 | 2 front-wide(低) + 2 front-wide(高) + 2 overhead-45 | compare |
| 氛围沉浸 | 情绪金句 + 年龄自嘲 | 情绪沉浸型 | 2 front-wide + 2 diagonal + 1 overhead-45 + 1 doorframe | single / before-after |
| 单品种草 | 热点借势 + 选择困难 | 痛点解决型 | 3 front-wide + 2 overhead-45 + 1 diagonal | single / before-after |

**情绪触发映射：**

| 目标人群 | 核心情绪触发 | 适合钩子类型 |
|---|---|---|
| 程序员 | 风格焦虑→风格自信 / 效率提升 | 身份标签 + 损失厌恶 |
| 游戏玩家 | 装备满配→空间满配 / 社交展示 | 热点借势 + 场景代入 |
| 设计师 | 审美自我表达 / 专业空间 | 情绪金句 + 身份标签 |
| 大学生 | 性价比焦虑→超值方案 | 损失厌恶 + 避坑警示 |

**执行：** 根据用户输入的「内容角色」和「目标人群」，从映射表中查找对应行，填写到 plan.md 输出的「营销策略指令」板块。
```

**Step 2: 在输出格式中新增「营销策略指令」板块**

在 `plan/SKILL.md` 输出格式模板中，`## 内容角色` 之后插入：

```markdown
## 营销策略指令
- **钩子类型**：[从映射表查得，如：身份标签 + 场景代入]
- **内容结构**：[从映射表查得，如：场景展示型]
- **构图分配**：
  - image_1: [构图模式ID，如 front-wide]
  - image_2: [如 overhead-45]
  - image_3: [如 front-wide]
  - image_4: [如 diagonal]
  - image_5: [如 front-wide]
  - image_6: [如 overhead-45]
- **封面类型**：[从映射表查得，如 grid]
- **情绪触发**：[从情绪映射表查得，如：风格焦虑→风格自信]
```

**Step 3: 更新 Step 2「匹配设计模式」的构图分配段落**

将 Step 2 中的构图分配逻辑（第 91-94 行）改为：

```markdown
**构图分配：**
- 读取 Step 0.5 的「构图分配」指令，为每张图分配对应的构图模式 ID
- 构图模式 ID 映射到 generate skill 的构图模式库（front-wide / overhead-45 / diagonal / doorframe / split-ab）
- 封面图（图 1）优先 front-wide 或 overhead-45
- 6 张图至少使用 2 种不同构图模式
```

**Step 4: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add plan/SKILL.md
git commit -m "feat(plan): add Step 0.5 marketing strategy mapping"
```

---

## Task 2: copy skill — 升级标题钩子系统

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/copy/SKILL.md:22-47` (替换标题公式章节)

**Step 1: 替换「标题公式」章节**

将 copy/SKILL.md 第 22-47 行（从 `## 标题公式` 到 `- 单品种草 → 人群型或种草型`）替换为：

```markdown
## 标题钩子系统

**硬性约束：标题总长度 ≤ 20 个字符（含标点和 emoji），超过必须精简。**

### 7 类心理钩子

copy 根据 plan.md 中「营销策略指令 → 钩子类型」选择对应的钩子公式生成标题。

#### 1. 身份标签钩（精准截流）
**公式：** `{人群}桌搭｜{观点冲突}`
**示例：**
- 程序员桌搭｜审美比设备重要100倍
- 设计师桌搭｜舒服比好看重要

#### 2. 损失厌恶钩（焦虑触发）
**公式：** `桌搭别乱{动作}❗️{解决方案}`
**示例：**
- 桌搭设备别乱买❗️先看这6种搭配
- 桌搭别瞎折腾❗️这些坑我帮你避了

#### 3. 场景代入钩（情绪共鸣）
**公式：** `{具体场景}，谁懂{情绪}`
**示例：**
- 新桌面布置好的那一刻，谁懂这种满足感
- 下班后坐在自己桌前，谁懂这种治愈

#### 4. 情绪金句钩（身份投射）
**公式：** `{年龄}，{人生困境}，但{桌面确定性}`
**示例：**
- 28岁，人生还在漂泊，但桌面先靠岸了
- 生活可能一团乱，但桌面可以先整齐

#### 5. 热点借势钩（好奇心）
**公式：** `{热点场景}的{空间}`
**示例：**
- 被同事问了800遍的桌面是怎么搭的
- 被亲戚家小孩盯上的电竞房

#### 6. 避坑警示钩（信任建立）
**公式：** `{品类}别瞎折腾❗️{经验背书}`
**示例：**
- 桌搭设计别瞎折腾❗️这些坑我帮你踩过了
- 花了5万才明白，桌搭最重要的不是设备

#### 7. 选择困难钩（互动促活）
**公式：** `{方案A}vs{方案B}，你更pick哪个`
**示例：**
- 电竞风vs极简风，你更pick哪种桌搭
- 日光版vs夜景版，你更pick哪个氛围

### 钩子选择逻辑

读取 plan.md「营销策略指令 → 钩子类型」，从推荐的钩子类型中选取最佳公式。

**默认映射：**
- 风格合集 → 身份标签钩 或 场景代入钩
- 预算分级 → 损失厌恶钩 或 避坑警示钩
- 氛围沉浸 → 情绪金句钩 或 场景代入钩
- 单品种草 → 热点借势钩 或 选择困难钩

**选择原则：**
1. 优先使用 plan 推荐的钩子类型
2. 同一账号连续 3 篇不重复使用相同钩子类型（参考已发布设计指纹）
3. 标题必须 ≤ 20 字符，超长时优先裁剪修饰词而非核心信息
```

**Step 2: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add copy/SKILL.md
git commit -m "feat(copy): upgrade title hook system from 4 to 7 types"
```

---

## Task 3: copy skill — 新增多结构模板

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/copy/SKILL.md:48-84` (替换正文结构章节)

**Step 1: 替换「正文结构」章节**

将 copy/SKILL.md 第 48-84 行（从 `## 正文结构` 到 `- "关注我，持续更新桌搭灵感"` 之后）替换为：

```markdown
## 正文结构

**硬性约束：正文总长度 ≤ 1000 字符（含标点和 emoji，不含话题标签），超过必须精简。**

copy 根据 plan.md 中「营销策略指令 → 内容结构」选择对应的正文框架。

### 结构 A：场景展示型（默认，适用风格合集）

| 段落 | 功能 | 示例 |
|------|------|------|
| 开头钩子（1句） | 引发共鸣或好奇 | "刷了100个桌搭，整理出这6种最火的风格" |
| 风格介绍（1-2句） | 核心特点+适合人群 | "暗黑工业风，用金属+混凝土打造硬核氛围" |
| 产品推荐 | 每张图 2-3 个产品 | `[图N] 品牌 型号 ｜ ¥价格 ｜ 推荐理由` |
| CTA | 收藏+评论+关注 | "喜欢哪种风格？评论区告诉我 👇" |

### 结构 B：误区方案型（适用预算分级）

| 段落 | 功能 | 示例 |
|------|------|------|
| 常见误区（1-2句） | 指出错误认知，触发损失厌恶 | "桌搭不是设备越贵越好看，90%的人都踩了这个坑" |
| 正确方法（1句） | 给出方法论 | "预算分配比产品选择更重要，先定灯光再选设备" |
| 方案对比 | 按预算分组推荐产品 | `💰方案A｜¥5000入门版` / `💰💰方案B｜¥30000旗舰版` |
| 清单收尾 | 引导评论区看详细清单 | "完整清单见评论区👇 收藏备用别踩坑" |

### 结构 C：情绪沉浸型（适用氛围沉浸）

| 段落 | 功能 | 示例 |
|------|------|------|
| 情绪金句（1句） | 用文学化表达建立氛围 | "生活可能一团乱，但至少桌面可以整整齐齐" |
| 场景描写（2-3句） | 具体感官描述 | "下班后打开氛围灯，暖黄色洒在桌面上..." |
| 细节聚焦 | 挑 2-3 个核心物件种草 | `[图N] 品牌 型号 ｜ ¥价格 ｜ 推荐理由` |
| 氛围收尾 | 轻柔CTA | "截图你最喜欢的那张氛围 📌" |

### 结构 D：痛点解决型（适用单品种草）

| 段落 | 功能 | 示例 |
|------|------|------|
| 痛点放大（1句） | 精准描述用户困扰 | "买了10件设备摆出来像电子垃圾？问题出在这" |
| 产品亮点（1-2句） | 核心产品+解决痛点 | "这款显示器支架直接解决桌面80%的混乱" |
| 使用场景（2-3句） | 多场景展示 | "白天办公模式/晚上游戏模式，一个桌面两种状态" |
| 互动CTA | 引导讨论 | "你的桌面最大的问题是什么？评论区聊聊 👇" |

### 结构选择逻辑

1. 读取 plan.md「营销策略指令 → 内容结构」
2. 选择对应的结构模板
3. 所有结构共享「产品推荐」格式：`[图N] 品牌 型号 ｜ ¥价格 ｜ 推荐理由`
4. 所有结构共享「禁止事项」和「字数硬性约束」
```

**Step 2: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add copy/SKILL.md
git commit -m "feat(copy): add 4 content structure templates"
```

---

## Task 4: copy skill — 新增评论区运营 + 私信话术

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/copy/SKILL.md` (在「输出」章节之前插入两个新板块；更新输出格式)

**Step 1: 在 `## 输出` 之前插入「评论区运营方案」和「私信话术」**

在 copy/SKILL.md 的 `## 输出` 之前（第 215 行），插入：

```markdown
## 评论区运营方案

除产品清单评论外，note.md 还需输出评论区运营方案，用于发布后的互动引导。

### 置顶评论（1 条，发布后手动置顶）

根据内容角色定制：

| 内容角色 | 置顶评论模板 |
|---|---|
| 风格合集 | "想看更多{风格}灵感的扣【想看】，想知道设备清单的扣【清单】🔍" |
| 预算分级 | "完整方案对比清单在评论区👆 想知道适合你预算的方案扣【预算】" |
| 氛围沉浸 | "截图你最喜欢的那张氛围发评论区，看看大家pick哪个 📸" |
| 单品种草 | "用过这款的来说说体验 👇 还没入手的扣【种草】我帮你看看值不值" |

### 互动话题（2-3 条，前 3 条评论发布）

从以下话题池中选择与内容最匹配的 2-3 条：

- "你的桌面现在是什么风格？"
- "这6种里你最pick哪个？截图告诉我"
- "你的桌面最大的问题是什么？"
- "设备党还是氛围党？"
- "日光版和夜景版你更喜欢哪个？"

### 高频回复模板（3-5 条）

| 用户问题 | 回复模板 |
|---|---|
| 问清单/链接 | "清单在评论区第X条👆 {具体产品}的链接我放置顶了" |
| 问价格 | "配置表里都有标注参考价，还有平替方案可以参考" |
| 求同款 | "具体哪个设备？告诉我你的预算，帮你推荐最适合的" |
| 问是否AI | "是的，这是AI辅助生成的灵感参考图，产品都是真实可购买的哦" |
| 求定制 | "私信告诉我你的预算和喜欢的风格，帮你出个搭配方案" |

## 私信话术

### 自动回复（设置为小红书自动回复）

```
Hi～感谢关注！
回复【清单】获取本期完整设备清单
回复【灵感】看更多同风格桌搭方案
回复【预算】获取不同价位搭配建议
```

### 深度咨询引导

当用户发送具体问题或照片时：

```
"你目前桌面是什么状态？可以发张照片给我看看～
根据你的预算和风格偏好，帮你出个搭配参考方案"
```

**定位注意：** 话术风格为「灵感分享者 / 搭配达人」，不是「设计服务销售」。禁止出现「服务报价」「签约」「设计费」等销售用语。
```

**Step 2: 更新「输出」章节，新增评论区运营和私信话术板块**

将 `## 输出` 章节（原第 215-223 行）替换为：

```markdown
## 输出

保存为 `note.md`，包含：
1. 标题（使用钩子系统生成）
2. 正文（使用匹配的内容结构模板），≤ 1000 字符
3. 话题标签（三层）
4. `---` 分隔线
5. 评论区内容：产品清单按条拆分，每条以 `## 评论 N/M` 为标题，每条 ≤ 300 字符
6. `---` 分隔线
7. `## 评论区运营方案`：置顶评论 + 互动话题 + 高频回复模板
8. `---` 分隔线
9. `## 私信话术`：自动回复 + 深度咨询引导
```

**Step 3: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add copy/SKILL.md
git commit -m "feat(copy): add comment section strategy and DM templates"
```

---

## Task 5: generate skill — 解锁多构图模式

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/generate/SKILL.md:26` (更新全景视角约束)
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/generate/SKILL.md:82-96` (重构模块 1)
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/generate/SKILL.md:137-157` (更新模块 3 和图组编排)

**Step 1: 更新核心规则中的全景视角约束**

将第 26 行：
```
- **全景视角约束**：所有图必须为正面广角全景（24mm），展示完整空间从墙到墙，禁止角落特写或局部裁切
```
替换为：
```
- **构图模式约束**：每张图的构图模式由 plan 的「构图分配」指定（front-wide / overhead-45 / diagonal / doorframe / split-ab），默认 front-wide。6 张图至少使用 2 种不同构图模式
```

**Step 2: 在「构图完整性规则」之前插入「构图模式库」章节**

在 `## 构图完整性规则（严格执行）` 之前插入：

```markdown
## 构图模式库

每张图的构图模式由 plan 的「营销策略指令 → 构图分配」指定。generate 按指定的模式 ID 选择对应的提示词指令。

### front-wide（正面广角全景，默认）

```
Full room panoramic view, shot from front center showing the entire space from wall to wall.
Wide-angle 24-35mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
Camera position elevated at 140-160cm height, front-facing with 15-25 degree downward angle, horizontal deviation less than 20 degrees from center.
```

**约束：** 严格全景，所有物件完整入画。

### overhead-45（俯拍 45°）

```
45-degree overhead angle looking down at desk surface and surrounding space.
Medium-wide lens 35-50mm, deep depth of field f/5.6.
Camera position elevated at 180-200cm height, angled 40-50 degrees downward from horizontal.
Desk surface layout clearly visible, wall decorations partially visible in upper portion.
Warm ambient lighting emphasizing desk surface textures and object details.
```

**约束：** 桌面主体完整，允许墙面上方超出画幅。

### diagonal（对角线构图）

```
Diagonal composition from room corner, creating dynamic perspective lines converging toward desk area.
Wide-angle 24-35mm lens, selective depth of field f/2.8-4.0 with desk area in sharp focus.
Camera position at 130-150cm height, 30-45 degree angle from desk front-center.
Cold-warm color contrast between foreground shadows and background warm lighting.
```

**约束：** 桌面核心区（显示器+桌面设备）必须完整，允许前景有虚化的环境元素（植物/书架边缘）。

### doorframe（门框窥探）

```
Shot through doorframe or architectural opening, room interior with desk setup visible beyond the threshold.
Doorframe/archway edges visible on left and right sides of image creating natural vignette frame.
Medium lens 35-50mm, deep depth of field f/5.6.
Voyeuristic framing creating sense of discovering a private space.
Warm interior light contrasting with darker doorframe foreground.
```

**约束：** 桌面主体必须完整可见，门框/建筑结构可裁切画面边缘。

### split-ab（A/B 分屏对比）

```
Split-screen comparison layout. Top half and bottom half show two different desk setup designs in the same room structure.
Clear horizontal dividing line at image center.
Both halves use matching camera angle (front-wide 24mm) for fair comparison.
Top half: [方案A描述]. Bottom half: [方案B描述].
```

**约束：** 每个半区独立遵守 front-wide 的全景约束。仅在「选择困难钩」标题配合使用。

### 构图约束总则

- **全局约束**（所有模式共享）：`All objects fully visible within frame, 5% safety margin from all edges`（桌面核心区）
- `front-wide` / `overhead-45`：严格全景，所有物件完整入画
- `diagonal` / `doorframe`：桌面核心区完整，允许环境边缘元素裁切
- `split-ab`：两个半区各自独立约束
- **6 张图至少 2 种不同构图**（由 plan 保证）
```

**Step 3: 重构模块 1 为动态构图**

将模块 1（第 84-96 行）替换为：

```markdown
### 模块 1: 格式 + 风格定位 + 构图模式

**模块 1a：通用约束（每条提示词固定前缀）：**

```
VERTICAL PORTRAIT, 1080x1440 pixels, 3:4 aspect ratio.
Editorial desk setup photography, [风格名] aesthetic.
All objects fully visible within frame, no objects cropped by image edges, 5% safety margin from all edges.
Dual monitors must be identical model with matching thin bezels, same bezel color. A visible computer host (Mac mini, MacBook on stand, or PC tower) must be present.
```

**模块 1b：构图模式指令（从构图模式库动态切换）：**

读取 plan.md 中该图的构图模式 ID，从「构图模式库」中复制对应的提示词段落。

示例（front-wide）：
```
Full room panoramic view, shot from front center showing the entire space from wall to wall.
Wide-angle 24-35mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
Camera position elevated at 140-160cm height, front-facing with 15-25 degree downward angle, horizontal deviation less than 20 degrees from center. Slight overhead perspective showing desk surface layout clearly while maintaining full room context.
```
```

**Step 4: 更新模块 3 差异化变量**

将模块 3（第 137-144 行）替换为：

```markdown
### 模块 3: 差异化变量

每张图不同的部分（从 plan 的执行指令包中读取差异化变量）：

- **构图模式**：由 plan 指定（front-wide / overhead-45 / diagonal / doorframe / split-ab）
- **焦点产品**：不同物件作为画面重心
- **色调微调**：同风格下的冷暖变体
- **光线变化**：日光 / 暖光夜景 / RGB氛围光
```

**Step 5: 更新图组编排参考表**

将图组编排参考表（第 146-157 行）替换为：

```markdown
## 图组编排参考

| 位置 | 作用 | 推荐构图 |
|------|------|---------|
| 图1（封面） | 信息流截流 | front-wide 或 overhead-45（信息密度最大化） |
| 图2 | 氛围变体 | front-wide（夜景灯光） |
| 图3 | 多样化 | overhead-45 或 diagonal（与图1不同） |
| 图4 | 色调/风格变体 | front-wide |
| 图5 | 深入展示 | diagonal 或 doorframe（代入感） |
| 图6 | 视觉收尾 | front-wide 或 overhead-45（最大冲击） |

> **约束**：6 张图至少使用 2 种不同构图模式。所有构图必须展示完整桌面核心区。
```

**Step 6: 更新禁止元素列表**

将模块 2 的禁止元素（第 107 行）更新，移除对侧面/角落的全面禁止，改为按构图模式条件禁止：

```markdown
6. **禁止元素** → 从食谱的禁止列表转为 negative prompt：
   - 所有模式共用：`no objects cropped by image edges, no mismatched monitor bezels, no thick bezels, no missing computer host`
   - front-wide / overhead-45 额外：`no cropped corner view, no close-up, no side angle, no L-shaped desk corner`
   - diagonal / doorframe：`no close-up, no desk surface only`（允许环境边缘裁切）
```

**Step 7: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add generate/SKILL.md
git commit -m "feat(generate): unlock 5 composition modes with dynamic switching"
```

---

## Task 6: cover skill — SKILL.md 新增 vote + before-after 类型

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover/SKILL.md:26-34` (扩展封面类型表)
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover/SKILL.md` (新增布局模板和调用方式)

**Step 1: 扩展封面类型表**

将第 26-34 行的封面类型表替换为：

```markdown
| 内容角色 | 封面类型 | 说明 | `--style` |
|---------|---------|------|-----------|
| 风格合集 | **拼图网格 + 标题** | 多张配图缩略图组成网格背景 | `grid` |
| 风格合集(互动) | **A/B 投票 + 标题** | 上下分屏对比，引发投票互动 | `vote` |
| 预算分级 | **对比型 + 标题** | 左右分屏预算对比 | `compare` |
| 氛围沉浸 | **单图暗化 + 标题** | 封面图加暗遮罩后叠加文字 | `single` |
| 氛围沉浸(对比) | **前后对比 + 标题** | 夜景→日光模拟改造前后效果 | `before-after` |
| 单品种草 | **单图暗化 + 标题** | 产品图加暗遮罩后叠加文字 | `single` |
| 单品种草(对比) | **前后对比 + 标题** | 夜景→日光模拟改造前后效果 | `before-after` |
```

**Step 2: 新增布局模板 D 和 E**

在模板 C 之后插入：

```markdown
**模板 D：A/B 投票型（风格合集互动变体）**

**触发条件：** plan.md 营销策略指令中封面类型 = vote

**布局：** 上下各 50%，中间 VS 分割带，底部叠加标题

```
┌──────────────────────┐
│                      │
│   ████████████████   │ ← 上半区：方案A图片（50%高度）
│   █  方案A 图片  █   │
│   ████████████████   │
│ ┌──────────────────┐ │
│ │ [A标签] VS [B标签]│ │ ← 80px 分割带（半透明黑底+白色VS）
│ └──────────────────┘ │
│   ████████████████   │ ← 下半区：方案B图片（50%高度）
│   █  方案B 图片  █   │
│   ████████████████   │
│                      │
│   ┌──────────────┐   │
│   │  【主标题】   │   │ ← 叠加在下半区底部
│   └──────────────┘   │
│      (底部留白)       │
└──────────────────────┘
```

**图片选择规则：**
- 从 6 张推荐图中选视觉差异最大的 2 张
- A/B 标签从 plan 的风格变体名称提取（如「极简风」vs「赛博风」）

**调用方式：**
```bash
python generate_cover.py \
  --images [方案A图] [方案B图] \
  --title "主标题" --subtitle "副标题" \
  --tags "标签1" "标签2" \
  --style vote \
  --budget-labels "极简风" "赛博风" \
  --scheme dark \
  --output cover_v1.png
```

**模板 E：前后对比型**

**触发条件：** plan.md 营销策略指令中封面类型 = before-after

**布局：** 左 40% BEFORE + 右 60% AFTER + 底部标题

```
┌──────────────────────┐
│ ┌────────┬──────────┐ │
│ │        │          │ │
│ │ BEFORE │  AFTER   │ │ ← 左40%降饱和 / 右60%全彩
│ │(night) │ (light)  │ │
│ │ [灰度] │  [全彩]  │ │
│ │   →    │          │ │ ← 中间白色箭头
│ │        │          │ │
│ └────────┴──────────┘ │
│                      │
│   ┌──────────────┐   │
│   │  【主标题】   │   │
│   └──────────────┘   │
│      [副标题]        │
│      (底部留白)       │
└──────────────────────┘
```

**图片选择规则：**
- 左侧（BEFORE）：使用同一场景的 night 版图片 + 降饱和滤镜（Color 0.3）
- 右侧（AFTER）：使用同一场景的 light 版图片（全彩）
- 选择配对一致性最高的一对

**调用方式：**
```bash
python generate_cover.py \
  --images [night版图路径] [light版图路径] \
  --title "主标题" --subtitle "副标题" \
  --tags "标签1" "标签2" \
  --style before-after \
  --scheme dark \
  --output cover_v1.png
```
```

**Step 3: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add cover/SKILL.md
git commit -m "feat(cover): add vote and before-after cover type specs"
```

---

## Task 7: cover 脚本 — TDD 实现 vote 封面

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover/test_generate_cover.py`
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover/generate_cover.py`

**Step 1: 写 vote 封面的失败测试**

在 `test_generate_cover.py` 末尾追加：

```python
class TestMakeVoteBackground:
    def test_returns_correct_dimensions(self, sample_images):
        from generate_cover import make_vote_background
        bg = make_vote_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.size == (WIDTH, HEIGHT)

    def test_returns_rgba_image(self, sample_images):
        from generate_cover import make_vote_background
        bg = make_vote_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.mode == "RGBA"

    def test_with_labels(self, sample_images):
        from generate_cover import make_vote_background
        bg = make_vote_background(
            sample_images[0], sample_images[1], (0, 0, 0, 140),
            top_label="极简风", bottom_label="赛博风",
        )
        assert bg.size == (WIDTH, HEIGHT)


class TestGenerateCoverVoteMode:
    def test_vote_style_creates_file(self, sample_images, tmp_path):
        output = str(tmp_path / "cover_vote.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试标题",
            subtitle="副标题",
            tags=["标签1"],
            style="vote",
            scheme_name="dark",
            output_path=output,
            budget_labels=["极简风", "赛博风"],
        )
        assert os.path.exists(output)
        img = Image.open(output)
        assert img.size == (WIDTH, HEIGHT)

    def test_vote_style_no_labels(self, sample_images, tmp_path):
        output = str(tmp_path / "cover_vote.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试",
            subtitle="",
            tags=[],
            style="vote",
            scheme_name="warm",
            output_path=output,
        )
        assert os.path.exists(output)
```

**Step 2: 运行测试验证失败**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover
python -m pytest test_generate_cover.py::TestMakeVoteBackground -v
```

Expected: FAIL with `ImportError: cannot import name 'make_vote_background'`

**Step 3: 实现 make_vote_background 函数**

在 `generate_cover.py` 的 `make_compare_background` 函数之后插入：

```python
def make_vote_background(
    top_path: str,
    bottom_path: str,
    overlay_rgba: tuple,
    top_label: str = "",
    bottom_label: str = "",
) -> Image.Image:
    """上下分屏 A/B 投票背景"""
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    half_h = HEIGHT // 2
    divider_h = 80  # VS 分割带高度

    # 上半区
    for i, (path, area_h, y_offset) in enumerate([
        (top_path, half_h - divider_h // 2, 0),
        (bottom_path, half_h - divider_h // 2, half_h + divider_h // 2),
    ]):
        img = Image.open(path).convert("RGBA")
        ratio = max(WIDTH / img.width, area_h / img.height)
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
        left_crop = (img.width - WIDTH) // 2
        top_crop = (img.height - area_h) // 2
        img = img.crop((left_crop, top_crop, left_crop + WIDTH, top_crop + area_h))
        bg.paste(img, (0, y_offset))

    # VS 分割带
    divider = Image.new("RGBA", (WIDTH, divider_h), (0, 0, 0, 180))
    bg.paste(divider, (0, half_h - divider_h // 2), divider)
    draw = ImageDraw.Draw(bg)
    font_vs = load_font(FONT_TITLE, 48)
    vs_y = half_h
    draw.text((WIDTH // 2, vs_y), "VS", font=font_vs, fill=(255, 255, 255), anchor="mm")

    # 方案标签
    if top_label or bottom_label:
        font_label = load_font(FONT_BODY, 36)
        if top_label:
            draw_tag_pill(draw, (WIDTH // 4, vs_y), top_label, font_label, "#FFFFFF", "#1A1A1A")
        if bottom_label:
            draw_tag_pill(draw, (WIDTH * 3 // 4, vs_y), bottom_label, font_label, "#FFFFFF", "#1A1A1A")

    # 整体暗化遮罩
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), overlay_rgba)
    bg = Image.alpha_composite(bg, overlay)
    return bg
```

**Step 4: 更新 generate_cover 函数和 argparse 以支持 vote**

在 `generate_cover` 函数中，背景选择逻辑之前添加 vote 分支：

```python
    # 1. 背景
    if style == "vote" and len(image_paths) >= 2:
        top_label = budget_labels[0] if budget_labels and len(budget_labels) > 0 else ""
        bottom_label = budget_labels[1] if budget_labels and len(budget_labels) > 1 else ""
        bg = make_vote_background(image_paths[0], image_paths[1], scheme["overlay"], top_label, bottom_label)
    elif style == "compare" and len(image_paths) >= 2:
        ...
```

更新 argparse `--style` choices：

```python
    parser.add_argument("--style", choices=["grid", "single", "compare", "vote", "before-after"], default="grid")
```

**Step 5: 运行测试验证通过**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover
python -m pytest test_generate_cover.py::TestMakeVoteBackground test_generate_cover.py::TestGenerateCoverVoteMode -v
```

Expected: All PASS

**Step 6: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add cover/generate_cover.py cover/test_generate_cover.py
git commit -m "feat(cover): implement vote cover layout with TDD"
```

---

## Task 8: cover 脚本 — TDD 实现 before-after 封面

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover/test_generate_cover.py`
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover/generate_cover.py`

**Step 1: 写 before-after 封面的失败测试**

在 `test_generate_cover.py` 末尾追加：

```python
class TestMakeBeforeAfterBackground:
    def test_returns_correct_dimensions(self, sample_images):
        from generate_cover import make_before_after_background
        bg = make_before_after_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.size == (WIDTH, HEIGHT)

    def test_returns_rgba_image(self, sample_images):
        from generate_cover import make_before_after_background
        bg = make_before_after_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.mode == "RGBA"

    def test_left_side_is_desaturated(self, sample_images):
        """BEFORE 侧（左40%）应该被降饱和"""
        from generate_cover import make_before_after_background
        bg = make_before_after_background(sample_images[0], sample_images[1], (0, 0, 0, 0))
        # 左侧应该接近灰度（R≈G≈B），采样左侧中心像素
        left_x = int(WIDTH * 0.2)
        center_y = HEIGHT // 2
        r, g, b, a = bg.getpixel((left_x, center_y))
        # 降饱和后 RGB 差距应该较小（原图是纯红色 sample_images[0]="red"）
        max_diff = max(r, g, b) - min(r, g, b)
        assert max_diff < 100  # 降饱和后色差显著缩小


class TestGenerateCoverBeforeAfterMode:
    def test_before_after_creates_file(self, sample_images, tmp_path):
        output = str(tmp_path / "cover_ba.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="改造前后",
            subtitle="同一空间的昼夜变化",
            tags=["对比"],
            style="before-after",
            scheme_name="dark",
            output_path=output,
        )
        assert os.path.exists(output)
        img = Image.open(output)
        assert img.size == (WIDTH, HEIGHT)
```

**Step 2: 运行测试验证失败**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover
python -m pytest test_generate_cover.py::TestMakeBeforeAfterBackground -v
```

Expected: FAIL with `ImportError: cannot import name 'make_before_after_background'`

**Step 3: 实现 make_before_after_background 函数**

在 `generate_cover.py` 的 `make_vote_background` 函数之后插入：

```python
def make_before_after_background(
    before_path: str,
    after_path: str,
    overlay_rgba: tuple,
) -> Image.Image:
    """左右分屏前后对比背景：左40% BEFORE（降饱和）+ 右60% AFTER（全彩）"""
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    left_w = int(WIDTH * 0.4)
    right_w = WIDTH - left_w
    # 图片区域占画面上部 75%
    img_area_h = int(HEIGHT * 0.75)

    # BEFORE（左侧，降饱和）
    img_before = Image.open(before_path).convert("RGBA")
    ratio = max(left_w / img_before.width, img_area_h / img_before.height)
    img_before = img_before.resize(
        (int(img_before.width * ratio), int(img_before.height * ratio)), Image.LANCZOS
    )
    crop_left = (img_before.width - left_w) // 2
    crop_top = (img_before.height - img_area_h) // 2
    img_before = img_before.crop((crop_left, crop_top, crop_left + left_w, crop_top + img_area_h))
    # 降饱和
    from PIL import ImageEnhance
    img_before_rgb = img_before.convert("RGB")
    enhancer = ImageEnhance.Color(img_before_rgb)
    img_before_desat = enhancer.enhance(0.3).convert("RGBA")
    bg.paste(img_before_desat, (0, 0))

    # AFTER（右侧，全彩）
    img_after = Image.open(after_path).convert("RGBA")
    ratio = max(right_w / img_after.width, img_area_h / img_after.height)
    img_after = img_after.resize(
        (int(img_after.width * ratio), int(img_after.height * ratio)), Image.LANCZOS
    )
    crop_left = (img_after.width - right_w) // 2
    crop_top = (img_after.height - img_area_h) // 2
    img_after = img_after.crop((crop_left, crop_top, crop_left + right_w, crop_top + img_area_h))
    bg.paste(img_after, (left_w, 0))

    # 中间箭头
    draw = ImageDraw.Draw(bg)
    arrow_x = left_w
    arrow_y = img_area_h // 2
    font_arrow = load_font(FONT_TITLE, 64)
    # 白色圆形背景
    circle_r = 40
    draw.ellipse(
        [arrow_x - circle_r, arrow_y - circle_r, arrow_x + circle_r, arrow_y + circle_r],
        fill=(255, 255, 255, 220),
    )
    draw.text((arrow_x, arrow_y), "→", font=font_arrow, fill=(0, 0, 0), anchor="mm")

    # BEFORE / AFTER 标签
    font_label = load_font(FONT_BODY, 32)
    label_y = img_area_h - 50
    draw_tag_pill(draw, (left_w // 2, label_y), "BEFORE", font_label, "#666666", "#FFFFFF")
    draw_tag_pill(draw, (left_w + right_w // 2, label_y), "AFTER", font_label, "#4CAF50", "#FFFFFF")

    # 下半部分暗化
    overlay = Image.new("RGBA", (WIDTH, HEIGHT - img_area_h), overlay_rgba)
    bg.paste(overlay, (0, img_area_h), overlay)

    return bg
```

**Step 4: 更新 generate_cover 函数添加 before-after 分支**

在 `generate_cover` 函数的背景选择逻辑中，vote 分支之后添加：

```python
    elif style == "before-after" and len(image_paths) >= 2:
        bg = make_before_after_background(image_paths[0], image_paths[1], scheme["overlay"])
```

**Step 5: 运行全部测试验证通过**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover
python -m pytest test_generate_cover.py -v
```

Expected: All tests PASS (including existing compare tests)

**Step 6: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add cover/generate_cover.py cover/test_generate_cover.py
git commit -m "feat(cover): implement before-after cover layout with TDD"
```

---

## Task 9: review skill — 新增营销合规检查

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/review/SKILL.md`

**Step 1: 在「3 维度评估」之后插入「维度 4: 营销合规检查」**

在 review/SKILL.md 的 `### 维度 3: 产品自然度` 之后（第 45 行），插入：

```markdown
### 维度 4: 营销合规检查

基于小红书营销策略报告提炼的 7 项避坑清单，逐条检查：

| 序号 | 检查项 | 检查方法 | 扣分条件 |
|------|--------|---------|---------|
| 1 | **服务价值可识别** | 结合 note.md 检查文案是否明确这是「灵感方案」而非纯展示 | 正文无「灵感」「方案」「设计」等关键词 |
| 2 | **信息密度适中** | 目视计数每张图的可辨识物件数 | 单张物件 <5 或物件堆叠杂乱 |
| 3 | **真实感平衡** | 检查图片是否过度完美/缺乏生活气息 | 画面完全无生活痕迹（无杯子/书籍/耳机随意放置等） |
| 4 | **构图多样性** | 对比 6 张图的构图模式 | 6 张全部使用同一构图模式 |
| 5 | **封面截流力** | 想象图 1 在 540×720 缩略图下的效果 | 缩略图下主体不清晰或缺乏视觉冲击 |
| 6 | **文图一致性** | 对照 note.md 产品推荐与图片内容 | 文案推荐的核心产品在图中不可见 |
| 7 | **CTA 可执行性** | 检查 note.md 是否包含行动引导 | 无评论区运营方案或私信话术 |

**评分：**
- 5 分：7/7 通过
- 4 分：6/7 通过
- 3 分：5/7 通过
- ≤2 分：标记为需重新调整，给出具体修改建议
```

**Step 2: 更新选图逻辑，将维度 4 纳入评分**

将「第一轮：版本内选优」的标准从「综合 3 维度评分」更新为「综合 4 维度评分」。

将评分表格式更新为：

```markdown
| 图片 | 视觉质量 | 风格一致 | 产品自然 | 营销合规 | 总分 | 是否推荐 |
|------|---------|---------|---------|---------|------|---------|
```

**Step 3: 在输出中新增「营销合规检查」板块**

在 review.md 输出模板的「发布建议」之后插入：

```markdown
### 5. 营销合规检查

```markdown
## 营销合规检查

| 检查项 | 结果 | 备注 |
|---|---|---|
| 服务价值可识别 | ✅ / ⚠️ / ❌ | [具体说明] |
| 信息密度适中 | ✅ / ⚠️ / ❌ | [具体说明] |
| 真实感平衡 | ✅ / ⚠️ / ❌ | [具体说明] |
| 构图多样性 | ✅ / ⚠️ / ❌ | [具体说明] |
| 封面截流力 | ✅ / ⚠️ / ❌ | [具体说明] |
| 文图一致性 | ✅ / ⚠️ / ❌ | [具体说明] |
| CTA 可执行性 | ✅ / ⚠️ / ❌ | [具体说明] |

营销合规评分：X/5
建议：[如有不通过项，给出具体修改建议]
```
```

**Step 4: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add review/SKILL.md
git commit -m "feat(review): add marketing compliance check dimension"
```

---

## Task 10: 主 SKILL.md — 更新封面类型映射表 + 执行流程说明

**Files:**
- Modify: `/Users/kakarrot/.claude/skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 更新启动流程的「选填」参数**

在主 SKILL.md 的用户参数收集部分，更新内容角色说明，补充新封面类型：

```markdown
选填：
  📝 内容角色：（默认「风格合集」）
    - 风格合集：6种风格变体展示（封面：grid / vote）
    - 预算分级：2-3组不同预算方案对比（封面：compare）
    - 氛围沉浸：同风格6个不同视角/氛围（封面：single / before-after）
    - 单品种草：1个核心产品在6种场景中（封面：single / before-after）
```

**Step 2: 更新 Phase 1 说明，补充营销策略映射**

在 Phase 1 描述中追加：

```markdown
plan 执行三源查询（style-dna.md + design-library.md + item-library.md），**新增营销策略映射**（钩子类型 + 内容结构 + 构图分配 + 封面类型），输出每张图的执行指令包。
```

**Step 3: 更新封面类型选择规则表**

将主 SKILL.md 中的封面类型选择规则表替换为：

```markdown
**封面类型选择规则：**
| 内容角色 | 封面类型 | `--style` 参数 |
|---------|---------|---------------|
| 风格合集 | 拼图网格 | `grid` |
| 风格合集(互动) | A/B 投票 | `vote` |
| 预算分级 | 对比分屏 | `compare` |
| 氛围沉浸 | 单图暗化 | `single` |
| 氛围沉浸(对比) | 前后对比 | `before-after` |
| 单品种草 | 单图暗化 | `single` |
| 单品种草(对比) | 前后对比 | `before-after` |
```

**Step 4: 更新 Phase 2 说明，体现 copy 新增内容**

```markdown
### Phase 2：文案生成

调用 `xiaohongshu-replicator:copy`，传入：
- 选题方案（图组编排 + 产品推荐清单 + **营销策略指令**）

产出 `note.md`（标题 + 正文 + 话题标签 + **评论区运营方案** + **私信话术**），展示给用户，**自动进入 Phase 3**。
```

**Step 5: 更新打包输出文件列表**

在 Phase 8 打包输出中确认 note.md 包含新板块的说明。

**Step 6: Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add SKILL.md
git commit -m "feat: update main SKILL.md with marketing upgrade references"
```

---

## Task 11: 全量测试 + 最终验证

**Step 1: 运行 cover 全部测试**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator/cover
python -m pytest test_generate_cover.py -v
```

Expected: All tests PASS

**Step 2: 验证所有 SKILL.md 文件无语法错误**

逐个读取确认 Markdown 结构完整：
- `SKILL.md`
- `plan/SKILL.md`
- `copy/SKILL.md`
- `generate/SKILL.md`
- `review/SKILL.md`
- `cover/SKILL.md`

**Step 3: 交叉验证一致性**

检查以下映射在所有文件中一致：
1. plan 输出的「构图分配」ID（front-wide 等）与 generate 的「构图模式库」ID 一致
2. plan 输出的「封面类型」（vote / before-after）与 cover 的 `--style` 参数一致
3. plan 输出的「钩子类型」名称与 copy 的「7 类心理钩子」章节名一致
4. plan 输出的「内容结构」名称与 copy 的「4 种正文结构」名称一致
5. review 的「营销合规检查 → CTA 可执行性」检查的内容与 copy 的「评论区运营方案 + 私信话术」输出一致

**Step 4: 最终 Commit**

```bash
cd /Users/kakarrot/.claude/skills/xiaohongshu-replicator
git add -A
git commit -m "chore: marketing upgrade v2 complete - all 5 sub-skills enhanced"
```
