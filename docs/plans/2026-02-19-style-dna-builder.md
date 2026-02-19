# Style DNA Builder Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 创建 `style-dna-builder` skill，批量分析参考图片、去重、聚类、提取 6 层视觉基因，生成 `style-dna.md` 和 `item-library.md`，并更新 `xiaohongshu-replicator` 的 `generate-panorama` / `generate-closeups` 自动读取 `active-style-dna.md` 作为全局视觉底座。

**Architecture:** 单一 skill（无子 skill），两种运行模式（分析模式 / 激活模式）。执行时通过 Bash 计算 MD5 去重，批量读取图片（每批 10 张）进行 6 层维度分析，自动聚类后写入结构化文档。知识库目录位于 OneDrive 知识库内。

**Tech Stack:** Claude Vision（图片分析）、Bash（MD5 哈希/文件操作）、Markdown（文档存储）

---

## Task 1: 创建知识库目录结构

**Files:**
- Create: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox/.gitkeep`
- Create: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/.gitkeep`
- Create: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/analysis-log.md`
- Create: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/item-library.md`

**Step 1: 创建目录**

```bash
mkdir -p "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox"
mkdir -p "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters"
```

**Step 2: 创建 analysis-log.md 初始文件**

```markdown
# 分析日志

**知识库路径：** `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/`

---

## 已处理图片哈希

<!-- 格式：MD5哈希 | 文件名 | 归属风格簇 | 处理时间 -->

---

## 运行历史

<!-- 格式：时间 | 处理数量 | 各簇变化 -->
```

**Step 3: 创建 item-library.md 初始文件**

```markdown
# 全局物品库

**最后更新：** （待首次运行后填入）
**累计识别物品：** 0 条

| 品类 | 品牌/型号 | 外观特征 | 出现风格 | 出现次数 |
|------|----------|---------|---------|---------|
```

**Step 4: 验证目录结构**

```bash
ls -la "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/"
```

Expected: 显示 inbox/ clusters/ analysis-log.md item-library.md

**Step 5: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add -A
git commit -m "chore: create AI图像参考库 knowledge base directory structure"
```

---

## Task 2: 创建 skill.json

**Files:**
- Create: `skills/style-dna-builder/skill.json`

**Step 1: 创建 skill 目录和 skill.json**

```json
{
  "name": "style-dna-builder",
  "description": "批量分析参考图片 → 去重聚类 → 提取视觉基因 → 生成 style-dna.md，增强 xiaohongshu-replicator 生图质量"
}
```

写入到 `skills/style-dna-builder/skill.json`

**Step 2: 验证**

```bash
cat /Users/kakarrot/Developer/skillsets/skills/style-dna-builder/skill.json
```

Expected: 显示正确的 JSON 内容

**Step 3: Commit**

```bash
git add skills/style-dna-builder/skill.json
git commit -m "feat: add style-dna-builder skill.json"
```

---

## Task 3: 编写 SKILL.md — 头部、概述、启动判断

**Files:**
- Create: `skills/style-dna-builder/SKILL.md`

**Step 1: 编写 SKILL.md 头部到启动判断部分**

```markdown
---
name: style-dna-builder
description: 批量分析参考图片 → 去重聚类 → 提取视觉基因 → 生成 style-dna.md，增强 xiaohongshu-replicator 生图质量
---

# Style DNA Builder

## 概述

你是一个视觉基因提取专家，专门分析桌搭/家居类参考图片，提取视觉设计共性，生成结构化的 Style DNA 文档，供 `xiaohongshu-replicator` 的 `generate-panorama` 和 `generate-closeups` 作为全局视觉底座使用。

**知识库路径：** `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/`

---

## 启动判断

调用此 skill 时，**立即执行**以下判断（不要询问用户）：

```bash
ls "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox/"
```

- **有图片文件** → 进入「分析模式」
- **inbox 为空** → 进入「激活模式」
- **用户消息含「激活」关键词** → 直接进入「激活模式」

---
```

**Step 2: 验证文件已创建**

```bash
ls /Users/kakarrot/Developer/skillsets/skills/style-dna-builder/
```

Expected: skill.json  SKILL.md

---

## Task 4: 编写 SKILL.md — 分析模式（Step 1-2：扫描去重 + 批量分析）

**Files:**
- Modify: `skills/style-dna-builder/SKILL.md`

**Step 1: 追加分析模式 Step 1-2 内容**

在 SKILL.md 末尾追加：

```markdown
## 分析模式

**进度展示规范：** 全程只使用 TaskCreate/TaskUpdate 卡片展示进度，不在对话中输出分析详情文本。

### Step 1：扫描 + 去重

创建任务卡片「扫描 inbox」，状态设为 in_progress。

**1.1 计算 inbox 所有图片的 MD5 哈希**

```bash
find "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox/" \
  -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.webp" \) \
  -exec md5 {} \;
```

**1.2 inbox 内部去重**

对比所有哈希值，找到重复项：
- 保留文件名最小的一张
- 删除其余重复图片：`rm "{重复文件路径}"`

**1.3 与已处理图片去重**

读取 `analysis-log.md` 中「已处理图片哈希」部分，提取所有已记录的 MD5 值。
对比 inbox 中每张图的哈希：
- 哈希已存在 → 删除该图片：`rm "{重复文件路径}"`

**1.4 更新卡片**

将任务卡片「扫描 inbox」设为 completed，备注：「inbox X张 → 去重后 Y张（删除重复 Z张）」

---

### Step 2：批量分析

创建任务卡片「批量分析图片 0/Y」，状态设为 in_progress。

**每批 10 张图片，依次执行：**

使用 Read 工具逐一读取图片，每批读取 10 张后，对这批图片进行 6 层维度分析（见下方「分析维度」）。

**内部记录每张图的分析结果**（不输出给用户），格式：
```
图片：{文件名}
- 设计流派：[值]
- 情绪词：[词1/词2/词3]
- 主色调：[值]
- 光线：[值]
- 物品列表：[列表]
- 其他维度：...
```

每批完成后更新卡片进度：「批量分析图片 10/Y」→「20/Y」...

全部完成后将卡片设为 completed。

---

## 分析维度（6 层）

> 此节为内部分析规范，分析结果不直接输出给用户，用于后续聚类和 DNA 生成。

### 第 1 层：技术真实感
- **景深特征**：感知焦距（广角/中焦35mm/长焦85mm+），散景形状，虚化边界自然度
- **噪点质感**：胶片颗粒感 / 数字过度平滑
- **材质反射**：镜面反射比例、漫反射、次表面散射（木材/皮革质感）
- **锐度分布**：主体锐利度、边缘衰减程度、纹理细节密度
- **高光溢出**：灯光/窗光是否有自然过曝（highlight rolloff）

### 第 2 层：光线系统
- **主光源类型**：LED灯带 / 台灯 / 屏幕光 / 多光源混合
- **主光方向**：水平角度（左前/正面/右后等），垂直角度（高位俯照/平位）
- **光质**：硬光（边缘清晰阴影）/ 软光（柔和过渡）
- **光比**：亮部:暗部估算（1:2柔和 / 1:4自然 / 1:8戏剧）
- **色温分层**：主光色温（K值范围），冷暖并存情况，反射色污染颜色
- **投影逻辑**：阴影方向一致性、投影软硬

### 第 3 层：构图与视觉流动
- **视角感知**：拍摄角度（俯拍45°/平视/斜后方），焦距感
- **视觉引导路径**：眼睛进入点 → 流向 → 停留点
- **信息密度**：视觉噪音量（低/中/高），主体突出度
- **留白逻辑**：空白方向（上/左/右/四角），比例感
- **产品可见度**：主角产品识别清晰度，是否触发购买欲

### 第 4 层：情绪基因
- **情绪词**：3个词概括图片情绪（如：克制/渴望/沉浸）
- **生活感强度**：精心摆拍(1-5) vs 真实日常(1-5)
- **色彩传播性**：在信息流小图中的抓眼程度（强/中/弱）及原因
- **种草触发点**：让人想买/想模仿的具体视觉元素
- **身份认同感**：这套桌搭暗示「拥有者是什么样的人」

### 第 5 层：物品识别清单
对图中所有可识别物品进行识别：
- **品类**：显示器/键盘/鼠标/音响/台灯/绿植/手办/桌垫/机箱/Mac主机等
- **品牌/型号推测**：尽可能识别品牌（Apple/Dell/Keychron/Herman Miller等）
- **外观特征**：颜色、材质、形态（圆润/方正/细长）
- **功能区归属**：主区（工作/游戏核心区）/ 氛围区（灯光/植物）/ 点缀区（摆件/饮品）

### 第 6 层：家装设计 · 空间美学
- **设计流派**：北欧极简 / 侘寂 / 工业风 / 赛博朋克 / 奶油风 / 日式职人 / 其他
- **空间叙事**：这个空间在讲什么故事（效率感/隐逸感/炫耀感/治愈感）
- **材质语言**：主要材质组合（如「实木+铝合金」）及其传递的性格信号
- **比例美学**：大件与小件的体积比例，视觉平衡感
- **层次构建**：高低层次（竖向）、纵深层次（远近景）
- **色彩美学**：主色+辅色+点缀色搭配逻辑
- **细节密度**：精致细节的数量与分布（精心感/随意感）
- **艺术参照**：视觉上接近哪个设计品牌/风格（如「接近 Muji 陈列逻辑」）

---
```

**Step 2: 验证追加内容**

检查 SKILL.md 已包含分析模式 Step 1-2 和分析维度章节。

---

## Task 5: 编写 SKILL.md — 分析模式（Step 3-5：聚类、写入、激活询问）

**Files:**
- Modify: `skills/style-dna-builder/SKILL.md`

**Step 1: 追加 Step 3-5 内容**

```markdown
### Step 3：自动聚类

创建任务卡片「自动聚类」，状态设为 in_progress。

**基于所有图片的第 1-6 层分析结果，进行聚类：**

**判断逻辑：**
1. 若 `clusters/` 目录已有风格簇 → 判断每张新图更接近哪个已有簇，或需要新建
2. 若全新分析 → 按设计流派 + 色调 + 情绪词相似性分组

**展示聚类结果（⏸ 确认节点）：**

以下是发现的 N 个风格簇，请确认分组是否合理：

```
┌─────────────────────────────────────────┐
│ 风格簇 A：[AI命名，如「暗黑科技风」]        │
│   图片数：N 张                            │
│   代表词：[词1] / [词2] / [词3]           │
│                                           │
│ 风格簇 B：[AI命名]                        │
│   图片数：N 张                            │
│   代表词：[词1] / [词2] / [词3]           │
│ ...                                       │
│                                           │
│ 是否需要调整分组？                         │
│ 可以：「确认」/「把第X张移到B组」/「把A组重命名为XX」 │
└─────────────────────────────────────────┘
```

等待用户确认或调整，处理用户指令后继续。

将卡片设为 completed。

---

### Step 4：写入结果

创建任务卡片「写入分析结果」，状态设为 in_progress。依次完成：

**4.1 移动图片**

对每张图片，执行：
```bash
mkdir -p "{知识库路径}/clusters/{风格名}/ref/"
mv "{知识库路径}/inbox/{文件名}" "{知识库路径}/clusters/{风格名}/ref/{文件名}"
```

**4.2 生成/更新各风格的 style-dna.md**

对每个风格簇，基于该簇所有图片的分析结果，综合生成 style-dna.md。

**新建簇** → 创建 `clusters/{风格名}/style-dna.md`
**已有簇** → 读取现有内容，与新图分析结果合并加权（旧结论 + 新图数据 → 更新数值）

style-dna.md 格式：
```markdown
# {风格名} · Style DNA

**更新时间：** YYYY-MM-DD
**参考图数量：** N 张

---

## 技术真实感
- 景深：[综合描述]，感知焦距约 [X]mm
- 噪点：[有/无] 轻微颗粒感
- 材质反射：[描述]
- 锐度：主体 [高/中]，边缘 [自然衰减/清晰]
- 高光：[有/无] 自然溢出

## 光线系统
- 主光源：[类型]，水平[角度]，垂直[高位/平位]，[色温]K
- 光质：[硬/软]
- 光比：约 1:[X]（[柔和/自然/戏剧]效果）
- 色温分层：[描述]
- 摄影参数基准：Sony A7IV，ISO [X]，1/[X]s，f/[X]

## 构图与视觉流动
- 拍摄视角：[描述]，感知焦距 [X]mm
- 视觉引导：[进入点] → [流向] → [停留点]
- 信息密度：[低/中/高]
- 留白：[方向]，约 [比例]

## 情绪基因
- 情绪词：[词1] / [词2] / [词3]
- 生活感：[精心摆拍/偏真实日常]
- 色彩传播性：[强/中/弱]（[原因]）
- 种草触发点：[描述]
- 身份认同：[描述]

## 空间美学
- 设计流派：[名称]
- 空间叙事：[描述]
- 材质语言：[主材质组合] → [性格信号]
- 色彩美学：主色[X] + 辅色[X] + 点缀色[X]
- 细节密度：[精心/适中/随意]
- 艺术参照：[描述]

## 本风格标配物件
（出现频次 ≥ 3 次）
- [品类]：[品牌/特征]（出现 N 次）

## 禁止元素
- [从各图分析中提取的共同禁忌，如「无裸露线缆」]

## 气氛关键词
[词1] / [词2] / [词3]
```

**4.3 递增更新 item-library.md**

读取现有 item-library.md，对每张新图识别到的物品：
- 已存在（同品类+品牌/特征匹配）→ 出现次数 +1，补充新外观特征（若有新信息）
- 不存在 → 追加新行

更新文件头部：「最后更新」改为今日日期，「累计识别物品」更新计数。

**4.4 追加 analysis-log.md**

在「已处理图片哈希」部分追加本批图片的 MD5 记录：
```
{MD5} | {文件名} | {归属风格簇} | {日期}
```

在「运行历史」部分追加：
```
{日期时间} | 处理 Y 张 | 新建簇：[列表] | 更新簇：[列表] | 新增物品：N 条
```

将卡片设为 completed。

---

### Step 5：询问激活

```
✅ 分析完成！

本次共处理 Y 张图片，风格簇如下：
[列出所有风格簇名称 + 图片数量]

要激活哪个风格作为 generate-panorama 的当前底座？
```

---
```

**Step 2: 验证追加完成**

确认 SKILL.md 包含 Step 3-5 完整内容。

---

## Task 6: 编写 SKILL.md — 激活模式

**Files:**
- Modify: `skills/style-dna-builder/SKILL.md`

**Step 1: 追加激活模式内容**

```markdown
## 激活模式

**Step 1: 列出所有可用风格簇**

```bash
ls "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/"
```

同时读取各风格的 style-dna.md 头部，获取「参考图数量」和「更新时间」。

展示：
```
📚 可用风格簇：

1. 暗黑科技风   · 11张 · 更新于 2026-02-19
2. 北欧极简风   · 8张  · 更新于 2026-02-19
3. 温馨家居风   · 4张  · 更新于 2026-02-19

请选择要激活的风格（输入编号或名称）：
```

**Step 2: 用户选择后执行激活**

读取 `clusters/{选中风格}/style-dna.md` 的完整内容，写入（覆盖）：
`/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md`

在文件顶部添加：
```markdown
> ⭐ 当前激活风格：{风格名} · 激活时间：{日期}
> 此文件由 style-dna-builder 自动生成，请勿手动编辑。

```

**Step 3: 确认**

```
✅ 已激活「{风格名}」

generate-panorama 将以此风格 DNA 为底座生成全景图。
共 N 张参考图，{日期} 最后更新。

如需切换风格，重新运行 /style-dna-builder 即可。
```

---

## 初始化检测

首次运行时，若 `AI图像参考库/` 目录不存在，自动创建：

```bash
mkdir -p "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox"
mkdir -p "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters"
```

并提示用户：「已创建知识库目录，请将图片放入 inbox/ 文件夹后重新运行。」
```

**Step 2: 验证 SKILL.md 完整性**

```bash
wc -l /Users/kakarrot/Developer/skillsets/skills/style-dna-builder/SKILL.md
```

Expected: > 200 行

**Step 3: Commit**

```bash
git add skills/style-dna-builder/
git commit -m "feat: add style-dna-builder skill (SKILL.md complete)"
```

---

## Task 7: 更新 generate-panorama — 读取 active-style-dna.md

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate-panorama/SKILL.md`

在 `## 输入` 部分末尾追加：

```markdown
- （可选）Active Style DNA：`/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md`
  - 若文件存在，在生成全景图提示词前读取，作为视觉底座叠加
  - 优先级：用户本次目标参数 > active-style-dna > 默认规则
```

在 `## Part 2：生成全景图提示词` 的开头（`### 词序原则` 之前）追加：

```markdown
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
```

**验证：**

```bash
grep -n "active-style-dna" /Users/kakarrot/Developer/skillsets/skills/xiaohongshu-replicator/generate-panorama/SKILL.md
```

Expected: 找到 2+ 处引用

**Commit:**

```bash
git add skills/xiaohongshu-replicator/generate-panorama/SKILL.md
git commit -m "feat: xiaohongshu-replicator generate-panorama reads active-style-dna.md"
```

---

## Task 8: 更新 generate-closeups — 读取 active-style-dna.md

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate-closeups/SKILL.md`

在 `## 输入` 部分末尾追加：

```markdown
- （可选）Active Style DNA：`/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md`
  - 若文件存在，读取后叠加到特写图提示词的摄影参数和限制规则
```

在 `### 3. 生成特写提示词` 开头追加：

```markdown
**前置：读取 Style DNA 底座（与 generate-panorama 一致）**

```bash
cat "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md" 2>/dev/null
```

若存在：将「技术真实感」参数叠加到摄影参数，「禁止元素」追加到限制规则。
```

**Commit:**

```bash
git add skills/xiaohongshu-replicator/generate-closeups/SKILL.md
git commit -m "feat: xiaohongshu-replicator generate-closeups reads active-style-dna.md"
```

---

## Task 9: 迁移 Pinterest 图片并首次运行测试

**Step 1: 将 Pinterest 图片复制到 inbox**

```bash
cp -r "/Users/kakarrot/Downloads/图片助手(ImageAssistant)_批量图片下载器/www.pinterest.com/Home_Office/." \
  "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox/"

cp -r "/Users/kakarrot/Downloads/图片助手(ImageAssistant)_批量图片下载器/www.pinterest.com/Pinterest/." \
  "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox/"
```

（其他子目录同理）

**Step 2: 确认图片数量**

```bash
find "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/inbox/" \
  -type f \( -iname "*.jpg" -o -iname "*.png" -o -iname "*.webp" \) | wc -l
```

Expected: ~162 张

**Step 3: 运行 skill**

```
/style-dna-builder
```

预期流程：
1. ✅ 扫描完成，去重报告
2. ⏳ 批量分析（约 17 批次）
3. ⏸ 聚类确认节点
4. ✅ 写入结果
5. 询问激活风格

**Step 4: 激活一个风格，验证 active-style-dna.md**

```bash
cat "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md"
```

Expected: 完整的 style-dna.md 内容，顶部有激活时间戳

**Step 5: 验证 generate-panorama 可读取**

在对话中运行一次 xiaohongshu-replicator，确认 generate-panorama 执行时读取了 active-style-dna.md 并输出「已加载 Style DNA 底座：{风格名}」。

**Step 6: Final commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add -A
git commit -m "feat: complete style-dna-builder + xiaohongshu-replicator integration"
```
