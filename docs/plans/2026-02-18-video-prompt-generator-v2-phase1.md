# video-prompt-generator v2.1 Phase 1 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 video-prompt-generator 添加时间与运动逻辑系统和人物一致性工作流，让生成的视频提示词更专业、运动更自然、人物更稳定。

**Architecture:** 在现有 7 阶段工作流中新增阶段 5.5（时间状态询问）和阶段 7.1（人物一致性建议），并重构阶段 6 的运动描述逻辑，所有改动通过修改单一文件 `SKILL.md` 实现，向后完全兼容。

**Tech Stack:** Markdown（Claude skill 提示词），无外部依赖

---

## 背景

当前版本 v1.0 的 `SKILL.md` 共 620 行，主要章节如下：

| 行号 | 章节 |
|------|------|
| 43-247 | 工作流程（7个阶段） |
| 151-172 | 阶段5：创意方向询问 |
| 173-222 | 阶段6：生成电影级提示词 |
| 223-247 | 阶段7：迭代优化 |
| 249-355 | 输出格式模板（含"动作设计"模块） |
| 274-283 | 输出格式 > 动作设计模块（当前为空壳） |
| 359-468 | 电影级分析框架 |
| 470-544 | 平台特定提示词结构 |
| 546-619 | 最佳实践与关键成功因素 |

**知识库来源：**
- `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/03-知识库/AI视频生成/提升AI视频真实感三技巧.md`
- `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/03-知识库/AI视频生成/AI视频保持人物一致性三法.md`
- `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/03-知识库/AI视频生成/时间补偿机制让画面更生动三法.md`

**设计文档：**
`docs/plans/2026-02-18-video-prompt-generator-v2-phase1-design.md`

---

## Task 1: 扩展阶段5 - 添加时间状态询问（阶段5.5）

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md:151-172`

**Step 1: 读取当前阶段5内容**

```bash
sed -n '151,175p' skills/video-prompt-generator/SKILL.md
```

Expected: 显示"阶段5：创意方向询问"的完整内容，末尾为"**存储回答**用于提示词生成"

---

**Step 2: 在阶段5末尾（"存储回答"行之后）插入阶段5.5**

在 `skills/video-prompt-generator/SKILL.md` 第172行（`**存储回答**用于提示词生成` 之后），添加以下内容：

```markdown

### 阶段5.5：时间状态询问

**触发条件：** 用户在创意方向中选择了动作类型（非"静态微动"）

**逻辑：**
```
如果 动作类型 != "静态微动"：
    询问时间状态
否则：
    跳过此阶段（静态场景不需要时间状态）
```

**提示用户：**
```
## ⏰ 时间状态选择

请选择视频的时间状态（影响画面的情绪感和动态表现）：

1. **过去式（情绪残留）**
   - 效果：刚刚发生过，余韵未散
   - 适合：情绪表达、故事回顾、氛围营造
   - 示例："刚刚哭过"（眼角泪痕）、"刚经历战斗"（汗水残留）

2. **现在式（动态进行）** ⭐ 推荐
   - 效果：正在发生中，动态呈现
   - 适合：运动场景、行为展示、自然流畅
   - 示例："正在奔跑"（运动模糊）、"正在微笑"（表情扩散）

3. **将来式（张力触发）**
   - 效果：即将发生，蓄势待发
   - 适合：戏剧张力、紧张氛围、预期感
   - 示例："即将爆发"（紧张前兆）、"即将跳跃"（肌肉蓄力）

请输入选择（1-3），或直接描述（如"刚刚经历战斗"），或输入"跳过"使用默认：
```

**处理逻辑：**
- 用户选1 → 时间状态="过去式"，时间词=["刚刚","刚才","方才"]，效果=["残留","延续","痕迹"]
- 用户选2 → 时间状态="现在式"，时间词=["正在","此刻","当下"]，效果=["进行中","动态","呼吸感"]
- 用户选3 → 时间状态="将来式"，时间词=["即将","马上","就要"]，效果=["蓄势","前兆","张力"]
- 用户输入"跳过"或无效输入 → 默认"现在式"，提示："已默认使用现在式（动态进行模式）"

**存储：** 时间状态 + 对应时间词 + 效果关键词，用于阶段6生成运动时间轴
```

---

**Step 3: 验证插入正确**

```bash
grep -n "阶段5.5\|时间状态\|过去式\|现在式\|将来式" skills/video-prompt-generator/SKILL.md | head -20
```

Expected: 显示多行匹配，包含阶段5.5的所有关键词

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add 阶段5.5 时间状态询问（时间补偿机制）"
```

---

## Task 2: 重构阶段6 - 添加运动时间轴生成逻辑

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md:173-222`

**Step 1: 读取当前阶段6内容**

```bash
sed -n '173,245p' skills/video-prompt-generator/SKILL.md
```

Expected: 显示"阶段6：生成电影级提示词"内容，包含场景策略和平台格式

---

**Step 2: 在阶段6开头（"根据识别的类型应用场景特定策略"之前）插入运动时间轴设计逻辑**

在"根据识别的类型应用场景特定策略"行之前，添加以下内容：

```markdown
**步骤1：生成运动时间轴（如已选择时间状态）**

根据时间状态和动作类型，自动生成运动时间轴：

**起始状态（根据时间状态）：**
- 过去式 → 从动作结束状态开始（如"刚刚停止奔跑，正在平复呼吸"）
- 现在式 → 从动作进行中的某个自然状态开始（如"正在奔跑的中途"）
- 将来式 → 从动作准备状态开始（如"准备起跑，身体前倾蓄力"）

**速度曲线（根据动作类型）：**
- 缓慢优雅 → ease-in-out（慢启动-匀速-慢结束，时间分配：10%-70%-20%）
- 快速激烈 → linear（匀速，100%）或 ease-in（蓄力爆发，70%加速-30%快速）
- 柔和自然 → ease-out（快启动-逐渐减速，30%快速-70%减速）
- 静态微动 → ease-in-out（极缓，幅度微小）

**时间分配（根据平台限制）：**
- Kling AI（5-15秒）：建议10秒 = 0-1秒起始 + 1-8秒主动作 + 8-10秒收尾
- Seedance/Veo（自由）：建议8-12秒，同比例分配
- Sora 2（4/8/12秒）：优先4秒/镜头，一个动作一段

**物理细节模板（必须包含至少3项）：**

惯性系统：
- 头发：随动作晃动，滞后0.1-0.3秒
- 衣物：随身体运动产生自然褶皱/摆动
- 配饰：受惯性影响晃动/拖尾

重力响应：
- 人体：膝盖微屈缓冲，脚跟到脚尖滚动接触
- 物体：下落遵循重力加速度，着地有反弹

次要运动：
- 呼吸：胸腔平缓/急促起伏（与动作强度匹配）
- 眼神：随视线移动，眨眼自然
- 微表情：嘴角/眉毛/鼻翼微调

**环境响应（光照一致性）：**
- 光源位置固定（明确是太阳/室内灯/移动光源）
- 阴影随物体移动，方向和长度保持一致
- 遮挡变化（人物经过树木/柱子时光线被遮挡的规律）

**步骤2：按场景类型应用策略（原有逻辑，保持不变）**
```

---

**Step 3: 验证插入位置正确**

```bash
grep -n "运动时间轴\|起始状态\|速度曲线\|物理细节\|ease-in-out" skills/video-prompt-generator/SKILL.md | head -20
```

Expected: 显示新增的运动时间轴相关关键词

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 阶段6 添加运动时间轴生成逻辑"
```

---

## Task 3: 重构输出格式 - 扩展"动作设计"模块

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md:274-283`

**Step 1: 读取当前动作设计模块**

```bash
sed -n '274,290p' skills/video-prompt-generator/SKILL.md
```

Expected: 显示"动作设计"模块的当前内容（仅有简单占位符）

---

**Step 2: 将现有"动作设计"模块的内容替换为完整版**

找到当前内容：
```markdown
## 🎬 动作设计 | Motion & Dynamics

### 中文
{中文运动描述：主要动作（速度曲线、惯性、重量）、次要动作（呼吸、微表情）、时间控制（帧率、慢动作）}

### English
{英文运动描述}
```

替换为：
```markdown
## 🎬 动作设计 | Motion & Dynamics

### 中文

**时间状态：** [过去式/现在式/将来式]
[对应时间词]，[主要动作描述]

**运动时间轴：**
- 起始状态（0秒）：[具体姿态和位置]
- 加速阶段（0-1秒）：[从静止/慢速过渡到正常速度]
- 主要动作（1-N秒）：[保持XX速度，完成XX动作，约完成X步/次]
- 减速阶段（N-M秒）：[逐渐减速至XX结束状态]

**速度曲线：** ease-in-out / linear / ease-out / ease-in
**节奏控制：** 24fps电影标准，自然运动模糊

**物理真实感：**
- 惯性效果：[头发/衣物滞后描述，如"头发随步伐晃动，滞后0.2秒"]
- 重力响应：[如"每步落地时膝盖微屈缓冲，脚跟到脚尖滚动接触"]
- 次要运动：[如"手臂自然前后摆动，呼吸节奏平缓，眼神随视线轻微移动"]

**环境响应：**
- [光线变化规律，如"阳光被路边树木周期性遮挡（每2-3步一次）"]
- [阴影移动，如"阴影在脚下同步移动，方向保持一致"]
- [其他环境交互]

### English

**Time State:** [Past/Present/Future]
[Time marker], [main action description]

**Motion Timeline:**
- Initial state (0s): [specific posture and position]
- Acceleration (0-1s): [transitioning from static/slow to normal speed]
- Main action (1-Ns): [maintain XX speed, complete XX action]
- Deceleration (N-Ms): [gradually slow to XX ending state]

**Speed Curve:** ease-in-out / linear / ease-out / ease-in
**Rhythm Control:** 24fps cinematic standard, natural motion blur

**Physical Realism:**
- Inertia: [hair/clothing lag, e.g., "hair sways with steps, 0.2s lag"]
- Gravity: [e.g., "knee cushions with each landing, heel-to-toe roll"]
- Secondary motion: [e.g., "arms swing naturally, steady breathing rhythm"]

**Environment Response:**
- [Light changes, e.g., "sunlight periodically blocked by trees every 2-3 steps"]
- [Shadow movement, e.g., "shadow moves synchronously underfoot, consistent direction"]
- [Other environmental interaction]
```

---

**Step 3: 验证替换正确**

```bash
grep -n "运动时间轴\|速度曲线\|物理真实感\|环境响应\|Time State\|Motion Timeline" skills/video-prompt-generator/SKILL.md
```

Expected: 在输出格式章节内找到上述关键词

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 扩展输出格式动作设计模块为完整版"
```

---

## Task 4: 扩展阶段7 - 添加人物一致性建议（阶段7.1）

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md:223-247`

**Step 1: 读取当前阶段7内容**

```bash
sed -n '223,250p' skills/video-prompt-generator/SKILL.md
```

Expected: 显示"阶段7：迭代优化"的完整内容

---

**Step 2: 在阶段7末尾添加阶段7.1**

在阶段7的"循环"直到用户说"满意"之后，添加：

```markdown

### 阶段7.1：人物一致性建议（条件触发）

**触发条件：**
```
如果 场景类型 in ["人物场景", "混合场景"]：
    显示完整建议
否则：
    跳过此阶段
```

**检测动作复杂度：**
```
如果 动作类型 in ["快速激烈", "复杂多变"]：
    强调 Phase 3（镜头拆分）重要性
    建议拆分为更多镜头（7-10个）
```

**检测平台能力：**
```
如果 平台 == "Kling AI"：
    额外提示角色库功能
如果 平台 == "Sora 2"：
    强调必须使用Storyboard模式
```

**输出内容：**

```
---

## 💡 人物一致性工作流建议

⚠️ **检测到人物主体，建议采用以下工作流保持角色一致性**

### 为什么需要特殊工作流？

在 AI 视频生成中，人物特征容易飘忽不定的原因：
1. **参考图是弱约束** - 只提供风格和结构参考，无法锁定人物特征
2. **场景会干扰人物** - 人物和场景同时生成时，场景变化导致人物重构
3. **时间维度累积偏移** - 每帧都可能产生微小偏移，累积后人物变化明显

### ✅ 推荐工作流：三步拆分法

#### Phase 1: 建立角色对象
目标：让 AI 从多角度理解角色形象

1. 使用当前提示词生成 **3-5 张不同角度**的角色参考图：
   - 正面 / 左侧45度 / 右侧45度 / 特写（面部）/ 全身
2. 如果工具支持角色库功能（如 Kling AI），创建角色对象
3. 如果工具不支持，手动保存这组参考图

[如果平台==Kling AI：]
💡 **Kling AI 支持角色库功能，强烈建议使用！** 可显著提升多镜头一致性。

#### Phase 2: 动作-场景分层
目标：避免动作和场景同时变化导致人物重构

**Step 1** - 纯背景下完成动作：
- 移除场景描述，使用"简单室内/纯色背景/绿幕"
- 保留人物和动作描述
- 生成关键帧（首帧和尾帧）

**Step 2** - 与目标场景合成：
- 将人物动作层与场景层合成（Photoshop/ComfyUI）
- 调整光影匹配（确保光线方向一致）

**Step 3** - 帧到帧生成视频：
- 基于合成后的首尾帧生成中间帧
- 使用 img2vid 功能

#### Phase 3: 镜头拆分策略
目标：降低时间维度的不确定性

**核心原则：** 一个动作 = 一段视频

[根据平台和视频时长动态生成拆分方案]

如果 平台 == "Sora 2"：
  建议：4秒/镜头，使用 Storyboard 模式逐帧构建

如果 平台 in ["Kling AI", "Seedance", "Veo 3.1"]：
  建议将 [总时长]秒 拆分为：
  - 按动作拆分（推荐）：[动作数] 个 [时长]秒镜头
  - 按镜头语言拆分：远景(2秒) + 中景(3秒) + 特写(1秒)

后期剪辑：使用 Premiere/Final Cut 拼接，添加 0.2-0.3秒溶解转场

### 📋 快速检查清单
- [ ] 已生成 3-5 张角色多角度参考图
- [ ] 如有角色库功能，已创建角色对象
- [ ] 理解动作-场景分层的必要性
- [ ] 根据视频长度规划镜头拆分（[建议X个镜头]）
- [ ] 准备后期剪辑工具（如需拼接）

💡 **提示：** 如果快速测试，可先直接生成；如人物不一致，再采用完整工作流
---
```
```

---

**Step 3: 验证插入正确**

```bash
grep -n "阶段7.1\|人物一致性\|三步拆分\|Phase 1.*建立\|Phase 2.*动作\|Phase 3.*镜头" skills/video-prompt-generator/SKILL.md | head -20
```

Expected: 显示阶段7.1的所有关键章节标题

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 添加阶段7.1 人物一致性工作流建议（三步拆分法）"
```

---

## Task 5: 在 SKILL.md 末尾添加"时间补偿机制"参考章节

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`（末尾追加）

**Step 1: 确认当前文件末尾**

```bash
tail -20 skills/video-prompt-generator/SKILL.md
```

Expected: 显示"与其他技能集成"章节的末尾内容

---

**Step 2: 在文件末尾追加时间补偿机制参考章节**

在文件末尾追加：

```markdown

---

## 时间补偿机制（参考手册）

### 原理

AI 有一个"时间补偿"机制：当你给 AI 明确时间状态，它会根据前后时间推测画面变化，让静态画面出现意外的情绪感和动态感。

### 三种时态效果对比

| 时态 | 时间词 | AI 推测逻辑 | 视觉效果 |
|------|--------|-------------|---------|
| 过去式 | 刚刚、曾经、方才 | 模拟前几秒，延续光影和元素 | 情绪残留、余韵、痕迹 |
| 现在式 | 正在、此刻、当下 | 视为正在进行的事件，动态调整元素 | 动态感、呼吸感、运动趋势 |
| 将来式 | 即将、马上、就要 | 推演下一瞬可能发生的情况 | 张力、压迫感、蓄势待发 |

### 应用示例

**过去式（情绪残留）：**
- "刚刚哭过" → 眼角泪痕、眼睛微红、表情缓和中、光影带情绪
- "刚经历战斗" → 汗水痕迹、武器上的痕迹、环境战斗残留、喘息感
- "刚停雨的街道" → 地面积水、墙面水痕、天空还有乌云

**现在式（动态进行）：**
- "正在奔跑" → 身体有运动趋势、头发衣物飘动、背景有动态模糊
- "正在微笑" → 笑容扩散中、眼神变化、面部肌肉运动
- "树叶正在被风吹动" → 树叶不同角度、运动方向一致、光影变化

**将来式（张力触发）：**
- "即将跳跃" → 肌肉蓄力、身体下蹲、空间紧绷
- "即将到来的暴风雨" → 乌云压境、风起预兆、光线暗沉
- "即将爆发的愤怒" → 隐忍表情、紧握拳头、身体紧张

### 时间词组合（进阶）

可以在同一提示词中组合使用：
```
"刚刚逃离险境（过去）、
正在奔跑（现在）、
即将到达安全区（未来）的人"
→ 完整的故事感，三维度的张力
```

---

## 运动物理框架（参考手册）

### 核心认知

> AI 视频假的根本原因：提示词只有元素，没有逻辑。
> 元素=画面有什么；逻辑=元素之间的关系和变化规律。

### 三层逻辑

**逻辑1：时间与运动逻辑**
```
描述格式：[主体] 从 [起始状态] 开始，
在 [0-1秒] 内 [加速/减速]，
在 [1-N秒] 内 [保持XX速度完成XX动作]，
最终达到 [结束状态]
```

**逻辑2：光照一致性逻辑**
```
时间T1：光源位置 → 物体位置 → 阴影位置（确认一致）
时间T2：光源位置（不变）→ 物体新位置 → 阴影新位置（确认一致）
需要描述：
- 光源是否固定（太阳固定/移动光源有轨迹）
- 遮挡规律（经过树木/柱子时如何变化）
- 阴影如何随物体移动
```

**逻辑3：摄影空间逻辑**
```
不只是告诉AI拍什么：
✓ 焦点如何变化（跟焦/固定焦点）
✓ 景深如何分布（前景/主体/背景的清晰度）
✓ 元素前后关系（距相机的距离）
```

### 物理真实感公式

```
自然运动 = 起始状态 + 时间分配 + 速度曲线
真实光线 = 固定光源 + 遮挡规律 + 阴影同步
空间真实 = 焦点锁定 + 景深分布 + 空间层次
```

---

## 人物一致性工作流（参考手册）

### 核心误区

> 90%的人的错误做法：用AI生成一张人物图，再把这张图当参考来做视频。
> **错误原因：** 参考图只是风格与结构的**弱约束**，不是人物特征的锁定。

### 为什么人物会飘

1. **参考图约束力弱** - AI在视频生成时会重新推理，参考图无法固定人物特征
2. **动作改变姿态比例** - 动作本身就会改变人物的姿态比例，叠加场景信息时AI重新推理人物结构
3. **帧间偏移累积** - 模型每往前算一帧，就多一次偏移可能。一个视频里动作越多，人物越不稳定

### 三步拆分法

**Phase 1: 建立角色对象**

不是"一张参考图"，而是"角色对象"：
- 生成3-5张不同角度参考图（正面/侧面45°/特写/全身）
- 让AI从多角度理解角色，建立完整认知
- 现代AI工具的"角色功能"就是这个原理

**Phase 2: 先定动作，再进场景**

变量分离原则：
```
错误：人物 + 场景 + 动作（三个变量同时变化）→ 人物崩溃
正确：先在纯背景下定动作 → 再与场景合成 → 再生成视频
```

**Phase 3: 把时间切碎**

时间数学：
```
时间越长 → 帧数越多 → 偏移机会越多 → 不一致性累积
解决：一个动作 = 一段视频（1-2秒）
     N个动作 = N段视频 → 后期拼接
```

### 工作流总结图

```
建立角色对象（3-5张多角度参考图）
      ↓
纯背景下生成动作（避免场景干扰）
      ↓
与场景合成（调整光影匹配）
      ↓
拆分镜头生成（1-2秒/镜头）
      ↓
后期剪辑拼接（添加转场）
      ↓
最终视频（人物一致性高）
```

**版本：** 2.1
**更新日期：** 2026-02-18
**变更说明：** Phase 1 新增时间补偿机制、运动时间轴、人物一致性工作流
```

---

**Step 3: 验证追加正确**

```bash
grep -n "时间补偿机制\|运动物理框架\|人物一致性工作流.*参考手册\|版本.*2.1" skills/video-prompt-generator/SKILL.md
```

Expected: 在文件末尾区域找到这些标题

---

**Step 4: 检查文件总行数**

```bash
wc -l skills/video-prompt-generator/SKILL.md
```

Expected: 行数约为 1100-1200（原 620 行 + 新增约 500 行）

---

**Step 5: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 添加时间补偿机制、运动物理框架、人物一致性参考章节"
```

---

## Task 6: 更新 skill.json 和版本号

**Files:**
- Modify: `skills/video-prompt-generator/skill.json`
- Modify: `skills/video-prompt-generator/SKILL.md:619` （版本行）

**Step 1: 读取当前 skill.json**

```bash
cat skills/video-prompt-generator/skill.json
```

Expected:
```json
{
  "name": "video-prompt-generator",
  "description": "Generate cinema-grade video prompts from images for Kling/Seedance/Veo/Sora - intelligent scene analysis, bilingual output, platform-optimized"
}
```

---

**Step 2: 更新 skill.json 的 description**

将 description 替换为：

```json
{
  "name": "video-prompt-generator",
  "description": "Generate cinema-grade video prompts from images - time state system, motion timeline, character consistency workflow, bilingual output for Kling/Seedance/Veo/Sora"
}
```

---

**Step 3: 更新 SKILL.md 末尾版本号**

找到末尾的：
```markdown
**版本：** 1.0
**最后更新：** 2026-02-10
**状态：** 实现完成
```

替换为：
```markdown
**版本：** 2.1
**最后更新：** 2026-02-18
**状态：** Phase 1 更新（时间补偿机制 + 人物一致性工作流）

**变更日志：**
- v2.1 (2026-02-18): 新增阶段5.5（时间状态）、阶段6运动时间轴、阶段7.1人物一致性建议
- v1.0 (2026-02-10): 初始版本
```

---

**Step 4: 验证更新**

```bash
tail -15 skills/video-prompt-generator/SKILL.md
cat skills/video-prompt-generator/skill.json
```

Expected: 版本显示 2.1，description 已更新

---

**Step 5: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/skill.json skills/video-prompt-generator/SKILL.md
git commit -m "chore: 更新 skill.json 和版本号至 v2.1"
```

---

## Task 7: 功能验证测试

**Files:**
- 无需修改文件，纯验证

**Step 1: 验证全文关键词覆盖**

```bash
echo "=== 时间状态询问 ===" && grep -c "阶段5.5\|时间状态" skills/video-prompt-generator/SKILL.md
echo "=== 运动时间轴 ===" && grep -c "运动时间轴\|速度曲线\|ease-in-out" skills/video-prompt-generator/SKILL.md
echo "=== 物理细节 ===" && grep -c "惯性效果\|重力响应\|次要运动" skills/video-prompt-generator/SKILL.md
echo "=== 人物一致性 ===" && grep -c "阶段7.1\|三步拆分\|角色对象" skills/video-prompt-generator/SKILL.md
echo "=== 版本号 ===" && grep "版本" skills/video-prompt-generator/SKILL.md
```

Expected 输出（各行均 > 0）：
```
=== 时间状态询问 ===
3
=== 运动时间轴 ===
5
=== 物理细节 ===
6
=== 人物一致性 ===
4
=== 版本号 ===
**版本：** 2.1
```

---

**Step 2: 验证文件结构完整性**

```bash
grep -n "### 阶段" skills/video-prompt-generator/SKILL.md
```

Expected: 显示阶段1~7（含5.5和7.1）的所有阶段标题

---

**Step 3: 验证双语输出格式完整**

```bash
grep -n "### English\|### 中文" skills/video-prompt-generator/SKILL.md
```

Expected: 在动作设计模块中找到中英文双语标题

---

**Step 4: 回归验证 - 确认 v1.0 核心功能未被破坏**

检查以下关键词仍然存在：
```bash
grep -c "WebSearch\|场景类型\|创意方向\|Kling格式\|Seedance格式\|Veo格式\|Sora格式\|SSS\|菲涅尔" skills/video-prompt-generator/SKILL.md
```

Expected: 每项均 >= 1（所有 v1.0 核心功能保留）

---

**Step 5: 提交测试通过确认**

```bash
cd /Users/kakarrot/Developer/skillsets
git add -A
git commit -m "test: v2.1 功能验证通过，所有关键词覆盖正确"
```

---

## Task 8: 最终整合提交

**Files:**
- 无需修改，执行最终检查和整合

**Step 1: 查看完整 git 日志**

```bash
cd /Users/kakarrot/Developer/skillsets
git log --oneline -8
```

Expected: 显示 Task 1-7 的全部提交记录

---

**Step 2: 检查最终文件状态**

```bash
wc -l skills/video-prompt-generator/SKILL.md
echo "---"
cat skills/video-prompt-generator/skill.json
```

Expected:
- SKILL.md 行数 1100-1200
- skill.json description 已更新

---

**Step 3: 最终验证完整工作流结构**

```bash
grep -n "阶段[1-9]\|阶段5.5\|阶段7.1" skills/video-prompt-generator/SKILL.md
```

Expected:
```
45: ### 阶段1：启动&平台更新
84: ### 阶段2：平台选择
100: ### 阶段3：图片输入
122: ### 阶段4：图片分析&场景识别
151: ### 阶段5：创意方向询问
XXX: ### 阶段5.5：时间状态询问
XXX: ### 阶段6：生成电影级提示词
XXX: ### 阶段7：迭代优化
XXX: ### 阶段7.1：人物一致性建议
```

---

**Step 4: 如有未暂存改动，统一提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git status
# 如有未提交的改动：
git add skills/video-prompt-generator/
git commit -m "feat: video-prompt-generator v2.1 Phase 1 完整实施

新增功能：
- 阶段5.5：时间状态询问（过去式/现在式/将来式）
- 阶段6：运动时间轴自动生成（速度曲线、物理细节、环境响应）
- 阶段7.1：人物一致性工作流（三步拆分法）
- 输出格式：动作设计模块完整版
- 参考手册：时间补偿机制、运动物理框架、人物一致性工作流

向后兼容：所有 v1.0 功能保留，新功能条件触发

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
```

---

## 实施总结

### 改动文件清单

| 文件 | 改动类型 | 新增内容 |
|------|---------|---------|
| `skills/video-prompt-generator/SKILL.md` | 重大扩展 | ~500行（阶段5.5、阶段6升级、阶段7.1、三个参考章节） |
| `skills/video-prompt-generator/skill.json` | 小改动 | description 更新 |

### 验收标准快查

- [ ] 阶段5.5 时间状态询问：3个选项，默认现在式
- [ ] 阶段6 运动时间轴：包含起始状态、速度曲线、时间分配、物理细节（3种）、环境响应
- [ ] 输出格式"动作设计"模块：中英双语，包含运动时间轴完整结构
- [ ] 阶段7.1 人物一致性建议：条件触发（仅人物/混合场景），三步拆分法，平台差异化
- [ ] 参考手册：时间补偿机制、运动物理框架、人物一致性三个章节
- [ ] 版本号：SKILL.md 和 skill.json 均更新至 v2.1
- [ ] 回归：v1.0 所有核心关键词保留（WebSearch、场景类型、平台格式等）

---

**实施时间估算：** 约 8 小时（含测试验证）

**下一步 Phase 2：**
`docs/plans/2026-02-XX-video-prompt-generator-v2-phase2.md`
- 真实感三重系统（材质层、光线结构、真实感焦点）
- 电影级分层生成策略（Round 1-3）
