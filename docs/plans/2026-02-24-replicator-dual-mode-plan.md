# Replicator 双模式 + 多样性引导 + 构图约束 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 xiaohongshu-replicator 添加多样性引导、Light+Night 双模式生成、灯具必备品类和构图约束收紧。

**Architecture:** 纯 SKILL.md 文本改动，涉及 4 个文件（plan/generate/review/主 SKILL.md）。不新建子 skill，不改 Python 脚本。改动按文件分组，每个 Task 改一个文件。

**Tech Stack:** Markdown (SKILL.md prompt files)

**Design doc:** `docs/plans/2026-02-24-replicator-dual-mode-design.md`

---

### Task 1: plan/SKILL.md — 新增多样性扫描步骤

**Files:**
- Modify: `skills/xiaohongshu-replicator/plan/SKILL.md:19-31`（在 Step 1 三源查询之前插入新 Step）

**Step 1: 在 Step 1 三源查询之前插入「Step 0：已发布设计指纹扫描」**

在 `### Step 1：三源查询` 之前插入以下新步骤：

```markdown
### Step 0：已发布设计指纹扫描

**目的：** 避免账号内容审美疲劳和平台因重复率高限流。软性引导，不是硬约束。

**发布库路径：**
```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/小红书发布库/
```

**扫描范围：** 读取发布库下所有 `*/plan.md` 文件，提取每篇笔记的：
- **风格 DNA 摘要**：设计流派、材质语言、色彩系统、光线系统、气氛关键词
- **差异化变量**：机位、色调微调、光线方案、屏幕内容
- **选品清单**：装饰物品、挂画内容、绿植类型、灯具类型

**输出格式：** 在选题方案顶部生成「已发布设计指纹」摘要：

```markdown
## 已发布设计指纹

已发布 N 篇笔记，覆盖以下设计方向：

| 笔记 | 设计流派 | 色彩体系 | 材质语言 | 高频装饰 |
|------|---------|---------|---------|---------|
| [笔记名] | [流派] | [色彩] | [材质] | [装饰物品] |
| ... | ... | ... | ... | ... |

建议本次回避：[已高频使用的流派/物品/色彩]
建议尝试：[未覆盖的流派/材质/色彩方向]
```

**引导维度：** 后续 Step 1-5 在做选品和构图决策时，参考指纹摘要，在以下维度主动求变：
1. **设计流派** — 避免连续使用相同流派
2. **色彩体系** — 主色调和点缀色要有区分
3. **材质语言** — 木/金属/布艺/石材/玻璃等组合变化
4. **光线哲学** — 冷暖调性、自然光/人工光比例变化
5. **装饰物品** — 挂画内容、摆件类型、绿植品种换新
6. **空间布局** — 信息密度、前景/背景关系变化
```

**Step 2: 将原 Step 1-5 重编号为 Step 1-5（保持不变，仅确认编号连续）**

原 Step 1（三源查询）→ Step 1（不变）
原 Step 2-5 → Step 2-5（不变）

**Step 3: 在输出格式中新增「已发布设计指纹」段落**

在 `## 输出格式` 的 `## 风格 DNA 摘要` 之前插入：

```markdown
## 已发布设计指纹
（Step 0 扫描结果，见上方格式）

---
```

**Step 4: Commit**

```bash
git add skills/xiaohongshu-replicator/plan/SKILL.md
git commit -m "feat(plan): add diversity fingerprint scanning step"
```

---

### Task 2: plan/SKILL.md — 灯具必备 + 构图约束

**Files:**
- Modify: `skills/xiaohongshu-replicator/plan/SKILL.md:75-109`（核心设备 + 构图相关）

**Step 1: 核心设备必填检查表从 6 品类 → 7 品类（加灯具）**

将 `plan/SKILL.md` 的「核心设备必填检查（6 品类）」改为「核心设备必填检查（7 品类）」，在表格末尾新增灯具行：

```markdown
**核心设备必填检查（7 品类）：**

| 品类 | 说明 | 最低数量 |
|------|------|---------|
| 显示器 | 优先双屏 | 2 |
| 键盘 | 与风格匹配 | 1 |
| 鼠标 | 与键盘同色系 | 1 |
| 耳机 | 头戴式（Sennheiser/Beyerdynamic/Bose/AirPods Max），挂架或桌面 | 1 |
| 音箱 | 桌面两侧对称 | 1对 |
| 椅子 | 人体工学或电竞椅 | 1 |
| 灯具 | 台灯/落地灯/吸顶灯/ScreenBar/灯带，至少 1 件可亮灯具 | 1+ |
```

**Step 2: 更新差异化变量中的机位模板**

将输出格式中的差异化变量机位选项更新：

旧：
```markdown
- 机位：[正面平视 / 略俯 / 略仰]
```

新：
```markdown
- 机位：[正面稍俯视 15-25°，机位高度 140-160cm，水平偏幅 < 20°]
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/plan/SKILL.md
git commit -m "feat(plan): add lighting fixture category, tighten camera constraints"
```

---

### Task 3: generate/SKILL.md — 灯具必备 + 构图约束更新

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate/SKILL.md:28-67`（必备物件 + 构图规则）

**Step 1: 必备物件清单表格加灯具行**

在 `generate/SKILL.md` 的「必备物件清单」表格中，在装饰物件行之前新增灯具行：

```markdown
| 灯具 | 台灯/落地灯/吸顶灯/ScreenBar/灯带，至少 1 件可亮灯具。**日光模式灯不亮但在画面中，夜景模式灯亮起** | 1+ |
```

**Step 2: 更新「光线自然规则」bullet**

将现有的光线自然规则（第 65 行附近）替换为更明确的双模式描述：

旧：
```
- **光线自然规则：** 白天场景只使用自然光（窗光），台灯/灯带等人工光源保持关闭状态（物件仍可出现但不发光）；夜间场景才使用人工光源
```

新：
```
- **灯具双模式规则：** 所有图必须包含灯具（台灯/ScreenBar/灯带等）。日光模式（Light）：灯具在画面中但不亮，描述为 "turned off, present but unlit"，主光源为窗光 5500-6500K；夜景模式（Night）：灯具亮起，描述为 "turned on, emitting warm/cool glow"，主光源为灯具+屏幕光+LED灯带 3500-5000K
```

**Step 3: 更新模块 1 固定前缀中的机位描述**

将模块 1 的固定前缀更新：

旧：
```
Wide-angle 24mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
```

新：
```
Wide-angle 24-35mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
Camera position elevated at 140-160cm height, front-facing with 15-25 degree downward angle, horizontal deviation less than 20 degrees from center. Slight overhead perspective showing desk surface layout clearly while maintaining full room context.
```

**Step 4: 更新模块 3 差异化变量中的机位微调选项**

旧：
```
- **机位微调**：正面平视 / 略低仰视 / 略高俯视（均为正面中心机位，禁止侧面或角落视角）
```

新：
```
- **机位微调**：正面稍俯视 15°/ 正面稍俯视 20° / 正面稍俯视 25°（均为正面中心机位，水平偏幅 < 20°，机位高度 140-160cm，禁止平视、仰视、侧面或角落视角）
```

**Step 5: 更新图组编排参考表的视角建议**

将所有 "正面广角" 改为 "正面稍俯视广角"：

旧：
```
| 图1（封面） | 信息流吸引点击 | 正面广角全景，核心产品全入镜 |
| 图2 | 氛围变体 | 正面广角，暗调/夜景灯光 |
...
```

新：
```
| 图1（封面） | 信息流吸引点击 | 正面稍俯视广角全景，核心产品全入镜 |
| 图2 | 氛围变体 | 正面稍俯视广角，暗调/夜景灯光 |
| 图3 | 展示重点 | 正面稍俯视广角，突出墙面陈列系统 |
| 图4 | 色调变体 | 正面稍俯视广角，同布局但暖/冷色调 |
| 图5 | 风格变体 | 正面稍俯视广角，不同子风格主题 |
| 图6 | 氛围收尾 | 正面稍俯视广角，最大化视觉冲击 |
```

**Step 6: Commit**

```bash
git add skills/xiaohongshu-replicator/generate/SKILL.md
git commit -m "feat(generate): add lighting fixture rules, tighten camera to overhead angle"
```

---

### Task 4: generate/SKILL.md — 双模式提示词翻转规则

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate/SKILL.md`（在「生成执行」章节之前插入新章节）

**Step 1: 在「生成执行」章节之前插入「双模式提示词翻转」章节**

在 `## 生成执行` 之前插入：

```markdown
## 双模式提示词翻转（Phase 5 使用）

当 Phase 4 review 选出 6 张图后，Phase 5 需要为每张生成光线翻转版本。此章节定义翻转规则。

### 翻转判定

分析每张选中图的提示词，判定其当前光线模式：
- 含 "natural daylight" / "morning light" / "window light" / "sunlight" → **Light 模式**
- 含 "evening" / "night" / "ambient" / "LED" / "screen glow" → **Night 模式**

### 翻转规则（仅修改以下段落，其余保持不变）

#### Light → Night 翻转

| 段落 | 改写规则 |
|------|---------|
| 风格定位行 | 在 aesthetic 前加 "evening ambient" |
| 色彩指令 | 降低白色/自然光占比 10-15%，增加 "warm light reflections on surfaces"、"screen glow casting colored tints" |
| 光线指令 | 替换自然光描述为灯具光源："desk lamp at 3500K as warm accent"、"monitor screens at 6500K as primary light"、"LED strip behind desk at 4000K creating wall wash halo"。色温 3500-5000K，光比 1:3 |
| 灯具描述 | 将 "turned off, present but unlit" 改为 "turned on, emitting warm/cool glow, visible light pool on desk surface" |
| 窗户描述 | 将 "daylight entering through window" 改为 "dark evening sky visible through window, no natural light" |
| 负面提示 | 加 "no complete darkness, no natural daylight in night scene" |

#### Night → Light 翻转

| 段落 | 改写规则 |
|------|---------|
| 风格定位行 | 将 "evening"/"night" 替换为 "natural daylight" |
| 色彩指令 | 提高白色/自然光占比 10-15%，去除人工光色彩描述（"screen glow"、"LED"、"warm reflections"），加 "bright natural illumination" |
| 光线指令 | 替换人工光为："Soft natural daylight entering through window at 5500-6500K, even illumination, light ratio 1:1.5"。关闭所有灯具 |
| 灯具描述 | 将 "turned on, emitting glow" 改为 "turned off, present but unlit, decorative only" |
| 窗户描述 | 将 "dark evening sky" 改为 "soft daylight entering through window with sheer curtain" |
| 负面提示 | 加 "no artificial colored light in daytime scene, no LED glow, no screen-dominant lighting" |

### 双模式 prompts.md 输出

保存为 `dual_prompts.md`，格式：

```markdown
## Dual Image 1 (翻转 image_N 的 light/night 对应版本)
[翻转后的完整提示词]

---

## Dual Image 2
[翻转后的完整提示词]

---

...（共 6 张）
```

### 双模式生图执行

```bash
python generate_image.py dual_prompts.md ./ --count 3 --prefix dual
```

- 每张生成 3 个变体
- 共 18 张候选
- 输出命名：`dual_N_vM.png`
```

**Step 2: Commit**

```bash
git add skills/xiaohongshu-replicator/generate/SKILL.md
git commit -m "feat(generate): add dual-mode prompt flip rules for light/night"
```

---

### Task 5: review/SKILL.md — 支持双模式 review

**Files:**
- Modify: `skills/xiaohongshu-replicator/review/SKILL.md`（在末尾追加双模式 review 章节）

**Step 1: 在文件末尾追加「双模式审核」章节**

在 `review/SKILL.md` 末尾追加：

```markdown
## 双模式审核（Phase 6）

Phase 5 生成 18 张双模式候选图后，进入双模式审核。

### 输入

- **18 张双模式候选图**（`dual_N_vM.png`，6 张 × 3 版本）
- **原始 6 张选中图**（`image_1.png` ~ `image_6.png`，作为配对参照）
- **dual_prompts.md**（翻转后的提示词）

### 评估维度（在原 3 维度基础上增加配对一致性）

#### 维度 4: 配对一致性

- 翻转版与原图的**构图布局**是否一致（物件位置、空间关系）
- 翻转版与原图的**物件清单**是否一致（不多不少）
- **光线氛围**是否成功翻转（日光↔夜景转换明显）
- 两张并排时是否形成**视觉对比感**（同一空间的昼夜变化）
- **评分：1-5 分**

### 选图逻辑

#### 第一轮：版本内选优
每张图的 3 个翻转版本中，选综合 4 维度评分最高的 1 张。

#### 第二轮：配对协调性
将 6 对配对（原图 + 翻转版）整体评估：
- 每对的构图是否足够一致
- 光线翻转是否足够明显
- 12 张整组浏览体验是否流畅

### 输出

追加到 `review.md`，格式：

```markdown
## 双模式审核

### 逐图评分表

| 图片 | 视觉质量 | 风格一致 | 产品自然 | 配对一致 | 总分 | 是否推荐 |
|------|---------|---------|---------|---------|------|---------|
| dual_1_v1 | 4 | 5 | 3 | 4 | 16 | ✅ |
| dual_1_v2 | 3 | 5 | 4 | 3 | 15 | 备选 |
| dual_1_v3 | 2 | 4 | 2 | 2 | 10 | ❌ |
| ... | | | | | | |

### 推荐配对组合

| 配对 | 原图（Light/Night） | 翻转版（Night/Light） | 配对一致性评分 |
|------|-------------------|---------------------|-------------|
| 1 | image_1.png (light) | dual_1_v1.png (night) | 4/5 |
| 2 | image_2.png (night) | dual_2_v3.png (light) | 5/5 |
| ... | | | |
```

### 审核后用户确认

```
🌗 双模式审核完成，6 对配对已推荐。

你可以：
- 回复「通过」→ 整理配对，进入封面生成
- 「第N对换vM版本」→ 替换某对的翻转版
- 「重新生成第N张翻转版」→ 重新生成 3 个变体
```

**用户回复「通过」后，执行配对整理：**
1. 判定每对中哪张是 light、哪张是 night
2. 重命名为 `image_N_light.png` 和 `image_N_night.png`
3. 删除所有 `dual_N_vM.png` 候选变体
```

**Step 2: Commit**

```bash
git add skills/xiaohongshu-replicator/review/SKILL.md
git commit -m "feat(review): add dual-mode review with pairing consistency dimension"
```

---

### Task 6: 主 SKILL.md — 新增双模式流程 + 更新输出结构

**Files:**
- Modify: `skills/xiaohongshu-replicator/SKILL.md:76-258`（执行流程 + 各阶段详细说明 + 打包输出）

**Step 1: 更新执行流程图（第 78-113 行）**

将执行流程替换为包含双模式的新流程：

```markdown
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
  ├── 3维度评估18张候选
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
```

**Step 2: 在各阶段详细说明中插入 Phase 5 和 Phase 6**

在 Phase 4 详细说明之后、Phase 5（原 cover）之前，插入：

```markdown
### Phase 5：双模式生成

**前置条件：** Phase 4 review 通过，6 张图已选定并重命名为 `image_1.png` ~ `image_6.png`。

执行步骤：
1. 读取 `prompts.md`，分析每张选中图对应的提示词
2. 判定每张图的光线模式（light / night）
3. 按 `generate/SKILL.md` 的「双模式提示词翻转」规则，为每张生成对应翻转提示词
4. 输出 `dual_prompts.md`
5. 调用 generate_image.py 生成候选图：
   ```bash
   python generate_image.py dual_prompts.md ./ --count 3 --prefix dual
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

调用 `xiaohongshu-replicator:review`（双模式审核流程），传入：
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
```

**Step 3: 将原 Phase 5/6 重编号为 Phase 7/8**

- 原 Phase 5（cover）→ Phase 7
- 原 Phase 6（打包输出）→ Phase 8

**Step 4: 更新打包输出的文件结构**

将 Phase 8 的输出文件列表更新为 12 张图 + 封面：

```markdown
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
```

**Step 5: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat(replicator): add dual-mode phases, update output to 12 images"
```

---

### Task 7: 验证 + 最终提交

**Step 1: 检查所有 SKILL.md 文件语法完整性**

快速通读 4 个文件，确认：
- [ ] Markdown 格式无损坏（代码块闭合、表格对齐）
- [ ] Step/Phase 编号连续无跳跃
- [ ] 所有交叉引用正确（如 generate 引用 plan 输出格式）
- [ ] 必备品类数量在所有文件中一致（plan: 7 品类 + 装饰, generate: 7 品类 + 装饰）

**Step 2: 检查 generate_image.py 的 --prefix 参数支持**

```bash
python skills/xiaohongshu-replicator/generate/generate_image.py --help
```

确认是否已支持 `--prefix` 参数。如果不支持，需要新增该参数（将输出文件名从 `image_N_vM.png` 改为 `{prefix}_N_vM.png`）。

**Step 3: 如需修改 generate_image.py，添加 --prefix 参数**

在 argparse 中添加：
```python
parser.add_argument('--prefix', default='image', help='Output filename prefix (default: image)')
```

在输出文件名生成处使用 `args.prefix` 替代硬编码的 `image`。

**Step 4: 运行测试（如有）**

```bash
python skills/xiaohongshu-replicator/cover/test_generate_cover.py
```

确认封面生成脚本测试仍通过。

**Step 5: Final commit（如有额外改动）**

```bash
git add -A
git commit -m "feat(replicator): dual-mode + diversity + camera constraints iteration complete"
```
