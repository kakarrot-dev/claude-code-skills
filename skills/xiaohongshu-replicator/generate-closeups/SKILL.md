---
name: xiaohongshu-replicator:generate-closeups
description: 分析已生成的全景图，推荐 3-4 个特写角度并生成对应配图
---

# 生成特写图

## 职责

读取已生成的全景图（image_1.jpg），分析图中可见产品和空间区域，**生成结构化 JSON 锁定所有物体外形与空间位置**，推荐 3-4 个特写角度，生成对应提示词并调用 Poe API 出图。

特写图的一致性基准是**已生成的全景图**，而非参考图。

## 知识体系

- **数码发烧友**：判断哪些产品最值得特写（旗舰外设/主角产品/发烧级配件）
- **家装实用性合理性**：特写角度覆盖不同功能区域
- **空间美学艺术性**：特写构图的美感（浅景深、前中后景、留白位置）

## 输入

- `{参考文件夹}/out/image_1.jpg`（已生成的全景图）
- 视觉风格锚定卡（来自对话上下文，由 analyze 生成）
- 选品清单（来自对话上下文，含主角产品和特殊物件标注）
- （可选）Active Style DNA：`/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md`
  - 若文件存在，读取后叠加到特写图提示词的摄影参数和限制规则

## 执行步骤

### 1. 分析全景图 → 生成 scene-objects.json

仔细读取 image_1.jpg，**逐物体识别并输出结构化 JSON**，写入 `{参考文件夹}/out/scene-objects.json`。

这份 JSON 是全部特写图的**唯一外形真相源**，特写提示词必须从此 JSON 取值，禁止凭记忆重新描述。

**JSON Schema：**

```json
{
  "scene": {
    "desk": {
      "material": "桌面材质（如 walnut wood）",
      "color": "桌面颜色（如 deep warm brown）",
      "finish": "表面处理（如 matte with natural wood grain）"
    },
    "wall": {
      "color": "墙面颜色/光照效果",
      "lighting": "墙面灯光描述"
    },
    "desk_mat": {
      "brand": "品牌",
      "model": "型号",
      "color": "颜色",
      "material": "材质",
      "size": "尺寸描述",
      "position": "桌面上的位置"
    },
    "ambient": {
      "overall_tone": "整体色调（如 warm amber-orange）",
      "saturation": "饱和度（如 high）",
      "time_of_day_feel": "时段感（如 evening/night）"
    }
  },
  "objects": [
    {
      "id": "唯一标识（如 monitor、keyboard、mouse）",
      "brand": "品牌",
      "type": "产品类型",
      "model": "型号",
      "position": {
        "zone": "left / center / right",
        "depth": "foreground / midground / background",
        "height": "desk_level / above_desk / wall_mounted / floor_level",
        "vertical_offset": "相对桌面的高度描述（如 wall shelf ~40cm above desk surface）",
        "relative_to": "相对其他物体的位置（如 to the right of keyboard, between two speakers）"
      },
      "appearance": {
        "color": "主颜色",
        "secondary_color": "次要颜色（如有）",
        "material": "材质",
        "finish": "表面处理（matte/glossy/brushed/anodized 等）",
        "shape": "外形描述（越具体越好，如 compact retro rounded egg-shape）",
        "size": "相对尺寸描述（如 compact, same width as keyboard, palm-sized）",
        "distinctive_features": [
          "标志性外观特征1（如 concentric driver with copper-gold ring）",
          "标志性外观特征2（如 96% compact layout with aluminum case）"
        ]
      },
      "lighting_interaction": "该物体在全景图中的受光表现（如 warm orange rim light on top edge, cool blue fill on front face）"
    }
  ]
}
```

**识别要求（逐项不可遗漏）：**

**核心桌搭产品：**
- 显示器：品牌/型号/尺寸/边框颜色/屏幕内容/支架类型
- 键盘：品牌/型号/配列/壳体颜色+材质/键帽颜色+风格/独特设计
- 鼠标：品牌/型号/外形轮廓/颜色/材质/尺寸比例/独特造型特征
- 桌垫：颜色/材质/大小
- 耳机：颜色/挂放位置（若可见）
- 主机/Mac 主机：位置/机箱外观（若可见）
- 特殊物件：位置/摆放方式/外形细节（若可见）

**技术产品：**
- 手柄/掌机/手机/笔记本/耳放等：品牌外观特征/颜色/位置

**日常物品与装饰品：**
- 绿植：植物种类/花盆颜色+材质/整体高度/安装位置和高度
- 饮品：品牌/容器类型/颜色/数量/摆放状态
- 时钟/灯牌/摆件等：品牌/显示内容/外壳颜色/发光颜色

**⚠️ 重点关注小物件**：鼠标、手柄、时钟等小体积物件是跨图一致性最容易出问题的，必须在 JSON 中提供**极其详细**的外形描述，包括：
- 精确的形状轮廓（不能只写"mouse"，要写清楚是蛋形/对称/人体工学/扁平等）
- 精确的颜色（不能只写"dark"，要写清楚是 dark gray matte / glossy black / charcoal 等）
- 尺寸比例（相对键盘的大小比例）
- 品牌标志性设计语言（如怒喵的复古圆润蛋形、Xbox手柄的非对称摇杆布局）

**⚠️ 重点关注高度和垂直位置**：壁挂搁板、绿植、挂画等高于桌面的物体，必须在 `vertical_offset` 中明确其相对桌面的高度（如"shelf edge approximately 35cm above desk surface"），避免特写图中物体高度与全景图不一致。

写入 JSON 后，**自动从 JSON 生成本场景专属的自检清单**，写入 `{参考文件夹}/out/checklist.md`，并在对话中展示。

**自检清单生成规则：** 遍历 `scene-objects.json` 中的 `objects` 数组，为每个物体生成一条检查项，格式如下：

```
🔍 本场景自检清单（自动生成自 scene-objects.json）

对每张特写图，逐项与全景图（image_1.jpg）比对：

- [ ] **{object.id}**（{object.brand} {object.model}）：{object.appearance.shape}，{object.appearance.color} {object.appearance.finish}
  [若有 distinctive_features] 关键特征：{逐条列出}
  [若有 vertical_offset] 高度基准：{object.position.vertical_offset}
- [ ] ...（每个物体一条）
- [ ] **整体色调**：{scene.ambient.overall_tone}，饱和度 {scene.ambient.saturation}
```

此清单在后续每张特写图生成后用于逐项比对，也供 review 阶段使用。

---

### 2. 推荐特写角度

基于全景图分析，推荐 3-4 个特写角度，每个角度说明：
- 拍摄区域（桌面哪个区域）
- 主角产品（该特写的视觉焦点）
- 拍摄理由（为什么值得特写）
- **涉及的物体 ID 列表**（对应 JSON 中的 id，明确本张图会出现哪些物体）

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
  区域：桌面中区
  焦点：keyboard + mouse
  涉及物体：keyboard, mouse, desk_mat, clock(背景虚化), monitor(背景虚化)
  理由：外设质感突出，键帽颜色与整体色调形成点缀

图3：音响+显示器游戏画面
  区域：桌面左区望向中区
  焦点：speaker_left + monitor
  涉及物体：speaker_left, monitor, screenbar, keyboard(背景), controller
  理由：白色音响+暖橙墙光冷暖对比，展示影音沉浸感

图4：氛围细节特写
  区域：桌面中区偏下
  焦点：clock
  涉及物体：clock, keyboard(背景虚化), monitor(背景虚化), desk_mat
  理由：情绪表达核心，绿色LED与暖橙形成互补色

图5：生活细节
  区域：桌面右区 + 墙面
  焦点：drinks + plant
  涉及物体：drinks, plant, speaker_right(边缘), desk
  理由：生活感细节，暖色三角构图
```

---

### 3. 生成特写提示词

**前置：读取 Style DNA 底座（与 generate-panorama 一致）**

```bash
cat "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/active-style-dna.md" 2>/dev/null
```

若存在：将「技术真实感」参数叠加到摄影参数，「禁止元素」追加到限制规则。

**⚠️ 核心规则：所有物体描述必须从 scene-objects.json 逐字段取值，禁止凭记忆/印象重写。**

为每张特写图生成完整提示词，包含七模块（同 generate-panorama，差异如下）：

**③ 场景基准声明（特写图固定写法 — 从 JSON 取值）**

```
[Scene] Same room and desk as shown in the overview shot (image_1).
CRITICAL — STRICTLY maintain EXACT product appearances from the panorama. Every object below MUST match image_1 precisely in shape, color, material, and size:

[遍历本张图涉及的物体 ID，从 scene-objects.json 逐字段复制]
- {object.brand} {object.model} {object.type}: {object.appearance.shape}, {object.appearance.color} {object.appearance.material} {object.appearance.finish}, {object.appearance.distinctive_features 逐条列出}, size: {object.appearance.size}, positioned {object.position.relative_to}
  [若物体高于桌面] Height reference: {object.position.vertical_offset}
  [逐个物体重复以上格式]

CONSISTENCY ENFORCEMENT:
- DO NOT change any object's shape, color, or material from the reference panorama
- Small objects (mouse, controller, clock) must EXACTLY match their panorama appearance
- Wall-mounted items must maintain the SAME height relative to desk as in the panorama
```

**④ 本图拍摄角度（按推荐角度填写）**

```
[This shot] [角度描述]
Composition trending toward [left/center/right],
[主体产品（从 JSON 取 brand+model）] as focal point,
negative space in [方向] for text overlay,
[景深描述：前景虚化 → 主体清晰 → 背景虚化]
```

**⑦ 摄影参数（按角度类型选焦距）**

- 键盘/鼠标特写：`85mm f/1.8`
- 显示器+桌面：`35mm f/1.8`
- 氛围细节：`50mm f/1.4`
- 主角产品特写：按产品类型判断

**⑧ 限制规则（追加一致性约束）**

在标准限制规则之后追加：
```
CONSISTENCY: Every visible object MUST match the reference panorama (image_1) in shape, color, material, and relative position. Pay special attention to small objects — mouse shape, controller layout, clock display text, plant height on shelf.
```

---

### 4. 写入 prompts.md 并调用 Poe API

在 `{参考文件夹}/out/prompts.md` 中追加特写图章节（`## Image 2` 起），然后调用：

```bash
python "$HOME/.claude/skills/xiaohongshu-replicator/generate-images/generate_image.py" \
  "{参考文件夹}/out/prompts.md" \
  "{参考文件夹}/out" \
  --index 2
```

（逐张生成，index 依次递增；或批量生成时不传 --index 则生成全部未生成的图）

生成完成后，在对话中展示所有特写图，**并用 checklist.md 逐项比对每张图与全景图的一致性**。若发现不通过项，主动标注问题并建议重新生成，再进入审核阶段。
