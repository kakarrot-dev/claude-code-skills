# xiaohongshu-replicator v2 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将 xiaohongshu-replicator 从单文件 SKILL.md 重构为主 skill + 6 个子 skill 的协作团队，支持起粉文案、多图一致性、Poe API 图片生成和成品审核。

**Architecture:** 主 skill 负责路由调度，6 个子 skill 各司其职，线性流程 + 2 个用户确认节点。子 skill 通过对话上下文传递分析结果，无需外部状态文件。

**Tech Stack:** Claude Code Skills (SKILL.md + skill.json)，Python 3.x，fastapi-poe，Poe API (nano-banana-pro)

---

## Task 1: 清理旧文件，创建目录结构

**Files:**
- Delete: `skills/xiaohongshu-replicator/SKILL.md`（旧单文件，内容已被新子 skill 取代）
- Keep & modify: `skills/xiaohongshu-replicator/skill.json`
- Create dirs:
  - `skills/xiaohongshu-replicator/analyze-note/`
  - `skills/xiaohongshu-replicator/analyze-images/`
  - `skills/xiaohongshu-replicator/generate-copy/`
  - `skills/xiaohongshu-replicator/generate-prompts/`
  - `skills/xiaohongshu-replicator/generate-images/`
  - `skills/xiaohongshu-replicator/review/`

**Step 1: 删除旧 SKILL.md**

```bash
rm skills/xiaohongshu-replicator/SKILL.md
```

**Step 2: 创建子目录**

```bash
mkdir -p skills/xiaohongshu-replicator/analyze-note
mkdir -p skills/xiaohongshu-replicator/analyze-images
mkdir -p skills/xiaohongshu-replicator/generate-copy
mkdir -p skills/xiaohongshu-replicator/generate-prompts
mkdir -p skills/xiaohongshu-replicator/generate-images
mkdir -p skills/xiaohongshu-replicator/review
```

**Step 3: 更新主 skill.json**

`skills/xiaohongshu-replicator/skill.json`:
```json
{
  "name": "xiaohongshu-replicator",
  "description": "小红书桌搭笔记复刻器（主入口），分析参考笔记 → 生成文案+配图 → 审核输出，专为桌面电竞房赛道设计"
}
```

**Step 4: Commit**

```bash
git add skills/xiaohongshu-replicator/skill.json
git commit -m "refactor: remove old SKILL.md, prepare xiaohongshu-replicator v2 structure"
```

---

## Task 2: 主 skill SKILL.md（路由调度）

**Files:**
- Create: `skills/xiaohongshu-replicator/SKILL.md`

**内容要求：**

主 skill 是用户的入口，负责：
1. 接收参考笔记文件夹路径
2. 向用户说明整个流程
3. 依次调用子 skill（以 `Skill` tool 形式，或以自然语言引导用户）
4. 管理两个确认节点

**Step 1: 写 SKILL.md**

`skills/xiaohongshu-replicator/SKILL.md`:

```markdown
---
name: xiaohongshu-replicator
description: 小红书桌搭笔记复刻器（主入口），分析参考笔记 → 生成文案+配图 → 审核输出，专为桌面电竞房赛道设计
---

# 小红书笔记复刻器 · 主入口

## 概述

你是一个专为**桌面电竞房**赛道设计的小红书笔记复刻专家，统筹调度以下子 skill 完成完整复刻流程：

| 子 Skill | 职责 |
|---|---|
| `xiaohongshu-replicator:analyze-note` | 分析参考笔记文案结构 |
| `xiaohongshu-replicator:analyze-images` | 分析参考配图风格，生成视觉锚定卡 + 物体外形锁定卡 |
| `xiaohongshu-replicator:generate-copy` | 生成新笔记文案（含起粉逻辑） |
| `xiaohongshu-replicator:generate-prompts` | 生成多图配图提示词（含一致性控制） |
| `xiaohongshu-replicator:generate-images` | 调用 Poe API 生成配图 |
| `xiaohongshu-replicator:review` | 审核图片与文案匹配度 |

**核心原则：**
- 复刻的是**风格逻辑**，不是内容本身
- 文案定位为「分享/设计灵感」，**不是作者本人的桌面**
- 所有产品必须**真实存在**，可在淘宝/京东搜索到
- 图中每件物品都有**外形锁定描述**，多张图严格保持一致

---

## 启动流程

用户调用此 skill 时：

1. 请用户提供参考笔记文件夹路径
2. 确认文件夹中包含 `note.md` 和图片文件
3. 向用户展示完整工作流程（如下），然后开始执行

```
📋 复刻流程

Step 1 ─ 并行分析（自动）
  ├── 分析参考笔记文案结构
  └── 分析参考配图风格

Step 2 ─ 生成选品方案 + 外形锁定卡（自动）

⏸ 确认节点1：选品确认 + 外形锁定卡审查（等待用户）

Step 3 ─ 并行生成（自动）
  ├── 生成新笔记文案
  └── 生成配图提示词

Step 4 ─ AI 生成配图（自动，调用 Poe API）

Step 5 ─ 审核图片与文案匹配（自动）

⏸ 确认节点2：成品审核（等待用户）

Step 6 ─ 打包输出 out/
```

---

## 执行流程

### Phase 1：并行分析

同时执行以下两项分析（在同一对话中依次完成，先完成文案分析，再完成配图分析）：

1. 调用 `xiaohongshu-replicator:analyze-note` 分析 `note.md`
2. 调用 `xiaohongshu-replicator:analyze-images` 分析所有图片

完成后，将两项分析结果合并输出给用户，**然后自动进入选品阶段**（不需要用户额外指令）。

### Phase 2：选品方案

根据分析结果，按照品类体系生成选品方案（参见下方品类体系），并输出物体外形锁定卡草稿。

格式：

```
💡 选品方案

| 品类 | 品牌 | 型号 | 参考价 | 选择理由 |
|------|------|------|--------|---------|
| 显示器 | ... | ... | ¥XXX | ... |
...

总价估算：约 ¥XX,XXX

🔒 物体外形锁定卡（草稿）

核心桌搭产品：
  - 显示器：[品牌 型号]，[尺寸]，[颜色/边框特征]
  - 键盘：[品牌 型号]，[配列]，[颜色/键帽]
  ...

技术产品：
  - 手机：[品牌 型号]，[颜色]
  ...

日常物品与装饰品（只描述外形，不写品牌）：
  - 绿植：[种类]，[花盆颜色/大小]
  ...
```

### ⏸ 确认节点1

输出选品方案后提示：

```
💡 请确认选品方案和外形锁定卡。

你可以：
- 直接回复「确认」继续生成
- 修改某个产品（如「显示器换成三星 G7」）
- 调整外形锁定卡中的描述

确认后将同时生成：新笔记文案 + 配图提示词
```

### Phase 3：并行生成

用户确认后，同时执行：
1. 调用 `xiaohongshu-replicator:generate-copy` 生成文案
2. 调用 `xiaohongshu-replicator:generate-prompts` 生成配图提示词

### Phase 4：生成配图

调用 `xiaohongshu-replicator:generate-images`，调用 Poe API 生成图片。

### Phase 5：审核

调用 `xiaohongshu-replicator:review`，输出审核报告。

### ⏸ 确认节点2

```
🔍 审核完成，请查看审核报告和生成结果。

你可以：
- 回复「通过」完成打包输出
- 指定问题（如「重新生成第2张图」）
- 修改文案后重新审核
```

### Phase 6：打包输出

确认通过后，输出最终摘要：

```
✅ 复刻完成！

📁 输出文件夹：{参考文件夹}/out/
├── note.md        ✓ 新笔记文案
├── prompts.md     ✓ 配图提示词（N张）
├── review.md      ✓ 审核报告
├── image_1.jpg    ✓ AI 配图
└── image_2.jpg    ✓ AI 配图

📋 产品清单共 N 件，总价约 ¥XX,XXX
🎨 风格：[风格类型] | 价位：[等级]
```

---

## 品类体系（选品参考框架）

### 核心桌搭产品（必须进文案清单 + 进外形锁定卡）

| 品类 | 细分要点 |
|---|---|
| 显示器 | 尺寸/分辨率/刷新率 |
| 键盘 | 配列（全尺寸/TKL/75%/60%）/轴体/颜色 |
| 鼠标 | 游戏/人体工学；有线/无线 |
| 鼠标垫 | 尺寸（特大/加大）/材质 |
| 耳机 | 头戴式/入耳式；有线/无线 |
| 椅子 | 电竞椅/人体工学椅；材质 |
| 桌子 | 升降/固定；尺寸；材质 |
| 显示器支架 | 单臂/双臂（如有） |
| 显示器挂灯 | 可调色温（如有） |
| 音箱 | 2.0/2.1（如有） |
| 麦克风 | USB/XLR+声卡（如有） |
| 主机配置 | CPU/GPU/内存/硬盘/主板/机箱/电源（如图中可见主机） |

### 技术产品（进外形锁定卡，品牌+型号）

手机 / 笔记本电脑 / 耳放 / 插线板 / USB HUB / 充电器

### 日常物品与装饰品（进外形锁定卡，只描述外形）

纸巾盒 / 绿植 / 挂画 / 饮品杯 / 书本 / 摆件 / 台灯 / 柜子

### 价位等级

- 入门级：整体 < ¥5,000
- 中档级：¥5,000–¥15,000
- 高档级：¥15,000–¥50,000
- 旗舰级：> ¥50,000

### 选品自查规则

- 显示器分辨率与 GPU 性能匹配（4K 显示器不配 GTX 1660）
- 椅子价位与桌面整体价位匹配
- 主机 GPU 与主板 CPU 插槽兼容（AMD/Intel 不混用）
- 总价在价位等级范围内

---

## 异常处理

| 情况 | 处理 |
|---|---|
| note.md 不存在 | 提示用户检查文件夹结构 |
| 没有图片文件 | 仍可生成文案，提示只生成文案和提示词 |
| Poe API 失败 | 保存 prompts.md，提示用户手动生成图片 |
| 用户要求重新生成某张图 | 重新调用 generate-images 仅处理该图 |
```

**Step 2: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: add xiaohongshu-replicator v2 主 skill（路由调度）"
```

---

## Task 3: analyze-note 子 skill

**Files:**
- Create: `skills/xiaohongshu-replicator/analyze-note/skill.json`
- Create: `skills/xiaohongshu-replicator/analyze-note/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:analyze-note",
  "description": "分析参考小红书笔记的文案结构，提取标题格式、开头钩子、产品清单格式、正文节奏、CTA风格和话题标签"
}
```

**Step 2: 写 SKILL.md**

```markdown
---
name: xiaohongshu-replicator:analyze-note
description: 分析参考小红书笔记的文案结构，提取标题格式、开头钩子、产品清单格式、正文节奏、CTA风格和话题标签
---

# 分析参考笔记文案

## 职责

读取参考笔记的 `note.md`，提取所有文案结构规律，供后续文案生成时精确仿照。

## 执行步骤

### 1. 读取 note.md

读取 `{参考文件夹}/note.md` 全文。

### 2. 逐项提取结构

按以下维度提取，每项都给出原文示例：

**① 标题分析**
- 总字数（含 emoji）
- emoji 数量和位置（标题前/中/后）
- 结构类型：疑问句 / 数字+结果 / 场景代入 / 感叹式
- 核心关键词类型

**② 开头钩子**
- 第一句原文（引用）
- 风格：痛点引入 / 数字冲击 / 场景代入 / 争议性观点
- 有无真实感标志词（「我用了」「测了」等）

**③ 产品清单格式**
- 每条前缀符号类型（emoji / 序号 / 破折号）
- 每条信息结构：品类 + 品牌 + 亮点 + [价格]
- 平均每条字数
- 总条数

**④ 正文节奏**
- 段落数量
- 平均每段行数
- 空行使用：多/中/少
- 是否有小标题/分隔符

**⑤ 结尾 CTA**
- 引导方式：提问 / 福利 / 号召
- 原文（引用）

**⑥ 话题标签**
- 总数量
- 举例3-5个核心标签

**⑦ 产品识别**
- 清单中明确出现的产品（品牌+型号）
- 提及的价格或总价

**⑧ 价位等级判断**
- 根据产品价格信息推断：入门级 / 中档级 / 高档级 / 旗舰级

### 3. 输出格式

```
📝 文案结构分析

【标题】
  字数：XX字（含 X 个 emoji）
  emoji位置：标题前/中/后
  结构类型：[类型]
  原标题：「...」

【开头钩子】
  风格：[风格]
  第一句：「...」

【产品清单】
  前缀：[符号类型]
  每条结构：品类 + 品牌 + 亮点（偶尔含价格）
  平均每条：约 XX 字
  总条数：X 件

【正文节奏】
  段落数：X 段
  空行：多/中/少
  有无小标题：是/否

【结尾 CTA】
  类型：[类型]
  原文：「...」

【话题标签】
  数量：XX 个
  示例：#桌面 #桌搭 ...

【识别到的产品】
  - [品牌 型号]（[品类]）¥XXX（如有）
  ...

【价位等级】
  [等级]（依据：...）
```

## 注意事项

- 严格提取，不要添加主观判断
- 如 note.md 缺少某些元素（如无价格信息），标注「未提及」，不要猜测
- 区分「清单产品」（明确品牌型号）和「背景氛围物」（如「绿植」「手办」），分别标注
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/analyze-note/
git commit -m "feat: add xiaohongshu-replicator:analyze-note 子 skill"
```

---

## Task 4: analyze-images 子 skill

**Files:**
- Create: `skills/xiaohongshu-replicator/analyze-images/skill.json`
- Create: `skills/xiaohongshu-replicator/analyze-images/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:analyze-images",
  "description": "分析参考配图的四维风格，生成视觉风格锚定卡和物体外形锁定卡草稿"
}
```

**Step 2: 写 SKILL.md**

```markdown
---
name: xiaohongshu-replicator:analyze-images
description: 分析参考配图的四维风格，生成视觉风格锚定卡和物体外形锁定卡草稿
---

# 分析参考配图

## 职责

读取参考笔记文件夹中的所有图片，提取不可变约束点，生成三份输出：
1. 每张图的四维风格分析
2. 全系列共用的视觉风格锚定卡
3. 图中所有物品的外形锁定卡草稿

## 执行步骤

### 1. 读取所有图片

读取 `{参考文件夹}/` 下所有图片文件（.jpg / .png / .webp），按文件名顺序处理。

### 2. 逐张四维风格分析

对每张图，提取以下四个维度（提取**约束规则**，不描述画面内容）：

**① 空间与构图**
- 拍摄视角：俯拍45° / 平视 / 斜后方 / 正面
- 主体位置趋势：偏左 / 居中 / 右侧留白（用趋势词，不用精确坐标）
- 景深层次：前景[X] → 中景[主体] → 远景[X虚化]
- 画幅留白方向：上方 / 左侧 / 下方

**② 氛围与光线**
- 时段：上午 / 下午 / 傍晚 / 夜间
- 主光源：自然窗光[方向] / 台灯 / 屏幕光 / 多光源混合
- 主光方向：左上 / 正侧 / 背光
- 色温：暖（约XXXK）/ 冷（约XXXK）/ 混合
- 特殊光效：阴影穿透 / 屏幕反光 / 灯带（如有）

**③ 色彩与质感**
- 整体色调：暖木棕黄 / 冷灰科技 / 黑白极简 / 多彩活泼
- 饱和度：低（高级感）/ 正常 / 高（活力）
- 主要材质：木质桌面 / 金属支架 / 布艺椅背 / 玻璃

**④ 限制与规则**
- 禁止元素：（如「无 RGB 彩色灯效」「无裸露线缆」）
- 必须保留元素：（如「窗外城市视角」「绿植」「饮料」）
- 气氛关键词：[3个词]（如「温暖」「整洁」「真实生活感」）

### 3. 合并生成视觉风格锚定卡

综合所有图的分析，提取共同规律，生成全系列统一使用的锚定卡：

```
🎨 视觉风格锚定卡

主色调：[描述]
主光源：[方向] + [色温]K，[光源类型]
辅光源：[描述]（屏幕光/台灯等）
统一摄影参数：Sony A7IV，35mm f/1.8，ISO 800，1/60s
氛围关键词：[词1] / [词2] / [词3]
禁止元素：[列表]
必须元素：[列表]
风格定位：[生活博主风 / 极简科技风 / 电竞展示风]
```

### 4. 生成物体外形锁定卡草稿

识别图中所有可见物品，按三类分别描述：

```
🔒 物体外形锁定卡（草稿）

【核心桌搭产品】（品牌+型号+外形，选品确认后补全）
  - 显示器：[可识别品牌/型号]，[尺寸估计]，[边框颜色/特征]
  - 键盘：[可识别品牌/型号]，[配列]，[颜色/键帽特征]
  - 鼠标：[可识别品牌/型号]，[颜色/造型]
  - 鼠标垫：[可识别品牌]，[估计尺寸]，[颜色]
  - 耳机：[可识别品牌/型号]，[颜色]，[挂放位置]
  - 椅子：[可识别品牌/型号]，[颜色/材质]
  - 桌子：[类型]，[颜色/材质]
  （其他可见桌搭产品依此类推）

【技术产品】（品牌+型号）
  - 手机：[可识别品牌/型号]，[颜色]（如图中可见）
  - 笔记本：[可识别品牌/型号]，[颜色]（如图中可见）
  - 耳放：[可识别品牌/型号]（如图中可见）
  - 插线板：[可识别品牌]（如图中可见）
  （其他可见技术产品依此类推）

【日常物品与装饰品】（只描述外形，不写品牌）
  - 绿植：[植物种类]，[大小]，[花盆颜色/材质]
  - 饮品：[杯子类型]，[颜色]
  - 挂画：[风格描述]，[颜色]，[大致尺寸]
  - 纸巾盒：[颜色/形状]（如可见）
  - 摆件：[描述外形]（如可见）
  （其他可见日常物品依此类推）

注：草稿中无法识别的产品用 [待确认] 标注，用户在确认节点1补充
```

## 注意事项

- **提取约束规则，不描述画面内容**：例如「无 RGB 彩色灯效」比「桌面没有彩色灯」更有用
- 无法识别品牌型号时，用外形描述占位，标注「[待确认]」
- 装饰品和日常用品无需品牌，但外形描述要足够具体（颜色、形状、大小、位置）
- 视觉风格锚定卡是所有后续图片提示词的唯一基准，必须准确
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/analyze-images/
git commit -m "feat: add xiaohongshu-replicator:analyze-images 子 skill"
```

---

## Task 5: generate-copy 子 skill

**Files:**
- Create: `skills/xiaohongshu-replicator/generate-copy/skill.json`
- Create: `skills/xiaohongshu-replicator/generate-copy/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:generate-copy",
  "description": "根据文案结构分析和确认的选品清单，生成新的小红书笔记文案，贯穿起粉逻辑，定位为分享/设计灵感而非个人桌面"
}
```

**Step 2: 写 SKILL.md**

```markdown
---
name: xiaohongshu-replicator:generate-copy
description: 根据文案结构分析和确认的选品清单，生成新的小红书笔记文案，贯穿起粉逻辑，定位为分享/设计灵感而非个人桌面
---

# 生成新笔记文案

## 职责

根据文案结构分析结果和用户确认的选品清单，生成完整的新笔记文案（标题 + 正文 + 话题标签）。

**两大核心约束：**
1. **格式仿照**：所有格式规则严格仿照参考笔记，只换内容
2. **起粉逻辑**：全文贯穿新账号起粉和种草曝光策略

## 输入

- 来自 `analyze-note` 的文案结构分析
- 用户确认后的选品清单（品牌+型号+核心亮点）

## 起粉文案规范（五节点）

### ① 标题规范

**必须**满足以下之一：
- **悬念/好奇心触发型**：「这套桌搭我找了好久」「全网都在找的配置」「看完你就明白了」
- **数字+结果型**：「¥8000 打造的桌搭，朋友都来问链接」「调研了30套桌搭，这个最绝」

**禁止**：
- 平铺直叙产品罗列（「键盘鼠标显示器推荐」）
- 无情绪的描述句

**格式约束**：字数和 emoji 数量与参考笔记一致（±2字），emoji 位置仿照参考笔记

### ② 开头钩子规范

**定位**：必须是「分享/设计灵感」，不是作者个人桌面

**允许的开场方式**：
- 「最近帮朋友设计了一套桌搭方案，感觉太绝了分享出来」
- 「刷到一套桌搭方案，调研了几十套之后我觉得这个配置最合理」
- 「给大家分享一套 ¥XX 的桌搭设计方案」
- 「整理了一套我觉得最值得参考的桌搭组合」

**禁止**：
- 「我买了/我在用/我的桌面」等第一人称拥有描述
- 直接声称是本人日常使用

**植入真实感标志**：「对比了十几个方案」「调研了几十套桌搭」「综合各方评测」

**风格**：与参考笔记开头钩子风格类型一致（痛点引入/数字冲击/场景代入）

### ③ 产品清单规范

**格式**：符号类型、每条字数、信息密度严格仿照参考笔记

**每条内容**：品牌 + 型号 + 1-2个核心亮点（颜值/性能/价格）

**每条必须加爆款理由标签**（选一个最合适的）：
- `🔥 全网爆款` — 销量/热度高
- `💯 性价比天花板` — 价格优势
- `⭐ 设计师最爱` — 颜值突出
- `✅ 实测好评` — 口碑好
- `🏆 旗舰首选` — 高端定位

**清单只包含**：核心桌搭产品（显示器/键盘/鼠标等），不列日常物品和装饰品

### ④ 结尾 CTA 规范（三合一，与参考笔记风格一致）

**评论引导**：提一个简单开放性问题让用户回复
- 「你们的桌搭预算是多少？评论区聊聊」
- 「哪款是你的心动款？留言告诉我」

**关注钩子**：暗示后续内容价值
- 「关注我，后续还会更新不同风格的桌搭方案」
- 「点个关注，下一篇发不同预算版本的对比」

**收藏引导**：强调实用性
- 「先收藏，规划新桌搭时直接参考清单」
- 「收藏备用，准备入手时对照选品」

### ⑤ 话题标签三层策略

**数量**：与参考笔记标签数量一致

**三层结构**：
- **第一层（大流量池，百万级曝光）**：#桌面 #好物分享 #数码好物 #桌面好物 #生活好物
- **第二层（精准赛道，垂直定向）**：#电竞房 #桌面setup #桌搭 #电脑桌面 #桌面改造
- **第三层（互动池，触发评论）**：#求推荐 #新手入坑 #学生党桌搭 #上班族桌搭

保留参考笔记中的赛道核心标签，替换不相关标签，补充品牌标签。

## 生成步骤

1. 对照参考笔记结构分析，逐项确认要仿照的格式规则
2. 按标题 → 开头 → 正文 → CTA → 标签顺序生成
3. 生成完成后，自检以下事项：
   - [ ] 标题包含悬念/好奇心触发词或数字+结果结构
   - [ ] 开头未使用第一人称拥有描述（「我买了」「我在用」）
   - [ ] 每条产品有爆款理由标签
   - [ ] CTA 包含评论引导 + 关注钩子 + 收藏引导
   - [ ] 话题标签三层俱全，数量与参考一致
   - [ ] 格式（emoji/段落/空行）与参考笔记一致

## 输出

输出完整 `note.md` 内容（可直接使用），并同时写入 `{参考文件夹}/out/note.md`。
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/generate-copy/
git commit -m "feat: add xiaohongshu-replicator:generate-copy 子 skill"
```

---

## Task 6: generate-prompts 子 skill

**Files:**
- Create: `skills/xiaohongshu-replicator/generate-prompts/skill.json`
- Create: `skills/xiaohongshu-replicator/generate-prompts/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:generate-prompts",
  "description": "根据确认的选品清单、视觉风格锚定卡和物体外形锁定卡，生成多图配图提示词，保证全系列风格统一和产品外形一致"
}
```

**Step 2: 写 SKILL.md**

```markdown
---
name: xiaohongshu-replicator:generate-prompts
description: 根据确认的选品清单、视觉风格锚定卡和物体外形锁定卡，生成多图配图提示词，保证全系列风格统一和产品外形一致
---

# 生成配图提示词

## 职责

为每张参考图生成对应的新图提示词。所有提示词必须确保：
- 全系列风格统一（通过视觉风格锚定卡）
- 每件物品外形一致（通过物体外形锁定卡）
- 产品真实性（核心产品必须指定真实品牌+型号）
- 专业现场摄影质感（editorial photography 风格）

## 输入

- 参考图张数（N张）
- 每张参考图的构图分析（来自 analyze-images）
- 视觉风格锚定卡（全系列共用）
- 物体外形锁定卡（已确认版）

## 提示词构建规范

### 每张提示词必须包含以下六个模块：

---

**① 场景基准声明（所有图共用基础，直接从锁定卡引用）**

```
[Scene] The same desk setup throughout this series:
[逐一列出物体外形锁定卡中的所有产品，品牌型号+外形描述]
[颜色/材质/位置关系保持与全景图一致]
```

注意：第一张图（全景/overview）是基准图，后续所有图的场景基准声明必须写「same room and desk as shown in the overview shot」。

---

**② 本图拍摄角度**

参照 analyze-images 中对应图片的构图分析：

```
[This shot] [角度描述]
Composition trending toward [left/center/right],
[主体描述] as focal point,
negative space in [方向] for text overlay,
[景深描述：前景/中景/远景]
```

角度多样性建议（不同图用不同视角）：
- 图1：全景 overview（45°斜俯视，展示完整桌面）
- 图2：键盘+鼠标特写（平视，浅景深）
- 图3：显示器+整体桌面（正面略俯视）
- 图4：氛围细节（斜侧，突出灯光和摆件）

---

**③ 光线（严格引用视觉风格锚定卡）**

```
Primary light: [锚定卡主光源] from [方向], [色温]K,
Secondary: monitor screen ambient glow, 6500K cool,
Supplementary: [锚定卡辅光源],
Mixed lighting creating natural complex reflections on desk surface,
[特殊光效如有]
```

**禁止**：改变主光源方向、改变色温性质（暖/冷）

---

**④ 色彩与质感（引用锚定卡）**

```
[锚定卡色调] palette, [饱和度描述],
[主要材质] visible with realistic texture,
surface micro-imperfections and natural wear,
[点缀色描述]
```

---

**⑤ 摄影参数（固定格式，引用锚定卡参数）**

```
Shot on Sony A7IV, 35mm f/1.8, ISO 800, 1/60s,
shallow depth of field, editorial photography,
shot on location by professional photographer,
natural color grading, slight film grain texture,
photorealistic documentary style
```

---

**⑥ 限制规则（引用锚定卡禁止元素）**

```
NO 3D render, NO CGI, NO studio lighting setup,
NO overly-perfect AI-generated look, NO plastic texture,
NO cable clutter visible,
[从锚定卡引用的其他禁止元素]
```

---

### 封面吸引力规则（每张图必须满足）

- 明确视觉焦点：主体清晰，浅景深虚化背景
- 色彩反差：大面积低饱和主色 + 小面积点缀色（绿植/饮品/摆件）
- 预留文字叠加区：上方留白 或 左/右侧留白，供小红书标题文字叠加

---

### 物体一致性检查（生成前自查）

每张提示词写完后，对照物体外形锁定卡检查：
- [ ] 核心桌搭产品：是否引用了正确的品牌+型号+外形描述
- [ ] 技术产品：品牌+型号是否与锁定卡一致
- [ ] 日常物品：外形描述是否与锁定卡一致
- [ ] 产品位置关系是否与全景图一致（特写图视角合理性）
- [ ] 光源方向是否与锚定卡一致

## 输出格式

```markdown
# 配图提示词 - {日期} {新笔记标题}

## Image 1（全景 Overview）

[完整提示词]

---

## Image 2（键盘鼠标特写）

[完整提示词]

---

## Image N

[完整提示词]
```

写入 `{参考文件夹}/out/prompts.md`。
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/generate-prompts/
git commit -m "feat: add xiaohongshu-replicator:generate-prompts 子 skill"
```

---

## Task 7: generate-images 子 skill + Python 脚本

**Files:**
- Create: `skills/xiaohongshu-replicator/generate-images/skill.json`
- Create: `skills/xiaohongshu-replicator/generate-images/SKILL.md`
- Create: `skills/xiaohongshu-replicator/generate-images/generate_image.py`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:generate-images",
  "description": "读取 prompts.md，逐张调用 Poe API（nano-banana-pro）生成配图并保存到 out/ 目录"
}
```

**Step 2: 写 generate_image.py**

```python
#!/usr/bin/env python3
"""
调用 Poe API（nano-banana-pro）生成图片
用法：python generate_image.py <prompts_file> <output_dir>
"""
import asyncio
import os
import re
import sys
from pathlib import Path

try:
    import fastapi_poe as fp
except ImportError:
    print("请安装依赖：pip install fastapi-poe")
    sys.exit(1)


POE_API_KEY = os.environ.get("POE_API_KEY", "")
BOT_NAME = "nano-banana-pro"


def parse_prompts(prompts_file: str) -> list[dict]:
    """从 prompts.md 按 ## Image N 章节解析提示词列表"""
    content = Path(prompts_file).read_text(encoding="utf-8")
    sections = re.split(r"^##\s+Image\s+(\d+)", content, flags=re.MULTILINE)

    prompts = []
    # sections: [前言, 编号, 内容, 编号, 内容, ...]
    i = 1
    while i < len(sections) - 1:
        index = int(sections[i].strip())
        text = sections[i + 1].strip()
        # 去掉 --- 分隔符
        text = re.sub(r"^---\s*$", "", text, flags=re.MULTILINE).strip()
        prompts.append({"index": index, "prompt": text})
        i += 2

    return prompts


async def generate_single(prompt: str, output_path: Path, api_key: str) -> bool:
    """调用 Poe API 生成单张图片，保存到 output_path"""
    try:
        message = fp.ProtocolMessage(role="user", content=prompt)
        full_response = ""
        image_url = None

        async for partial in fp.get_bot_response(
            messages=[message],
            bot_name=BOT_NAME,
            api_key=api_key,
        ):
            # 检查是否有图片附件
            if hasattr(partial, "data") and partial.data:
                for attachment in getattr(partial.data, "attachments", []):
                    if attachment.content_type.startswith("image/"):
                        image_url = attachment.url
            full_response += partial.text

        if image_url:
            # 下载图片
            import httpx
            async with httpx.AsyncClient() as client:
                resp = await client.get(image_url)
                output_path.write_bytes(resp.content)
            print(f"  ✅ 已保存：{output_path}")
            return True
        else:
            print(f"  ⚠️  未获取到图片 URL，原始响应：{full_response[:200]}")
            return False

    except Exception as e:
        print(f"  ❌ 生成失败：{e}")
        return False


async def main(prompts_file: str, output_dir: str):
    if not POE_API_KEY:
        print("错误：请设置环境变量 POE_API_KEY")
        sys.exit(1)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    prompts = parse_prompts(prompts_file)
    print(f"共 {len(prompts)} 张图片待生成")

    results = []
    for item in prompts:
        idx = item["index"]
        prompt = item["prompt"]
        img_path = output_path / f"image_{idx}.jpg"

        print(f"\n[{idx}/{len(prompts)}] 生成 image_{idx}.jpg ...")
        success = await generate_single(prompt, img_path, POE_API_KEY)
        results.append((idx, success))

    print("\n--- 生成结果 ---")
    for idx, success in results:
        status = "✅" if success else "❌"
        print(f"  {status} image_{idx}.jpg")

    failed = [idx for idx, success in results if not success]
    if failed:
        print(f"\n⚠️  以下图片生成失败，请使用 prompts.md 中对应提示词手动生成：{failed}")
    else:
        print("\n✅ 全部图片生成完成")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法：python generate_image.py <prompts.md路径> <输出目录>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1], sys.argv[2]))
```

**Step 3: 写 SKILL.md**

```markdown
---
name: xiaohongshu-replicator:generate-images
description: 读取 prompts.md，逐张调用 Poe API（nano-banana-pro）生成配图并保存到 out/ 目录
---

# AI 图片生成

## 职责

读取 `prompts.md` 中的所有提示词，调用 Poe API（nano-banana-pro）逐张生成配图，保存到输出目录。

## 前置条件

- 环境变量 `POE_API_KEY` 已设置
- 已安装依赖：`pip install fastapi-poe httpx`
- `{参考文件夹}/out/prompts.md` 已生成

## 执行步骤

### 1. 检查前置条件

确认以下信息：
- `POE_API_KEY` 是否已设置（询问用户或检查环境变量）
- `out/prompts.md` 是否存在

### 2. 调用生成脚本

运行以下命令：

```bash
python skills/xiaohongshu-replicator/generate-images/generate_image.py \
  "{参考文件夹}/out/prompts.md" \
  "{参考文件夹}/out"
```

### 3. 等待生成完成

脚本会逐张生成，输出进度和结果：
```
共 N 张图片待生成

[1/N] 生成 image_1.jpg ...
  ✅ 已保存：.../out/image_1.jpg

[2/N] 生成 image_2.jpg ...
  ✅ 已保存：.../out/image_2.jpg
```

### 4. 处理失败情况

如果某张图生成失败：
```
⚠️  以下图片生成失败，请使用 prompts.md 中对应提示词手动生成：[N]
```

提示用户：
- 打开 `out/prompts.md`，找到对应 `## Image N` 章节
- 在 Poe 网页版（nano-banana-pro）或其他 AI 图像工具中手动生成
- 保存为 `image_N.jpg` 放入 `out/` 目录

### 5. 生成完成后

输出：
```
✅ 所有配图已生成，请等待审核...
```

自动触发 `xiaohongshu-replicator:review` 审核。

## 环境变量设置方法

```bash
# 临时设置（当前会话有效）
export POE_API_KEY="your_api_key_here"

# 永久设置（添加到 ~/.zshrc 或 ~/.bashrc）
echo 'export POE_API_KEY="your_api_key_here"' >> ~/.zshrc
```
```

**Step 4: Commit**

```bash
git add skills/xiaohongshu-replicator/generate-images/
git commit -m "feat: add xiaohongshu-replicator:generate-images 子 skill + Poe API 脚本"
```

---

## Task 8: review 子 skill

**Files:**
- Create: `skills/xiaohongshu-replicator/review/skill.json`
- Create: `skills/xiaohongshu-replicator/review/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:review",
  "description": "审核生成的配图与文案的匹配度，检查产品外形一致性、多图穿帮、文案-图片对应关系，输出审核报告"
}
```

**Step 2: 写 SKILL.md**

```markdown
---
name: xiaohongshu-replicator:review
description: 审核生成的配图与文案的匹配度，检查产品外形一致性、多图穿帮、文案-图片对应关系，输出审核报告
---

# 审核图片与文案匹配

## 职责

读取 `out/` 目录中的所有生成图片和文案，对照物体外形锁定卡，进行多维度审核，输出结构化审核报告。

## 输入

- `{参考文件夹}/out/image_*.jpg`（所有生成图片）
- `{参考文件夹}/out/note.md`（生成文案）
- `{参考文件夹}/out/prompts.md`（提示词记录）
- 物体外形锁定卡（来自对话上下文）

## 审核维度

### 维度1：产品外形一致性

对每张图，逐项核对物体外形锁定卡中的物品：

**核心桌搭产品**（品牌+型号+外形）：
- 显示器：品牌LOGO/型号/尺寸/边框颜色是否与锁定卡一致
- 键盘：配列/颜色/键帽风格是否一致
- 鼠标：外形/颜色/侧键数量是否一致
- 鼠标垫：颜色/图案是否一致
- 耳机：颜色/挂放位置是否一致
- 椅子：颜色/靠背造型是否一致
- 桌子：颜色/材质是否一致

**技术产品**（品牌+型号）：
- 手机/笔记本/耳放：品牌外观特征是否可辨认且一致

**日常物品与装饰品**（外形描述）：
- 绿植：植物种类/花盆颜色是否一致
- 挂画/摆件：外形是否一致

### 维度2：多图一致性（穿帮检测）

- 光源方向：多张图中主光方向是否前后一致
- 产品位置关系：全景图与特写图的产品位置关系是否合理（特写图中的区域应与全景图对应）
- 色调基准：多张图的整体色调是否统一
- 同一产品在不同图中颜色/外形是否穿帮

### 维度3：文案-图片对应

核对 `note.md` 中产品清单的每件核心产品：
- 是否在至少一张图中出现了对应实物

### 维度4：摄影质感

- 是否有明显 AI 渲染痕迹（过于完美的光线、塑料感材质、不自然的对称构图）
- 是否达到专业现场摄影质感

## 输出格式

```
🔍 审核报告

【产品外形一致性】
  ✅/❌ 显示器（[品牌 型号]）：[描述问题或确认一致]
  ✅/❌ 键盘（[品牌 型号]）：[描述问题或确认一致]
  ✅/❌ 鼠标（[品牌 型号]）：...
  ✅/❌ 椅子（[品牌 型号]）：...
  ✅/❌ 手机（[品牌 型号]）：...
  ✅/❌ 绿植（[外形描述]）：...
  （逐项列出所有锁定卡中的物品）

【多图一致性】
  ✅/❌ 光源方向：[描述]
  ✅/❌ 产品位置关系：[描述]
  ✅/❌ 色调统一：[描述]
  ✅/❌ 有无穿帮：[描述具体问题]

【文案-图片对应】
  ✅/❌ [产品名]（[型号]）：出现在第 N 张图 / 未出现
  （逐项列出文案清单中的核心产品）

【摄影质感】
  ✅/❌ 整体质感：[评价]
  ⚠️  问题（如有）：[具体描述]

---
总结：
  通过 ✅：[N] 项
  需关注 ❌：[N] 项

建议：
  [具体改进建议，每项标注对应哪张图]
```

写入 `{参考文件夹}/out/review.md`。

## 审核后的用户确认

审核报告输出完成后，提示用户：

```
📋 审核完成，请查看上方报告。

你可以：
- 回复「通过」→ 完成打包，输出最终摘要
- 指定问题（如「第2张图键盘颜色不对」）→ 重新生成该图提示词和图片
- 修改文案（如「标题改得更有悬念感」）→ 重新生成文案
```

## 重新生成处理

用户指定问题后：
1. 分析问题原因（提示词问题 / 模型随机性 / 锁定卡描述不够精确）
2. 针对性修改对应图的提示词
3. 重新调用 `xiaohongshu-replicator:generate-images` 仅处理该图
4. 重新审核修改后的图
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/review/
git commit -m "feat: add xiaohongshu-replicator:review 子 skill"
```

---

## Task 9: 验证完整结构

**Step 1: 验证目录结构**

```bash
find skills/xiaohongshu-replicator -name "*.json" -o -name "*.md" -o -name "*.py" | sort
```

预期输出：
```
skills/xiaohongshu-replicator/SKILL.md
skills/xiaohongshu-replicator/analyze-images/SKILL.md
skills/xiaohongshu-replicator/analyze-images/skill.json
skills/xiaohongshu-replicator/analyze-note/SKILL.md
skills/xiaohongshu-replicator/analyze-note/skill.json
skills/xiaohongshu-replicator/generate-copy/SKILL.md
skills/xiaohongshu-replicator/generate-copy/skill.json
skills/xiaohongshu-replicator/generate-images/SKILL.md
skills/xiaohongshu-replicator/generate-images/generate_image.py
skills/xiaohongshu-replicator/generate-images/skill.json
skills/xiaohongshu-replicator/generate-prompts/SKILL.md
skills/xiaohongshu-replicator/generate-prompts/skill.json
skills/xiaohongshu-replicator/review/SKILL.md
skills/xiaohongshu-replicator/review/skill.json
skills/xiaohongshu-replicator/skill.json
```

**Step 2: 验证所有 skill.json 格式正确**

```bash
for f in skills/xiaohongshu-replicator/**/skill.json skills/xiaohongshu-replicator/skill.json; do
  python3 -c "import json; json.load(open('$f')); print('OK: $f')"
done
```

预期：每个文件输出 `OK: ...`

**Step 3: 验证 Python 脚本语法**

```bash
python3 -m py_compile skills/xiaohongshu-replicator/generate-images/generate_image.py && echo "语法检查通过"
```

**Step 4: 更新 CLAUDE.md 中的目录结构说明**

在 `/Users/kakarrot/Developer/skillsets/.claude/CLAUDE.md` 中，更新 `xiaohongshu-replicator` 的说明，反映新的子 skill 结构。

**Step 5: 最终 Commit**

```bash
git add .
git commit -m "feat: complete xiaohongshu-replicator v2 重构（1主skill + 6子skill）"
```

---

## 快速参考

### 子 Skill 命名

| 子 Skill | name 字段 |
|---|---|
| 分析文案 | `xiaohongshu-replicator:analyze-note` |
| 分析配图 | `xiaohongshu-replicator:analyze-images` |
| 生成文案 | `xiaohongshu-replicator:generate-copy` |
| 生成提示词 | `xiaohongshu-replicator:generate-prompts` |
| 生成图片 | `xiaohongshu-replicator:generate-images` |
| 审核 | `xiaohongshu-replicator:review` |

### 关键约束（实现时始终牢记）

1. **产品真实性**：所有核心产品必须是淘宝/京东可搜索的真实品牌+型号
2. **外形锁定**：图中每件物品都有锁定描述，多图严格引用，不允许 AI 自由发挥
3. **文案定位**：分享/设计灵感，不是作者个人桌面，禁止「我买了」「我在用」
4. **多图一致性**：光源方向、产品位置、色调基准全系列统一
5. **摄影质感**：editorial photography 风格，拒绝 3D render / CGI 感
