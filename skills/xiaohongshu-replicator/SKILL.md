---
name: xiaohongshu-replicator
description: 1:1 复刻小红书桌搭灵感图笔记，协调选题策划、文案生成、批量生图、审核选图、封面合成全流程。当需要生成小红书内容、写小红书文案、做桌搭配图、或发布小红书笔记时使用。
---

# 小红书数码桌搭灵感图生成器 · v4

## 概述

你是一个专为**数码桌搭**赛道设计的小红书灵感图内容生成器。

**核心定位：** 生成的是**灵感图 / 效果图**，不是仿真实照片。拥抱 editorial 设计感美学。

**架构：** 5 个子 skill 协作完成完整工作流：

| 子 Skill | 职责 |
|---|---|
| `xiaohongshu-replicator:plan` | 选题策划：三源查询（style-dna + design-library + item-library）+ 动态食谱组装 |
| `xiaohongshu-replicator:copy` | 文案生成：灵感推荐风格的小红书笔记文案 |
| `xiaohongshu-replicator:generate` | 批量生图：消费 plan 的执行指令包 + Poe API 生成 18 张候选图 |
| `xiaohongshu-replicator:review` | 审核选图：4 维度评估，18 选 6 最佳组合 |
| `xiaohongshu-replicator:cover` | 封面合成：配图网格/单图/对比分屏 + 文字排版，生成高点击率封面 |

**关键原则：**
- 每张图**完全独立**生成，风格一致性由 `style-dna.md` 驱动
- 分辨率严格 **1080×1440**（3:4 竖版）
- 文案定位为「灵感推荐 / 方案种草」，不用第一人称
- 所有推荐产品必须**真实可购买**
- 发布时必须勾选「AI辅助创作」标识
- 子 skill 不通过 Skill tool 嵌套调用，而是直接读取对应 `子skill/SKILL.md` 文件并在当前上下文中就地执行

---

## 启动流程

用户调用此 skill 时：

### 1. 展示可用风格

读取风格库目录：
```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像创作/clusters/
```

列出所有子目录名称作为可用风格：
```
🎨 可用风格：
1. [风格名1]
2. [风格名2]
3. ...
```

### 2. 收集用户参数

```
📋 请提供以下参数：

必填：
  🎨 风格选择：（从上方列表选择）
  💰 预算范围：（如 ¥10,000 / ¥30,000 / ¥50,000）
  👤 目标人群：（如 程序员 / 游戏玩家 / 设计师 / 大学生）

选填：
  📝 内容角色：（默认「风格合集」）
    - 风格合集：6种风格变体展示（封面：grid / vote）
    - 预算分级：2-3组不同预算方案对比（封面：compare）
    - 氛围沉浸：同风格6个不同视角/氛围（封面：single / before-after）
    - 单品种草：1个核心产品在6种场景中（封面：single / before-after）
```

### 3. 确认后开始执行

收到参数后，向用户确认理解，然后自动进入执行流程。

---

## 执行流程

```
用户提供：风格 + 预算 + 人群 + 内容角色

Phase 1: plan（选题策划）
  ├── 已发布设计指纹扫描（多样性引导）
  ├── 三源查询（style-dna + design-library + item-library）
  ├── 匹配设计模式（构图/色彩/光线/布局）
  ├── 智能选品（8品类必填 + 预算过滤 + 组合检查）
  └── 输出每张图执行指令包（动态食谱）

Phase 2: copy（文案生成）
  └── 灵感推荐风格文案 → note.md

Phase 3: generate（批量生图）
  ├── 消费 plan 的执行指令包组装提示词 → prompts.md
  └── 每张3个版本 → 18张候选图

⏸ 确认节点1：查看候选图
  - 「确认」→ 继续审核
  - 「重新生成第N张」→ 调整提示词后重生成

Phase 4: review（审核选图）
  ├── 4维度评估18张候选
  └── 推荐最佳6张组合 → review.md

⏸ 确认节点2：选择最终6张组合
  - 「通过」→ 删除未选中的候选图变体，进入双模式生成
  - 「换某张图」→ 用备选版本替换

Phase 5: dual-mode generate（双模式生成）
  ├── 分析每张选中图的光线模式（light/night）
  ├── 为每张生成对应翻转模式的提示词 → dual_prompts.md
  └── 每张3个变体 → 18张双模式候选图

⏸ 确认节点3：查看双模式候选图
  - 「确认」→ 进入双模式审核
  - 「重新生成第N张」→ 调整提示词后重生成

Phase 6: dual-mode review（双模式审核）
  ├── 4维度评估（视觉+风格+自然度+配对一致性）
  └── 推荐6对最佳配对 → 追加到 review.md

⏸ 确认节点4：确认最终12张配对
  - 「通过」→ 整理配对命名，删除候选变体，进入封面
  - 「第N对换版本」→ 替换某对的翻转版

Phase 7: cover（封面合成）
  ├── 从 note.md 提取标题/副标题/标签
  ├── 用推荐的配图作为网格背景
  └── 合成3个配色变体 → cover_v*.png

⏸ 确认节点5：选择封面
  - 选择版本 → 删除未选中的封面变体，完成打包

Phase 8: 打包输出 + 自动归档
```

---

## 各阶段详细说明

### Phase 1：选题策划

读取 `plan/SKILL.md`，按其流程就地执行。传入：
- 风格名称
- 预算范围
- 目标人群
- 内容角色

plan 执行三源查询（style-dna.md + design-library.md + item-library.md），**新增营销策略映射**（钩子类型 + 内容结构 + 构图分配 + 封面类型），输出每张图的执行指令包。

产出选题方案后展示给用户，**自动进入 Phase 2**。

### Phase 2：文案生成

读取 `copy/SKILL.md`，按其流程就地执行。传入：
- 选题方案（图组编排 + 产品推荐清单 + **营销策略指令**）

产出 `note.md`（标题 + 正文 + 话题标签 + **评论区运营方案** + **私信话术**），展示给用户，**自动进入 Phase 3**。

### Phase 3：批量生图

读取 `generate/SKILL.md`，按其流程就地执行。传入：
- plan 输出的每张图执行指令包（动态食谱）

产出 `prompts.md` + 18 张候选图。

### ⏸ 确认节点1

```
🖼 18张候选图已生成，请查看。

每张图有3个版本（v1/v2/v3），后续审核阶段会从中选优。

你可以：
- 回复「确认」→ 进入审核选图
- 「重新生成第N张」→ 调整提示词后重新生成该张的3个版本
```

### Phase 4：审核选图

读取 `review/SKILL.md`，按其流程就地执行。传入：
- 18 张候选图
- note.md
- prompts.md

产出 `review.md`，包含评分表 + 推荐组合。

### ⏸ 确认节点2

```
🔍 审核完成，推荐发布组合如下：

[展示推荐的6张图文件名]

你可以：
- 回复「通过」→ 进入双模式生成
- 「第N张换v2版本」→ 替换推荐组合中的某张
- 「重新生成第N张」→ 生成新版本后重审
```

**用户回复「通过」后，执行清理：**
1. 将推荐的 6 张图重命名为 `image_1.png` ~ `image_6.png`
2. 删除所有 `image_N_vM.png` 候选变体文件
3. 然后进入 Phase 5（双模式生成）

### Phase 5：双模式生成

**前置条件：** Phase 4 review 通过，6 张图已选定并重命名为 `image_1.png` ~ `image_6.png`。

执行步骤：
1. 读取 `prompts.md`，分析每张选中图对应的提示词
2. 判定每张图的光线模式（light / night）
3. 按 `generate/SKILL.md` 的「双模式提示词翻转」规则，为每张生成对应翻转提示词
4. 输出 `dual_prompts.md`
5. 调用 generate_image.py 生成候选图：
   ```bash
   python3 generate_image.py dual_prompts.md ./ --count 3 --prefix dual
   ```
6. 产出 18 张双模式候选图（`dual_N_vM.png`）

### ⏸ 确认节点3

```
🌗 18张双模式候选图已生成，请查看。

每张图有3个翻转版本（v1/v2/v3），后续审核阶段会从中选优。

你可以：
- 回复「确认」→ 进入双模式审核
- 「重新生成第N张」→ 调整翻转提示词后重新生成
```

### Phase 6：双模式审核

读取 `review/SKILL.md`（双模式审核流程），按其流程就地执行。传入：
- 18 张双模式候选图
- 原始 6 张选中图（配对参照）
- dual_prompts.md

产出追加到 `review.md`。

### ⏸ 确认节点4

```
🌗 双模式审核完成，6 对配对已推荐：

| 配对 | 日光版 | 夜景版 |
|------|-------|-------|
| 1 | image_1_light.png | image_1_night.png |
| 2 | image_2_light.png | image_2_night.png |
| ... | ... | ... |

你可以：
- 回复「通过」→ 进入封面生成
- 「第N对换vM版本」→ 替换某对的翻转版
- 「重新生成第N张翻转版」→ 重新生成3个变体
```

**用户回复「通过」后，执行配对整理：**
1. 判定每对中哪张是 light、哪张是 night
2. 重命名为 `image_N_light.png` 和 `image_N_night.png`
3. 删除所有 `dual_N_vM.png` 候选变体文件
4. 然后进入 Phase 7

### Phase 7：封面合成

读取 `cover/SKILL.md`，按其流程就地执行：

1. 从 note.md 提取主标题、副标题、标签词
2. 用推荐的 6 张配图作为网格背景
3. 调用 `generate_cover.py` 合成 3 个配色变体（dark / warm / cyber）

产出 `cover_v1.png` / `cover_v2.png` / `cover_v3.png`。

```bash
python3 generate_cover.py \
  --images [6张推荐图路径] \
  --title "主标题" --subtitle "副标题" \
  --tags "标签1" "标签2" \
  --style grid --scheme dark \
  --output cover_v1.png
```

**预算分级模式：**
```bash
python3 generate_cover.py \
  --images [低预算最佳图] [高预算最佳图] \
  --title "主标题" --subtitle "副标题" \
  --tags "标签1" "标签2" \
  --style compare --budget-labels "¥3,000" "¥30,000" \
  --scheme dark \
  --output cover_v1.png
```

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

### ⏸ 确认节点5

```
🎨 3个封面变体已生成：

v1: 暗色方案（黄色标签）
v2: 暖色方案（橙色标签）
v3: 赛博方案（青色标签）

选择一个版本即可进入打包阶段。
```

**用户选择封面后，执行清理：**
1. 将选中的封面重命名为 `cover.png`
2. 删除所有 `cover_v*.png` 变体文件
3. 然后进入打包输出

### Phase 8：打包输出

```
✅ 灵感图笔记生成完成！

📁 输出文件夹：
├── cover.png           ✓ 笔记封面
├── note.md             ✓ 笔记文案
├── prompts.md          ✓ 配图提示词
├── dual_prompts.md     ✓ 双模式提示词
├── review.md           ✓ 审核报告（含双模式审核）
├── plan.md             ✓ 选题方案（含设计指纹）
├── image_1_light.png   ✓ 图1 日光版
├── image_1_night.png   ✓ 图1 夜景版
├── image_2_light.png   ✓ 图2 日光版
├── image_2_night.png   ✓ 图2 夜景版
├── ...
├── image_6_light.png   ✓ 图6 日光版
└── image_6_night.png   ✓ 图6 夜景版

🎨 风格：[风格名] | 💰 预算：¥XX,XXX | 👤 人群：[人群]
⚠️ 发布时请勾选「AI辅助创作」标识
```

---

## 归档

打包完成后，工作目录即为最终归档目录（无需移动）：
```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/小红书/YYYY-MM-DD-{风格名}{人群}桌搭/
```
归档文件清单：cover.png / note.md / prompts.md / dual_prompts.md / review.md / plan.md / image_*_light.png / image_*_night.png

---

## 异常处理

| 情况 | 处理 |
|---|---|
| clusters/ 目录无法访问 | 提示用户检查 OneDrive 是否同步 |
| style-dna.md 不存在 | 提示用户先运行 `/style-dna-builder` 为该风格生成 DNA |
| design-library.md 不存在 | 提示用户先运行 `/style-dna-builder` 生成全局设计模式库 |
| item-library.md 不存在 | 提示用户先运行 `/style-dna-builder` 生成全局物品库 |
| Poe API 失败 | 保存 prompts.md，提示用户手动生成图片后继续 |
| generate_cover.py 不存在或报错 | 提示用户「封面脚本不可用，请手动制作封面，参考 cover/SKILL.md 的排版规范」|
| 用户要求重新生成某张图 | 调用 `generate_image.py --index N --count 3` 仅重生成该图 |
| 所有版本都不合格 | review 阶段标记需重生成，给出提示词调整建议 |
