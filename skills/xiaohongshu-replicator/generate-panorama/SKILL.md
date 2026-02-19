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
- （可选）Active Style DNA：`/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md`
  - 若文件存在，在生成全景图提示词前读取，作为视觉底座叠加
  - 优先级：用户本次目标参数 > active-style-dna > 默认规则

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

### 前置：读取 Style DNA 底座

在生成提示词前，执行：
```bash
cat "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md" 2>/dev/null
```

若文件存在且有内容：
- 将 style-dna.md 中的「技术真实感」参数叠加到第⑦模块摄影参数
- 将「光线系统」参数叠加到第⑤模块（若与视觉风格锚定卡冲突，以锚定卡为准）
- 将「禁止元素」追加到第⑧模块限制规则
- 将「标配物件」在选品时作为优先参考（已在选品清单中的无需重复，可用于补充氛围物）

若文件不存在：跳过，使用默认参数继续。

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
