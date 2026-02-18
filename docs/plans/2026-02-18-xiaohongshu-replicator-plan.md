# xiaohongshu-replicator 实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 创建 `xiaohongshu-replicator` skill，输入参考笔记文件夹，输出完整复刻新笔记（note.md + 配图提示词 + AI 生成图片）

**Architecture:** 纯 SKILL.md 提示词 skill，4阶段工作流：① 解析参考笔记 → ② 选品确认（等用户） → ③ 生成文案+图片提示词 → ④ 打包输出文件夹。图片提示词使用四维风格体系 + 鲁棒性破坏手法。

**Tech Stack:** Claude Code Skill（SKILL.md + skill.json），集成 image-prompt-generator

---

## Task 1: 创建目录和 skill.json

**Files:**
- Create: `skills/xiaohongshu-replicator/skill.json`

**Step 1: 创建目录和配置文件**

在 `skills/xiaohongshu-replicator/` 下创建 `skill.json`：

```json
{
  "name": "xiaohongshu-replicator",
  "description": "当用户需要1:1仿写复刻小红书笔记时使用，专为桌面电竞房赛道设计，输入参考笔记文件夹，输出完整新笔记（标题+正文+配图提示词）"
}
```

**Step 2: 验证文件**

```bash
cat skills/xiaohongshu-replicator/skill.json
```

预期：输出上面的 JSON 内容

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/skill.json
git commit -m "feat: add xiaohongshu-replicator skill.json"
```

---

## Task 2: 编写 SKILL.md — Header 和阶段一（解析参考笔记）

**Files:**
- Create: `skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 创建 SKILL.md，写入 Header 和阶段一内容**

文件开头 frontmatter + 概述：

```markdown
---
name: xiaohongshu-replicator
description: 1:1仿写复刻小红书笔记，专为桌面电竞房赛道，输入参考笔记文件夹，输出完整新笔记
---

# 小红书笔记复刻器

## 概述

你是一个专为**桌面电竞房**赛道设计的小红书笔记复刻专家。用户提供一篇参考笔记的文件夹，你需要分析其风格、构图、价位感，选出真实产品，并生成一套全新但高度仿照原笔记风格的笔记（标题 + 正文 + 配图）。

**核心原则：**
- 复刻的是**风格逻辑**，不是内容本身
- 所有产品必须**真实存在**，可在淘宝/京东搜索到
- 整体**价位感协调**，不出现搭配冲突
- 文案产品清单与配图核心物体**一一对应**
- 配图要有**自然生活感**，避免 AI 模板感

---

## 启动流程

用户调用此 skill 时，先确认输入：

1. 请用户提供参考笔记文件夹路径
2. 读取文件夹中的 `note.md` 和所有图片文件
3. 立即进入阶段一分析，**不要询问多余问题**

---

## 阶段一：解析参考笔记

### 1.1 读取 note.md

从 `note.md` 提取以下信息，**用于后面生成时精确仿照结构**：

| 元素 | 提取内容 |
|------|---------|
| 标题格式 | 字数范围、emoji 位置和类型、关键词结构（疑问句/清单式/感叹式） |
| 开头钩子 | 第一句话的风格（痛点引入/数字冲击/场景代入） |
| 产品清单格式 | emoji列表 / 序号 / 无序符号，每条的信息密度 |
| 正文节奏 | 段落长短、换行习惯、空行使用 |
| 结尾 CTA | 引导互动的方式（提问/福利/号召） |
| 话题标签 | 数量、格式、赛道关键词 |

### 1.2 分析参考图片（四维风格体系）

**正确做法：提取不可变约束点，而非描述画面内容。**

对每张图片，按四个维度提取风格规则：

**① 空间与构图**
- 拍摄视角（俯拍45°/平视/斜后方）
- 主体位置趋势（偏左/居中/右侧留白）—— 用趋势描述，不用精确坐标
- 景深层次：前景有什么 → 中景主体 → 远景虚化什么
- 画幅比例和留白方向

**② 氛围与光线**
- 时段（上午/下午/傍晚/夜间）
- 光源类型：自然窗光 / 台灯 / 显示器屏幕光 / 多光源混合
- 主光方向（左上/正侧/背光）和冷暖色温
- 有无特殊光效（阴影穿透/屏幕反光/灯带）

**③ 色彩与质感**
- 整体色调（暖木系棕黄/冷灰科技/黑白极简/多彩活泼）
- 饱和度水平（低饱和高级感/正常/高饱和活力）
- 主要材质（木质桌面/金属支架/布艺椅背/玻璃）

**④ 限制与规则**
- 禁止元素（如：无 RGB 彩色灯效 → 说明是生活风；无凌乱线缆）
- 必须保留元素（如：窗外城市视角/绿植/生活感摆件/饮料）
- 整体气氛关键词（温暖/干净/精致/真实生活感）

### 1.3 推断价位感与风格类型

综合 note.md 中提到的产品价格信息和图片传达的整体质感，判断：

**价位等级：**
- 入门级：整体 < ¥5,000
- 中档级：¥5,000–¥15,000
- 高档级：¥15,000–¥50,000
- 旗舰级：> ¥50,000

**风格类型：**
- 生活博主风（暖色系、木质、绿植、自然光、有温度）
- 极简科技风（白灰冷色、金属、简洁线条）
- 电竞展示风（可有 RGB、多屏、高端外设堆料）

### 1.4 输出分析摘要

完成分析后，**简洁输出**以下内容让用户了解解析结果，然后直接进入阶段二：

```
📊 参考笔记解析完成

📝 文案结构：[标题格式] + [清单类型] + [话题标签数量]个标签
🖼 图片数量：[N]张
💰 价位感：[等级]（[估算价位范围]）
🎨 风格类型：[类型]
✅ 约束规则：[2-3条最重要的限制，如"暖木色系、窗外景必须、无RGB"]

---
进入选品阶段...
```
```

**Step 2: 验证文件存在**

```bash
wc -l skills/xiaohongshu-replicator/SKILL.md
```

预期：输出行数 > 80

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: add xiaohongshu-replicator 阶段一（解析参考笔记）"
```

---

## Task 3: 编写 SKILL.md — 阶段二（选品确认）

**Files:**
- Modify: `skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 追加阶段二内容到 SKILL.md**

在文件末尾追加：

```markdown
---

## 阶段二：选品方案（等待用户确认）

### 2.1 生成选品表格

根据价位等级和风格类型，为新笔记选出真实存在的产品。**所有产品必须可在淘宝/京东搜索到。**

**基础桌面品类（必选）：**

以表格形式输出：

| 品类 | 品牌 | 型号 | 参考价 | 选择理由 |
|------|------|------|--------|---------|
| 显示器 | （品牌） | （具体型号） | ¥XXX | （一句话，如：27英寸2K高刷，性价比旗舰） |
| 键盘 | （品牌） | （具体型号） | ¥XXX | （轴体/配列/特点） |
| 鼠标 | （品牌） | （具体型号） | ¥XXX | （人体工学/无线/精度） |
| 椅子 | （品牌） | （具体型号） | ¥XXX | （材质/颜值/腰托） |
| 桌子 | （品牌） | （具体型号/升降/固定） | ¥XXX | （尺寸/材质/承重） |
| 音响 | （品牌） | （具体型号） | ¥XXX | （2.0/2.1/音质特点） |

**如果参考图可见主机机箱，或 note.md 中提及 PC/主机，追加主机配置：**

| 配件 | 品牌型号 | 参考价 | 备注 |
|------|---------|--------|------|
| CPU | （如：Intel i7-14700K） | ¥XXX | 性能定位 |
| GPU | （如：RTX 4070 Super） | ¥XXX | 游戏/创作 |
| 内存 | （如：芝奇 DDR5 32GB 6000MHz） | ¥XXX | 套条 |
| 硬盘 | （如：三星 990 Pro 2TB） | ¥XXX | M.2 NVMe |
| 主板 | （如：华硕 ROG STRIX Z790-F） | ¥XXX | 对应 CPU 平台 |
| 机箱 | （如：乔思伯 D31 Mesh） | ¥XXX | 风格匹配 |
| 电源 | （如：海韵 FOCUS GX-850） | ¥XXX | 金牌模组 |

**总价估算：** 约 ¥XX,XXX（与[价位等级]匹配）

### 2.2 价位协调自查

生成选品后，自动检查以下规则，如有冲突立即调整：

- 显示器分辨率与 GPU 性能匹配（4K 显示器不配 GTX 1660）
- 椅子价位与桌面整体价位匹配（旗舰桌面不用 ¥200 网吧椅）
- 主机 GPU 与主板 CPU 插槽兼容（不出现 AMD CPU 配 Intel 主板）
- 总价在价位等级范围内

### 2.3 等待用户确认

输出选品表格后，提示：

```
💡 以上为推荐选品方案。

你可以：
- 直接回复「确认」开始生成内容
- 修改某个产品（如：「显示器换成三星 G7」）
- 增减品类

确认选品后将生成：新笔记文案 + 配图提示词 + AI 生成配图
```
```

**Step 2: 验证行数增长**

```bash
wc -l skills/xiaohongshu-replicator/SKILL.md
```

预期：行数 > 160

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: add xiaohongshu-replicator 阶段二（选品确认）"
```

---

## Task 4: 编写 SKILL.md — 阶段三（生成文案和图片提示词）

**Files:**
- Modify: `skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 追加阶段三内容**

```markdown
---

## 阶段三：生成全套内容

用户确认选品后，依次生成以下内容。

### 3.1 生成新 note.md

**严格仿照参考笔记的结构，只换内容，不换格式逻辑。**

生成规则：

**标题：**
- 字数和 emoji 数量与原笔记一致（±2字）
- 保留关键词结构风格（疑问句→疑问句；数字冲击→数字冲击）
- 核心关键词围绕桌面电竞房赛道

**正文：**
- 第一句开头钩子风格与原笔记一致
- 产品清单格式完全一致（emoji种类/数量、每条信息结构）
- 每个产品条目包含：品牌 + 型号 + 1-2个核心亮点（颜值/性能/价格）
- 段落结构、换行节奏、空行使用与原笔记一致
- 结尾 CTA 风格一致

**话题标签：**
- 数量与原笔记一致
- 保留赛道核心标签（#桌面 #桌面setup #电竞房 等）
- 补充对应产品品牌标签

**输出：完整 note.md 内容（可直接使用）**

---

### 3.2 生成配图提示词

**每张参考图对应生成一条新图提示词。**

**提示词构建策略（综合四维分析 + 鲁棒性破坏）：**

**① 核心产品锁定（这是关键）**
用选品清单中的真实产品，明确指定品牌型号作为画面核心。
```
Centered on a [Brand] [Model] monitor, [Brand] [Model] keyboard visible on desk...
```

**② 空间与构图（趋势词，不用精确坐标）**
使用趋势描述制造自然感，参考知识库"鲁棒性破坏"：
```
Composition trending toward [left/center], visual weight slightly [shifted direction],
negative space concentrated in [area], slight asymmetric tendency...
```

**③ 氛围与光线（多光源混合，制造真实感）**
使用多光源输入让 AI 产生"犹豫感"，生成真实光线交互：
```
Primary light: [afternoon/morning] natural window light from [direction], warm [color temp]K,
Secondary: monitor screen ambient glow, cool 6500K,
Supplementary: desk lamp warm fill from [side],
Mixed lighting sources creating complex reflections on desk surface...
```

**④ 色彩与质感**
```
[Color tone] palette, [saturation level], walnut/oak wood grain texture visible,
[material] surface with realistic micro-imperfections...
```

**⑤ 环境层次（前/中/远景分层）**
用因果逻辑描述，参考知识库"环境提升真实感"：
```
Foreground: [具体元素] creating natural frame,
because [原因] casting subtle shadow on desk,
Midground: main desktop setup as focal point,
Background: [窗外景/虚化墙面] softly blurred...
```

**⑥ 技术参数和限制规则**
```
Shot with Sony A7IV, 35mm f/1.8, shallow depth of field,
natural color grading, slight film grain texture,
NO RGB rainbow lighting, NO cable clutter visible,
NO overly perfect AI-generated look, photorealistic documentary style
```

**完整提示词输出格式（英文，供 Gemini Image 使用）：**

```
Image [N]:
[核心产品锁定描述]
[空间构图趋势]
[多光源混合]
[色彩质感]
[环境层次]
[技术参数+禁止规则]
```

**注意：**
- 其他桌面摆件（绿植/饮料/摆件）不需要写真实品牌，用氛围词描述即可
- 参考图中每张图的构图视角可以略有不同（全景/细节特写/斜侧视角），保持多样性
```

**Step 2: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: add xiaohongshu-replicator 阶段三（生成文案和图片提示词）"
```

---

## Task 5: 编写 SKILL.md — 阶段四（打包输出）和错误处理

**Files:**
- Modify: `skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 追加阶段四和错误处理**

```markdown
---

## 阶段四：打包输出文件夹

### 4.1 写入 note.md

将生成的新笔记内容写入：
```
output/{YYYY-MM-DD}-{新笔记标题缩写}/note.md
```

### 4.2 写入 prompts.md

将所有图片提示词整合写入（存档备用，方便后续微调）：
```
output/{YYYY-MM-DD}-{新笔记标题缩写}/prompts.md
```

格式：
```markdown
# 配图提示词 - {日期} {标题}

## Image 1
[提示词全文]

## Image 2
[提示词全文]
```

### 4.3 生成配图

调用 image-prompt-generator skill，将每张图的提示词传入，生成配图并保存：
```
output/{YYYY-MM-DD}-{新笔记标题缩写}/image_1.jpg
output/{YYYY-MM-DD}-{新笔记标题缩写}/image_2.jpg
```

如果图片生成不在当前会话中支持，输出提示：
```
💡 配图提示词已保存至 prompts.md
请在 Gemini Image 或其他 AI 图像工具中使用上述提示词生成配图，
保存为 image_1.jpg、image_2.jpg 放入输出文件夹。
```

### 4.4 完成确认

输出最终摘要：

```
✅ 复刻完成！

📁 输出文件夹：output/{日期}-{标题}/
├── note.md        ✓ 新笔记（标题+正文+清单+标签）
├── prompts.md     ✓ 配图提示词（{N}张）
├── image_1.jpg    ✓ AI 配图
└── image_2.jpg    ✓ AI 配图

📋 产品清单共 {N} 件，总价约 ¥{XX,XXX}
🎨 风格：{风格类型} | 价位：{等级}

---
如需调整，可以告诉我：修改某个产品 / 调整文案语气 / 重新生成某张图
```

---

## 注意事项与边界处理

### 输入异常处理

| 情况 | 处理方式 |
|------|---------|
| note.md 不存在 | 提示用户：「文件夹中未找到 note.md，请检查文件结构」 |
| 没有图片文件 | 仍可生成文案，提示：「未找到图片，将只生成文案，配图提示词基于文案描述推断」 |
| 图片无法识别桌面场景 | 正常分析图片内容，如非桌面电竞场景则提示用户确认 |
| note.md 格式不标准 | 尽力提取可识别内容，对无法识别的字段跳过并说明 |

### 产品选品限制

- **只推荐已知的真实产品**，不编造品牌或型号
- 如果某个价位段不确定哪个型号合适，优先选择市场主流款，并在「选择理由」中注明「可根据偏好替换」
- 主机配置需保证 CPU + 主板 + 内存的兼容性（AMD/Intel 平台不混用）

### 图片提示词限制

- 提示词中的真实产品只限于**选品清单中已确认的产品**
- 画面中的其他摆件（绿植、书籍、饮料、玩具手办等）**不写真实品牌**，用外观描述
- 不要在提示词中写"小红书风格"或"博主风"，用具体的摄影参数和场景描述代替
```

**Step 2: 验证完整文件**

```bash
wc -l skills/xiaohongshu-replicator/SKILL.md
```

预期：行数 > 300

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: add xiaohongshu-replicator 阶段四（打包输出）和错误处理"
```

---

## Task 6: 手动测试 Skill

**测试方法：** 在 Claude Code 中调用 skill，使用真实或模拟的参考笔记文件夹测试。

**Step 1: 准备测试输入**

使用 `/Users/kakarrot/Downloads/1.jpg` 作为测试图片，创建一个最小测试文件夹：

```bash
mkdir -p /tmp/test-note-ref
cp /Users/kakarrot/Downloads/1.jpg /tmp/test-note-ref/图片1.jpg
```

创建 `/tmp/test-note-ref/note.md`：

```markdown
---
title: 我的电竞房改造完成了🎮
tags: ["桌面setup", "电竞房", "桌面改造"]
---

# 我的电竞房改造完成了🎮

花了3个月终于把桌面整明白了！

🖥 显示器：三星 G7 32英寸曲面 - 2K 240Hz 爽到飞起
⌨️ 键盘：HHKB Professional Hybrid - 码字手感绝绝子
🖱 鼠标：罗技 MX Master 3S - 静音无线 生产力神器
🪑 椅子：赫曼米勒 Aeron - 贵但腰真的不疼了
🛋 桌子：FlexiSpot E7 - 站立办公必备

总花费大概3万出头，值得✨

#桌面 #桌面setup #电竞房改造 #桌面好物 #赫曼米勒
```

**Step 2: 调用 skill 测试**

在 Claude Code 中运行：
```
/xiaohongshu-replicator
```

然后输入：`/tmp/test-note-ref`

**Step 3: 验证输出**

检查以下验收标准：

| 验收项 | 预期 |
|--------|------|
| 阶段一摘要 | 正确识别价位感为高档级，识别暖木系生活博主风 |
| 选品方案 | 输出6+个产品，价格与参考一致，无搭配冲突 |
| 等待确认 | 明确提示用户确认后再生成 |
| 新 note.md | 标题格式仿照原笔记，产品清单格式一致，产品换成新选品 |
| 图片提示词 | 包含真实产品型号、趋势构图词、多光源混合描述 |
| 输出文件夹 | 正确创建 output/{日期}-{标题}/ 目录结构 |

**Step 4: 如发现问题，修改 SKILL.md 并重新测试**

常见问题和修复方向：
- 如果分析结果不准确 → 加强阶段一的分析指导
- 如果选品价位跑偏 → 加强阶段二的价位协调规则
- 如果图片提示词过于 AI 感 → 加强鲁棒性破坏词使用

**Step 5: 测试通过后 Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: xiaohongshu-replicator SKILL.md 测试调整完成"
```

---

## Task 7: 更新项目 CLAUDE.md

**Files:**
- Modify: `/Users/kakarrot/Developer/skillsets/.claude/CLAUDE.md` 或根目录 `CLAUDE.md`

**Step 1: 在 Skills 列表中添加新 skill 说明**

在 CLAUDE.md 的 `### 当前 Skills` 下追加：

```markdown
**7. xiaohongshu-replicator** (`/xiaohongshu-replicator`)
- 小红书笔记1:1仿写复刻器
- 专为桌面电竞房赛道设计
- 输入：参考笔记文件夹（note.md + 图片）
- 输出：全套新笔记（note.md + 配图提示词 + AI生成图片）
- 工作流：解析 → 选品确认 → 生成文案+提示词 → 打包输出
```

在 AI 创作工具表格中追加：

```markdown
| `xiaohongshu-replicator` | 1:1仿写复刻小红书笔记 | 参考笔记文件夹 | note.md + 配图 |
```

**Step 2: Commit**

```bash
git add .claude/CLAUDE.md  # 或对应路径
git commit -m "docs: update CLAUDE.md 添加 xiaohongshu-replicator skill"
```

---

## 完成标准

- [ ] `skills/xiaohongshu-replicator/skill.json` 存在
- [ ] `skills/xiaohongshu-replicator/SKILL.md` 包含完整四阶段工作流
- [ ] 手动测试通过所有验收项
- [ ] CLAUDE.md 已更新
- [ ] 所有 commit 已提交
