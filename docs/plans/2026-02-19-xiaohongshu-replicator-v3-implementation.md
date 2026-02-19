# 小红书复刻器 v3 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将 xiaohongshu-replicator 从「6子skill」重构为「4子skill」，新增用户目标参数驱动选品，特写图改为基于已生成全景图推导。

**Architecture:** 删除 analyze-note/analyze-images/generate-copy/generate-prompts 四个旧子skill，新增 analyze/generate-panorama/generate-closeups 三个新子skill，保留 generate-images（不动）和 review（小幅调整），重写主入口 SKILL.md。

**Tech Stack:** Claude Code Skills（Markdown 提示词文件），Poe API（nano-banana-pro），Python 脚本（generate_image.py，不动）

---

## Task 1：删除旧子 skill 目录

**Files:**
- Delete: `xiaohongshu-replicator/analyze-note/`
- Delete: `xiaohongshu-replicator/analyze-images/`
- Delete: `xiaohongshu-replicator/generate-copy/`
- Delete: `xiaohongshu-replicator/generate-prompts/`

**Step 1: 删除四个旧目录**

```bash
rm -rf /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/analyze-note
rm -rf /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/analyze-images
rm -rf /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/generate-copy
rm -rf /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/generate-prompts
```

**Step 2: 确认删除结果**

```bash
ls /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/
```

期望输出只剩：`SKILL.md  generate-images/  review/  skill.json`

**Step 3: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add -A
git commit -m "refactor: remove v2 sub-skills (analyze-note/analyze-images/generate-copy/generate-prompts)"
```

---

## Task 2：创建 `analyze` 子 skill

**Files:**
- Create: `xiaohongshu-replicator/analyze/skill.json`
- Create: `xiaohongshu-replicator/analyze/SKILL.md`

**Step 1: 创建 skill.json**

```json
{
  "name": "xiaohongshu-replicator:analyze",
  "description": "分析参考笔记文案结构 + 参考全景图视觉风格，结合用户目标参数自动选品"
}
```

写入路径：`xiaohongshu-replicator/analyze/skill.json`

**Step 2: 创建 SKILL.md**

写入路径：`xiaohongshu-replicator/analyze/SKILL.md`，完整内容：

```markdown
---
name: xiaohongshu-replicator:analyze
description: 分析参考笔记文案结构 + 参考全景图视觉风格，结合用户目标参数自动选品
---

# 分析 + 自动选品

## 职责

接收 note.md、1张全景参考图和用户目标参数，输出三份产出供后续步骤使用：
1. 文案结构分析
2. 视觉风格锚定卡
3. 选品清单

## 知识体系

执行本 skill 时，综合调用以下三个领域的专业知识：

- **数码发烧友**：产品识别（品牌/型号/规格）、配置兼容性（CPU/主板/电源）、外设搭配（耳放+耳机匹配、音响摆位）、Mac/PC 生态差异
- **家装实用性合理性**：桌面物品摆放符合人体工学、走线合理、空间不堵塞、功能分区清晰
- **空间美学艺术性**：色彩搭配与层次、材质对比（木质/金属/布艺）、视觉节奏、氛围密度（过密显杂乱，过空显单薄）、构图美感

## 输入

- `{参考文件夹}/note.md`
- `{参考文件夹}/` 下的 1 张全景参考图（.jpg / .png / .webp）
- 用户目标参数（来自主入口启动节点）

## 执行步骤

### 1. 分析 note.md 文案结构

按以下 10 个维度提取，每项给出原文示例：

**① 标题**：字数（含 emoji）、emoji 数量和位置、结构类型（疑问/数字+结果/场景代入/感叹）

**② 开头钩子**：第一句原文、风格（痛点/数字冲击/场景代入/争议性）、真实感标志词

**③ 产品清单格式**：前缀符号、每条信息结构（品类+品牌+亮点+[价格]）、平均字数、总条数

**④ 正文节奏**：段落数、空行频率（多/中/少）、有无小标题

**⑤ 结尾 CTA**：引导类型（提问/福利/号召）、原文引用

**⑥ 话题标签**：总数、列举 3-5 个核心标签

**⑦ 识别到的产品**：清单中明确出现的品牌+型号、价格（若有）

**⑧ 价位等级**：入门级(<¥5k) / 中档级(¥5k-15k) / 高档级(¥15k-50k) / 旗舰级(>¥50k)

**⑨ 平台判断（文案视角）**：PC / Mac / 不确定，附依据

**⑩ 独特亮点/故事钩子**：
- 原文最有个人色彩的核心故事（DIY改造/踩坑/意外发现/极致选品等）
- 亮点类型
- 原文直接引用
- 重要性：**必须传承** / 可参考

---

### 2. 分析全景参考图视觉风格

从图片中提取**约束规则**（不描述画面内容），生成视觉风格锚定卡：

**空间与构图**
- 拍摄视角：俯拍45° / 平视 / 斜后方 / 正面
- 主体位置趋势：偏左 / 居中 / 右侧留白
- 景深层次：前景 → 中景[主体] → 远景[虚化]
- 画幅留白方向

**氛围与光线**
- 时段感：上午 / 下午 / 傍晚 / 夜间
- 主光源类型：自然窗光 / 台灯 / 屏幕光 / 多光源混合
  - ⚠️ 若为自然窗光，改写为最接近的室内光源替代（如「后侧 LED 灯带，约150°，平位，7000K 冷白」）
- 主光水平角度（如「左前方约45°」）
- 主光垂直角度：高位俯照 / 平位 / 低位
- 光比：低(约1:2) / 中(约1:4) / 高(约1:8)
- 色温范围：暖(2700-4000K) / 中性(4000-5500K) / 冷(5500K+) / 混合
- 二次反射色：主要材质反射的颜色

**色彩与质感**
- 空间风格流派：北欧极简 / 工业风 / 日式侘寂 / 科技潮流 / 温馨家居 / 其他
- 整体色调：暖木棕黄 / 冷灰科技 / 黑白极简 / 多彩活泼 / 其他
- 主色 + 点缀色关系
- 饱和度：低（高级感）/ 正常 / 高（活力）
- 主要材质：木质桌面 / 金属支架 / 布艺椅背 / 其他
- 氛围密度：空旷 / 适中 / 丰富

**限制规则**
- 禁止元素（如「无 RGB 彩色灯效」「无裸露线缆」）
- 必须保留的氛围物（仅记录参考图中的氛围物，如「绿植」「手办」）
- 气氛关键词：[3个词]

**屏幕内容与平台**
- 显示器屏幕内容：Windows UI / macOS UI / 游戏画面 / 其他
- 平台推断（图片视角）：PC / Mac / 不确定

**平台最终判断**：若用户目标参数指定了平台，以用户为准；若未指定，以图片推断为准；两者冲突时以用户参数为准并注明。

---

### 3. 自动选品

综合以下三个维度进行选品：
- 用户目标参数（价位/平台/用户画像/特殊物件）
- 参考图视觉风格（色调/材质/空间美学）
- 数码发烧友专业知识（配置合理性/产品搭配）

**主角产品逻辑：**
- 若目标参数只填了 1 件产品 → 视为「主角产品」
- 其余选品以主角产品的价位/风格/色调为基准向外扩散
- 主角产品需在全景图构图中占视觉重心
- 文案开头钩子以主角产品为故事触发点

**特殊物件处理：**
- 强制纳入选品清单，优先级仅次于主角产品
- 调整其他产品预算，为特殊物件腾空间
- 特殊物件影响全景图构图（如投影幕布→墙面留空，双屏→必选显示器支架，Switch→桌面专属摆位区）

**PC 平台选品自查：**
- 显示器分辨率与 GPU 性能匹配（4K显示器不配 GTX 1660）
- GPU 与主板 CPU 插槽兼容（AMD Ryzen → AM5，Intel → LGA1700）
- 电源瓦数与 GPU TDP 匹配（RTX 4080 配 850W+）
- 机箱尺寸与主板规格匹配（ATX/M-ATX/ITX）

**Mac 平台选品自查：**
- 芯片代数与价位匹配（M4 Pro > M4 > M2 等）
- 机型与使用场景匹配（Mac mini 适合固定桌搭，Mac Studio 适合创作者）

**颜色/材质搭配自查：**
- 产品颜色与参考图主色调协调（如暖木棕黄空间，选深木纹键盘垫，而非纯黑科技感）
- 不同材质之间形成层次（避免全部金属或全部塑料）

**选品清单格式：**

| 品类 | 品牌 | 型号 | 参考价 | 选择理由（功能+颜值） |
|------|------|------|--------|----------------------|
| 显示器 | ... | ... | ¥XXX | ... |
| 键盘 | ... | ... | ¥XXX | ... |
...（PC主机填完整配置清单：CPU/GPU/主板/内存/硬盘/机箱/电源）
...（Mac主机填：机型+芯片+内存）
...（特殊物件单独一行）

总价估算：约 ¥XX,XXX

---

## 输出格式

```
📝 文案结构分析

【标题】字数/emoji/结构类型/原标题
【开头钩子】风格/第一句
【产品清单】前缀/每条结构/平均字数/总条数
【正文节奏】段落数/空行/有无小标题
【结尾 CTA】类型/原文
【话题标签】数量/示例
【识别到的产品】列表
【价位等级】[等级]（依据）
【平台判断（文案）】PC/Mac/不确定（依据）
【独特亮点/故事钩子】核心故事/亮点类型/原文引用/重要性

---

🎨 视觉风格锚定卡

平台（最终）：PC / Mac
空间风格：[流派]
主色调：[描述]
色彩关系：主色[X] + 点缀色[X]，饱和度[低/正常/高]
氛围密度：[空旷/适中/丰富]
主光源：[类型]，水平[方向约X°]，垂直[高位/平位]，[色温]K
光比：约1:[X]（[柔和/自然/戏剧]效果）
辅光源：[描述]
二次反射：[材质] → 反射[颜色]二次光
统一摄影参数：Sony A7IV，ISO 800，1/60s
气氛关键词：[词1] / [词2] / [词3]
禁止元素：[列表]
必须氛围物：[列表]
风格定位：[生活博主风 / 极简科技风 / 电竞展示风]
屏幕内容：[OS界面 / 游戏 / 壁纸]

---

💡 选品清单

🖥 平台：PC / Mac
[选品表格]
总价估算：约 ¥XX,XXX
[主角产品说明（若有）]
[特殊物件说明（若有）]
```
```

**Step 3: 验证文件创建正确**

```bash
ls /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/analyze/
```

期望输出：`SKILL.md  skill.json`

**Step 4: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/xiaohongshu-replicator/analyze/
git commit -m "feat: add xiaohongshu-replicator:analyze sub-skill (merged analysis + auto product selection)"
```

---

## Task 3：创建 `generate-panorama` 子 skill

**Files:**
- Create: `xiaohongshu-replicator/generate-panorama/skill.json`
- Create: `xiaohongshu-replicator/generate-panorama/SKILL.md`

**Step 1: 创建 skill.json**

```json
{
  "name": "xiaohongshu-replicator:generate-panorama",
  "description": "根据分析结果和选品清单，生成新笔记文案和全景配图"
}
```

**Step 2: 创建 SKILL.md**

写入路径：`xiaohongshu-replicator/generate-panorama/SKILL.md`，完整内容：

```markdown
---
name: xiaohongshu-replicator:generate-panorama
description: 根据分析结果和选品清单，生成新笔记文案和全景配图
---

# 生成文案 + 全景图

## 职责

根据文案结构分析、视觉风格锚定卡、选品清单和用户目标参数，依次生成：
1. 新笔记文案（note.md）
2. 全景图提示词 + 调用 Poe API 出图（image_1.jpg）

## 知识体系

与 `analyze` 相同，执行时综合调用：
- **数码发烧友**知识（选品清单中产品的核心卖点）
- **家装实用性合理性**（桌面布局合理，物品位置符合使用逻辑）
- **空间美学艺术性**（全景图构图美感、色彩层次、氛围密度控制）

## 输入

- 来自 `analyze` 的文案结构分析（含独特故事钩子）
- 来自 `analyze` 的视觉风格锚定卡
- 来自 `analyze` 的选品清单
- 用户目标参数（价位/平台/用户画像/特殊物件）

---

## Part 1：生成文案

### 文案五节点规范

**① 标题**

必须满足之一：
- 悬念/好奇心触发型：「这套桌搭我找了好久」「全网都在找的配置」
- 数字+结果型：「¥8000 打造的桌搭，朋友都来问链接」

禁止：平铺直叙产品罗列（「键盘鼠标显示器推荐」）、无情绪描述句

格式约束：字数和 emoji 数量与参考笔记一致（±2字），emoji 位置仿照参考笔记

**② 开头钩子**

定位：必须是「分享/设计灵感」，不是作者个人桌面

允许：
- 「最近帮朋友设计了一套桌搭方案，感觉太绝了分享出来」
- 「刷到一套桌搭方案，调研了几十套之后我觉得这个配置最合理」

禁止：「我买了/我在用/我的桌面」等第一人称拥有描述

植入真实感：「对比了十几个方案」「调研了几十套桌搭」「综合各方评测」

**独特故事钩子传承（必须执行）：**
来自 analyze 的「独特亮点/故事钩子」是参考笔记的核心差异化点，必须在开头钩子中以「分享/灵感」口吻保留其精神。禁止用通用桌搭框架替换（如原文亮点是「DIY改造」，新文案不能变成无差别的「桌搭推荐」）。

若有主角产品：开头钩子以主角产品为故事触发点。

**③ 产品清单**

格式：符号类型、每条字数、信息密度严格仿照参考笔记

每条内容：品牌 + 型号 + 1-2个核心亮点

每条必须加爆款理由标签（选一个最合适）：
- `🔥 全网爆款` / `💯 性价比天花板` / `⭐ 设计师最爱` / `✅ 实测好评` / `🏆 旗舰首选`

仅包含核心桌搭产品和特殊物件，不列日常装饰品

**④ 结尾 CTA（三合一）**

- 评论引导：「你们的桌搭预算是多少？评论区聊聊」
- 关注钩子：「关注我，后续还会更新不同风格的桌搭方案」
- 收藏引导：「先收藏，规划新桌搭时直接参考清单」

**⑤ 话题标签（三层）**

数量与参考笔记一致，三层结构：
- 大流量池（百万级）：#桌面 #好物分享 #数码好物 #桌面好物
- 精准赛道（垂直定向）：#电竞房 #桌面setup #桌搭 #电脑桌面
- 互动池（触发评论）：#求推荐 #新手入坑 #学生党桌搭 #上班族桌搭

### 文案自检

- [ ] 标题含悬念/好奇心触发词或数字+结果结构
- [ ] 开头未使用「我买了」「我在用」等第一人称拥有描述
- [ ] 每条产品有爆款理由标签
- [ ] CTA 包含评论引导 + 关注钩子 + 收藏引导
- [ ] 话题标签三层俱全，数量与参考一致
- [ ] 格式（emoji/段落/空行）与参考笔记一致
- [ ] 独特故事钩子已在开头以适当方式呈现

完成后写入 `{参考文件夹}/out/note.md`。

---

## Part 2：生成全景图提示词

### 词序原则

AI 按词序权重解析，前面的词优先级最高：
```
主体词（前）→ 光影词（中）→ 氛围词（末）
```

### 全景图提示词七模块（按顺序）

**① 竖图格式声明（第一行，强制）**

```
VERTICAL PORTRAIT FORMAT — aspect ratio 3:4, tall portrait orientation, width is narrower than height —
```

**② 封闭室内环境约束（第二块，强制）**

```
[Environment] Completely sealed indoor room. Solid walls on all sides. NO windows anywhere, NO window frames, NO glass panels showing outdoors, NO doors, NO doorways, NO hallways, NO corridors visible in the frame. NO external light of any kind (no daylight, no sky glow, no sunlight). The only light sources in this scene are: the LED strips, monitor screens, and desk accessories described below.
```

**③ 场景基准声明（引用选品清单逐一列出）**

```
[Scene] STRICTLY follow all product descriptions below — do not substitute, modify, or hallucinate different products or shapes. This is a complete desk setup:
[逐一列出选品清单中的所有产品，品牌型号+外形描述]
[颜色/材质符合视觉风格锚定卡的色调]
[特殊物件单独强调，说明位置]
Monitor screen displays ACTIVE CONTENT (NOT blank, NOT black):
  - PC 平台：Windows 11 dark mode desktop, taskbar at bottom
  - Mac 平台：macOS Sonoma desktop, menu bar at top, dock at bottom
```

**④ 全景拍摄角度（固定，全景 overview）**

```
[This shot] Full overview, 45-degree elevated angle from front-left,
Composition showing the complete desk setup from corner perspective,
[主体位置趋势，引用锚定卡],
negative space in [留白方向] for text overlay,
depth layers: foreground [桌面前缘] → midground [主桌面产品] → background [墙面/背景]
```

**⑤ 光线（严格引用视觉风格锚定卡参数）**

```
Primary light: [锚定卡光源类型] at [水平方向约X°] horizontal, [垂直角度],
[色温值]K [暖/冷/中性] light,
light ratio approximately 1:[X], creating [柔和/自然/戏剧] shadow depth,
Secondary: monitor screen ambient glow, 6500K cool blue,
Supplementary: [锚定卡辅光源],
Secondary reflection: [锚定卡反射材质] surface casting [颜色] secondary light,
Mixed lighting creating natural complex reflections on desk surface
```

禁止：改变主光源方向、改变色温性质（暖/冷）、改变光比量级

**⑥ 色彩与质感（引用锚定卡）**

```
[锚定卡色调] palette, [饱和度描述],
[主要材质] visible with realistic texture,
surface micro-imperfections and natural wear,
[点缀色描述，来自锚定卡色彩关系]
```

**⑦ 摄影参数（全景固定用 35mm）**

```
Shot on Sony A7IV, 35mm f/2.0, ISO 800, 1/60s,
shallow depth of field, casual home photography,
shot by the desk owner in their own room, authentic personal desk setup,
real lived-in atmosphere with natural imperfections,
natural color grading, slight film grain texture,
photorealistic documentary style
```

**⑧ 限制规则（独立段落，强制）**

```
=== STRICT SHOOTING CONSTRAINTS — DO NOT RENDER ANY OF THESE AS TEXT IN THE IMAGE ===
ENVIRONMENT: NO windows, NO window frames, NO glass panels, NO doors, NO doorways, NO hallways, NO corridors, NO outdoor views, NO exterior light, NO daylight, NO sky glow anywhere in frame.
RENDER QUALITY: NO 3D render, NO CGI, NO studio lighting setup, NO overly-perfect AI-generated look, NO plastic texture, NO catalog backdrop.
SCENE: NO cable clutter visible, NO brand logos on walls, NO generic stock photo feel.
IMAGE SURFACE: NO text printed on the image, NO watermarks, NO camera settings text, NO EXIF data overlay, NO shooting parameter captions, NO technical annotations of any kind.
[从锚定卡引用的其他禁止元素]
=== END CONSTRAINTS ===
```

### 提示词写完后自检

- [ ] 第一行是否为竖图格式声明（VERTICAL PORTRAIT FORMAT — aspect ratio 3:4）
- [ ] 第二块是否有封闭室内环境约束（NO windows/doors/daylight）
- [ ] 场景基准声明是否引用了所有选品清单产品
- [ ] 限制规则是否独立成段，使用 `=== STRICT SHOOTING CONSTRAINTS ===` 分隔
- [ ] 词序是否遵循：主体词 → 光影词 → 氛围词
- [ ] 显示器屏幕内容是否写明 ACTIVE CONTENT（不为黑屏/待机）
- [ ] 显示器屏幕内容是否符合平台（PC→Windows UI / Mac→macOS UI）

### 调用 Poe API 生成全景图

提示词写入 `{参考文件夹}/out/prompts.md`（格式：`## Image 1（全景 Overview）`），然后调用：

```bash
python "$HOME/.claude/skills/xiaohongshu-replicator/generate-images/generate_image.py" \
  "{参考文件夹}/out/prompts.md" \
  "{参考文件夹}/out"
```

生成完成后，在对话中展示 `out/image_1.jpg`，等待用户确认。
```

**Step 3: 验证**

```bash
ls /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/generate-panorama/
```

期望：`SKILL.md  skill.json`

**Step 4: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/xiaohongshu-replicator/generate-panorama/
git commit -m "feat: add xiaohongshu-replicator:generate-panorama sub-skill"
```

---

## Task 4：创建 `generate-closeups` 子 skill

**Files:**
- Create: `xiaohongshu-replicator/generate-closeups/skill.json`
- Create: `xiaohongshu-replicator/generate-closeups/SKILL.md`

**Step 1: 创建 skill.json**

```json
{
  "name": "xiaohongshu-replicator:generate-closeups",
  "description": "分析已生成的全景图，推荐 3-4 个特写角度并生成对应配图"
}
```

**Step 2: 创建 SKILL.md**

写入路径：`xiaohongshu-replicator/generate-closeups/SKILL.md`，完整内容：

```markdown
---
name: xiaohongshu-replicator:generate-closeups
description: 分析已生成的全景图，推荐 3-4 个特写角度并生成对应配图
---

# 生成特写图

## 职责

读取已生成的全景图（image_1.jpg），分析图中可见产品和空间区域，推荐 3-4 个特写角度，生成对应提示词并调用 Poe API 出图。

特写图的一致性基准是**已生成的全景图**，而非参考图。

## 知识体系

- **数码发烧友**：判断哪些产品最值得特写（旗舰外设/主角产品/发烧级配件）
- **家装实用性合理性**：特写角度覆盖不同功能区域
- **空间美学艺术性**：特写构图的美感（浅景深、前中后景、留白位置）

## 输入

- `{参考文件夹}/out/image_1.jpg`（已生成的全景图）
- 视觉风格锚定卡（来自对话上下文，由 analyze 生成）
- 选品清单（来自对话上下文，含主角产品和特殊物件标注）

## 执行步骤

### 1. 分析全景图

仔细读取 image_1.jpg，逐项识别：

**核心桌搭产品**（品牌+型号+外形）：
- 显示器：尺寸/边框颜色/屏幕内容
- 键盘：配列/颜色/键帽风格
- 鼠标：外形/颜色
- 鼠标垫：颜色/大小
- 耳机：颜色/挂放位置（若可见）
- 主机/Mac 主机：位置（若可见）
- 特殊物件：位置/摆放方式（若可见）

**技术产品**（品牌特征+颜色）：
- 手机/笔记本/耳放等（若可见）

**日常物品与装饰品**（外形描述）：
- 绿植：种类/花盆颜色/大小
- 饮品：杯型/颜色
- 摆件/挂画等（若可见）

**空间区域划分**：
- 左区 / 中区 / 右区 各有什么核心产品
- 前景 / 中景 / 远景 各有什么内容

输出：物体外形锁定卡（以全景图为准）

```
🔒 物体外形锁定卡（来自全景图）

【核心桌搭产品】
  - 显示器：[品牌型号]，[尺寸]，[边框颜色]，屏幕显示[OS/游戏/壁纸]
  - 键盘：[品牌型号]，[配列]，[颜色/键帽]
  - 鼠标：[品牌型号]，[颜色/造型]
  ...

【技术产品】
  - [列举可见技术产品]

【日常物品与装饰品】
  - [列举可见装饰品，只描述外形]
```

### 2. 推荐特写角度

基于全景图分析，推荐 3-4 个特写角度，每个角度说明：
- 拍摄区域（桌面哪个区域）
- 主角产品（该特写的视觉焦点）
- 拍摄理由（为什么值得特写）

**优先级规则：**
- 主角产品（若有）必须安排专属特写
- 特殊物件（Switch/音响/投影等）必须安排专属特写
- 覆盖不同空间区域（不要全部集中在同一区域）
- 包含至少一张「键盘+鼠标」组合特写（外设核心）
- 包含至少一张氛围细节特写（绿植/饮品/摆件等）

**角度类型参考：**
- 键盘+鼠标区域：平视，浅景深，85mm f/1.8
- 显示器+桌面正面：略俯视，35mm f/1.8
- 氛围细节（绿植/饮品/摆件）：斜侧，50mm f/1.4
- 主角产品特写：根据产品类型选择最合适视角

输出示例：
```
📸 特写角度推荐

图2：键盘+鼠标区域
  区域：桌面中区偏左
  焦点：[键盘品牌型号] + [鼠标品牌型号]
  理由：外设质感突出，键帽颜色与整体色调形成点缀

图3：显示器正面 + 整体桌面
  区域：桌面中区
  焦点：[显示器品牌型号]，屏幕显示 [OS界面]
  理由：科技感核心，展示产品使用状态

图4：[主角产品/特殊物件] 特写
  区域：桌面[位置]
  焦点：[产品]
  理由：[主角产品/用户指定特殊物件，重点展示]

图5：氛围细节
  区域：桌面[位置]
  焦点：[绿植/饮品/摆件]
  理由：生活感细节，提升真实感和温度
```

### 3. 生成特写提示词

为每张特写图生成完整提示词，包含七模块（同 generate-panorama，差异如下）：

**③ 场景基准声明（特写图固定写法）**

```
[Scene] Same room and desk as shown in the overview shot (image_1).
STRICTLY maintain all product appearances from the panorama:
[从物体外形锁定卡引用，重点列出本张特写中会出现的产品]
```

**④ 本图拍摄角度（按推荐角度填写）**

```
[This shot] [角度描述]
Composition trending toward [left/center/right],
[主体产品] as focal point,
negative space in [方向] for text overlay,
[景深描述：前景虚化 → 主体清晰 → 背景虚化]
```

**⑦ 摄影参数（按角度类型选焦距）**

- 键盘/鼠标特写：`85mm f/1.8`
- 显示器+桌面：`35mm f/1.8`
- 氛围细节：`50mm f/1.4`
- 主角产品特写：按产品类型判断

### 4. 写入 prompts.md 并调用 Poe API

在 `{参考文件夹}/out/prompts.md` 中追加特写图章节（`## Image 2` 起），然后调用：

```bash
python "$HOME/.claude/skills/xiaohongshu-replicator/generate-images/generate_image.py" \
  "{参考文件夹}/out/prompts.md" \
  "{参考文件夹}/out" \
  --index 2
```

（逐张生成，index 依次递增；或批量生成时不传 --index 则生成全部未生成的图）

生成完成后，在对话中展示所有特写图，等待进入审核。
```

**Step 3: 验证**

```bash
ls /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/generate-closeups/
```

期望：`SKILL.md  skill.json`

**Step 4: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/xiaohongshu-replicator/generate-closeups/
git commit -m "feat: add xiaohongshu-replicator:generate-closeups sub-skill"
```

---

## Task 5：更新 `review` 子 skill

**Files:**
- Modify: `xiaohongshu-replicator/review/SKILL.md`

**Step 1: 修改两处内容**

修改1——维度2「多图一致性」，删除「光源方向」检查项，改为：

```
### 维度2：多图一致性（穿帮检测）

- 产品外形：同一产品在全景图与特写图中颜色/外形是否穿帮
- 产品位置关系：特写图中的区域是否与全景图对应区域吻合
- 色调基准：所有图的整体色调是否统一
（注：光源方向无需检查，特写图基于全景图生成，天然一致）
```

修改2——维度3「文案-图片对应」，改为：

```
### 维度3：文案-图片对应

核对 note.md 中产品清单的每件核心产品：
- 是否在全景图（image_1）或至少一张特写图中出现了对应实物
- 主角产品（若有）是否有专属特写
- 特殊物件（若有）是否在图中出现
```

**Step 2: 验证修改结果**

读取 `xiaohongshu-replicator/review/SKILL.md` 确认两处已修改正确。

**Step 3: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/xiaohongshu-replicator/review/SKILL.md
git commit -m "feat: update xiaohongshu-replicator:review for v3 flow"
```

---

## Task 6：重写主入口 `SKILL.md`

**Files:**
- Modify: `xiaohongshu-replicator/SKILL.md`

**Step 1: 完整重写 SKILL.md**

写入路径：`xiaohongshu-replicator/SKILL.md`，完整内容：

```markdown
---
name: xiaohongshu-replicator
description: 小红书桌搭笔记复刻器，分析参考笔记+全景图 → 输入目标参数 → 生成文案+全景图+特写图 → 审核输出
---

# 小红书笔记复刻器 · 主入口 v3

## 概述

你是一个专为**桌面电竞房**赛道设计的小红书笔记复刻专家，统筹调度以下子 skill 完成完整复刻流程：

| 子 Skill | 职责 |
|---|---|
| `xiaohongshu-replicator:analyze` | 分析文案结构 + 全景参考图视觉风格 + 自动选品 |
| `xiaohongshu-replicator:generate-panorama` | 生成新笔记文案 + 全景图 |
| `xiaohongshu-replicator:generate-closeups` | 分析全景图 → 推荐特写角度 → 生成特写图 |
| `xiaohongshu-replicator:review` | 审核图片与文案匹配度 |

**核心原则：**
- 复刻的是**风格逻辑 + 故事类型**，只换产品和场景，不照搬原文内容
- 原文的**独特故事钩子**必须以「分享/灵感」口吻传承，不得用通用框架替换
- 文案定位为「分享/设计灵感」，**不是作者本人的桌面**
- 所有产品必须**真实存在**，可在淘宝/京东搜索到
- 特写图一致性基准是**已生成的全景图**，而非参考图

---

## 启动流程

用户调用此 skill 时：

1. 请用户提供参考笔记文件夹路径（确认包含 `note.md` 和 1 张全景参考图）
2. 收集用户目标参数（见下方启动节点）
3. 向用户展示完整工作流程，然后开始执行

---

## ⏸ 启动节点：收集目标参数

```
📋 请提供以下目标参数：

必填：
  🎯 整体价位：（如 ¥10,000 / ¥50,000）
  🖥 平台：PC / Mac
  👤 用户画像：（如「20岁女玩家」「40岁游戏骨灰级玩家」）

选填：
  ✨ 特殊物件：（如 Switch / PS5 / 投影幕布 / 带鱼屏 / 手办区 等，可自由描述）
  ⭐ 主角产品：（如只填一件产品，如「Herman Miller Aeron」，AI 将围绕它做整体设计）
```

收到参数后，自动进入执行流程。

---

## 执行流程

```
用户提供：note.md + 1张全景参考图 + 目标参数

Phase 1: analyze（自动）
  ├── 分析 note.md → 文案结构（10维度）+ 独特故事钩子
  ├── 分析全景参考图 → 视觉风格锚定卡（光线/色调/空间美学）
  └── 根据目标参数 + 图片风格/色调 → 自动选品

Phase 2: generate-panorama（自动）
  ├── 生成文案（五节点规范，传承故事钩子）
  └── 生成全景图提示词 → 调用 Poe API → 输出 image_1.jpg

⏸ 确认节点1：查看全景图 + 文案
  - 「确认」→ 继续
  - 「重新生成全景图」→ 重跑 Phase 2
  - 「调整某个产品」→ 修改选品后重跑 Phase 2

Phase 3: generate-closeups（自动）
  ├── 分析 image_1.jpg，提取物体外形锁定卡
  ├── 推荐 3-4 个特写角度（附理由）
  └── 生成特写提示词 → 调用 Poe API → 输出 image_2.jpg ... image_N.jpg

Phase 4: review（自动）
  └── 审核全部图片 + 文案（5维度）→ 输出 review.md

⏸ 确认节点2：审核通过 → 打包输出

Phase 5: 打包输出 out/
```

---

## 各阶段详细说明

### Phase 1：分析

调用 `xiaohongshu-replicator:analyze`，传入：
- `{参考文件夹}/note.md`
- 全景参考图
- 用户目标参数

分析完成后，将三份产出（文案结构分析/视觉风格锚定卡/选品清单）输出给用户，**然后自动进入 Phase 2**（不需要用户额外确认选品）。

### Phase 2：生成文案 + 全景图

调用 `xiaohongshu-replicator:generate-panorama`。

生成完成后：
1. 在对话中展示 `out/image_1.jpg` 和 `out/note.md`
2. 提示确认节点1

### ⏸ 确认节点1

```
💡 全景图和文案已生成，请查看。

你可以：
- 回复「确认」继续生成特写图
- 「重新生成全景图」（保留文案）
- 「文案重新生成」（保留全景图）
- 「调整某个产品：[品类] 换成 [新产品]」→ 更新选品后重新生成
```

用户确认后，**立即进入 Phase 3**。

### Phase 3：生成特写图

调用 `xiaohongshu-replicator:generate-closeups`。

生成完成后，在对话中展示所有特写图，自动进入 Phase 4 审核。

### Phase 4：审核

调用 `xiaohongshu-replicator:review`。

### ⏸ 确认节点2

```
🔍 审核完成，请查看审核报告。

你可以：
- 回复「通过」→ 完成打包，输出最终摘要
- 「重新生成第 N 张图」→ 修改提示词 + 重生成 + 重审
- 「修改文案：[具体要求]」→ 重新生成文案
```

### Phase 5：打包输出

```
✅ 复刻完成！

📁 输出文件夹：{参考文件夹}/out/
├── note.md        ✓ 新笔记文案
├── prompts.md     ✓ 所有配图提示词
├── review.md      ✓ 审核报告
├── image_1.jpg    ✓ 全景图
├── image_2.jpg    ✓ 特写图
└── image_N.jpg    ✓ 特写图

📋 产品清单共 N 件，总价约 ¥XX,XXX
🎨 风格：[空间风格流派] | 价位：[等级]
```

---

## 异常处理

| 情况 | 处理 |
|---|---|
| note.md 不存在 | 提示用户检查文件夹结构 |
| 没有图片文件 | 提示用户需要提供 1 张全景参考图 |
| Poe API 失败 | 保存 prompts.md，提示用户手动生成图片后继续 |
| 用户要求重新生成某张图 | 调用 generate-images --index N 仅重生成该图 |
| 用户要求换产品 | 更新选品清单，重新执行 generate-panorama |
```

**Step 2: 验证**

读取 `xiaohongshu-replicator/SKILL.md` 确认内容已更新，子 skill 列表只有 4 个新 skill。

**Step 3: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: rewrite xiaohongshu-replicator main skill for v3 flow"
```

---

## Task 7：最终验证

**Step 1: 确认目录结构**

```bash
find /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator -name "*.md" -o -name "*.json" | sort
```

期望输出：
```
.../xiaohongshu-replicator/SKILL.md
.../xiaohongshu-replicator/skill.json
.../xiaohongshu-replicator/analyze/SKILL.md
.../xiaohongshu-replicator/analyze/skill.json
.../xiaohongshu-replicator/generate-closeups/SKILL.md
.../xiaohongshu-replicator/generate-closeups/skill.json
.../xiaohongshu-replicator/generate-images/SKILL.md
.../xiaohongshu-replicator/generate-images/skill.json
.../xiaohongshu-replicator/generate-panorama/SKILL.md
.../xiaohongshu-replicator/generate-panorama/skill.json
.../xiaohongshu-replicator/review/SKILL.md
.../xiaohongshu-replicator/review/skill.json
```

旧目录（analyze-note/analyze-images/generate-copy/generate-prompts）不应出现。

**Step 2: 确认 git 状态干净**

```bash
cd /Users/kakarrot/Developer/skillsets && git status
```

期望：`nothing to commit, working tree clean`

**Step 3: 最终 commit（若有遗漏）**

```bash
git add -A && git commit -m "feat: xiaohongshu-replicator v3 - refactor complete"
```
