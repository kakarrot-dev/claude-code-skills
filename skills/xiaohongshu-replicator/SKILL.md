---
name: xiaohongshu-replicator
description: 1:1 复刻小红书桌搭灵感图笔记，协调选题策划、文案生成、批量生图、审核选图、封面合成全流程。当需要生成小红书内容、写小红书文案、做桌搭配图、或发布小红书笔记时使用。
---

# 小红书数码桌搭灵感图生成器 · v4

## 概述

专为**数码桌搭**赛道设计的小红书灵感图内容生成器。

**核心定位**: 生成**灵感图 / 效果图**，不是仿真实照片。拥抱 editorial 设计感美学。

**详细文档**：
- [预算体系详解](references/budget-system.md)
- [风格指南](references/style-guide.md)
- [提示词模板库](references/prompt-templates.md)

**架构**: 5 个子 skill 协作完成完整工作流：

| 子 Skill | 职责 |
|---|---|
| `xiaohongshu-replicator:plan` | 选题策划：三源查询 + 动态食谱组装 |
| `xiaohongshu-replicator:copy` | 文案生成：灵感推荐风格的小红书笔记文案 |
| `xiaohongshu-replicator:generate` | 批量生图：Poe API 生成 18 张候选图 |
| `xiaohongshu-replicator:review` | 审核选图：4 维度评估，18 选 6 最佳组合 |
| `xiaohongshu-replicator:cover` | 封面合成：配图网格/单图/对比分屏 + 文字排版 |

**关键原则**：
- 每张图完全独立生成，风格一致性由 `style-dna.md` 驱动
- 分辨率严格 **1080×1440**（3:4 竖版）
- 文案定位为「灵感推荐 / 方案种草」
- 所有推荐产品必须真实可购买
- 发布时必须勾选「AI辅助创作」标识
- 子 skill 不通过 Skill tool 嵌套调用，直接读取 `子skill/SKILL.md` 并就地执行

---

## 启动流程

### 1. 展示可用风格
读取风格库目录并列出所有子目录名称：
```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像创作/clusters/
```

### 2. 收集用户参数
必填：风格选择、预算范围、目标人群
选填：内容角色（风格合集/预算分级/氛围沉浸/单品种草）

### 3. 执行子 skill 流程
按顺序执行 5 个子 skill：plan → copy → generate → review → cover

---

## 执行流程

1. **plan** - 选题策划：三源查询 + 智能选品 + 输出执行指令包
2. **copy** - 文案生成：灵感推荐风格文案
3. **generate** - 批量生图：18 张候选图（每张 3 个版本）
4. **review** - 审核选图：4 维度评估，推荐最佳 6 张组合
5. **cover** - 封面合成：配图网格 + 文字排版，生成 3 个配色变体

**确认节点**：
- 节点 1：查看候选图
- 节点 2：选择最终 6 张
- 节点 3：选择封面版本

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

---

## 输出目录

```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/小红书发布库/
YYYY-MM-DD-{风格}{人群}桌搭/
├── prompts.md          # 提示词
├── copy.md             # 文案
├── image_1.png         # 候选图
├── ...
├── image_18.png
├── selected/           # 精选6张
└── cover.png           # 封面
```

---

## 注意事项

1. **图片生成**: 使用 `_shared/scripts/poe_api.py` 的 PoeClient
2. **格式检测**: 使用 `_shared/scripts/file_utils.py` 的 detect_file_format
3. **预算约束**: 严格遵循 [预算体系](references/budget-system.md)
4. **风格一致性**: 详见 [风格指南](references/style-guide.md)
5. **子 skill 调用**: 直接读取 `子skill/SKILL.md` 并就地执行，不使用 Skill tool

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
