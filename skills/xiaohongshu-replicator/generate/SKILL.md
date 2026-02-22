---
name: xiaohongshu-replicator:generate
description: 批量生图：基于选题方案和风格DNA生成6张灵感图提示词，调用Poe API生成18张候选图
---

# 批量生图（Generate）

## 职责

为每张图生成独立提示词，调用 Poe API 批量生成候选图。

## 输入

- 选题方案中的**图组编排表**（6 张图的视角/焦点/差异点）
- **style-dna.md**（风格 DNA）

## 核心规则

- 每张图**完全独立生成**，不参考其他图
- 风格一致性由 style-dna.md 保证，不靠图片互相参考
- 分辨率严格 **1080×1440**（3:4 竖版），直接在提示词中要求
- 不写具体品牌型号（高辨识度产品除外）
- 拥抱 **editorial / 设计感**美学，不假装手机拍照
- **全景视角约束**：所有图必须为正面广角全景（24mm），展示完整空间从墙到墙，禁止角落特写或局部裁切

## 必备物件清单

**每张图必须包含以下 6 大品类，缺一不可：**

| 品类 | 说明 | 最低数量 |
|------|------|---------|
| 显示器 | **必须双屏**，使用 LG/Samsung/Apple 品牌 + 显示器支架（禁止底座） | 2 |
| 键盘 | 与风格匹配的键盘 | 1 |
| 鼠标 | 与键盘同色系 | 1 |
| 耳机 | 头戴式挂架上或放桌面，入耳式不算 | 1 |
| 音箱 | 桌面两侧对称摆放，增强画面丰富度 | 1对 |
| 椅子 | 人体工学椅或电竞椅，展示完整工作站 | 1 |
| 装饰 | 绿植/蜡烛/香薰/art print/时钟等，至少1件 | 1+ |

**注意：**
- 即使是极简风，这 6 类也必须出现，通过材质/色系/摆放的克制来体现极简，而非减少物件
- **显示器强制规则：** 所有图必须使用双屏配置，显示器品牌限 LG / Samsung / Apple，全部使用显示器支架（单臂或双臂），禁止使用显示器自带底座
- **屏幕内容规则：** 显示器必须显示真实的 Windows 或 macOS 桌面界面（含任务栏/Dock、桌面图标、打开的应用窗口等），禁止纯壁纸/纯色/关机黑屏。屏幕不得出现反光、镜面高光或过曝，保持屏幕内容清晰可读
- **屏幕一致性规则：** 双屏必须显示同一操作系统（禁止一屏 Win 一屏 macOS 穿帮）。屏幕 OS 必须与画面中可见的主机匹配：有 Mac mini / MacBook 外接时显示 macOS，有 PC 主机时显示 Windows。Mac 主机可以是桌面上的 Mac mini 或合盖竖立的 MacBook 外接双屏
- **光线自然规则：** 白天场景只使用自然光（窗光），台灯/灯带等人工光源保持关闭状态（物件仍可出现但不发光）；夜间场景才使用人工光源
- 耳机可以挂在搁板上的耳机架、显示器侧面、或放在桌面，但必须可见
- 6 张图之间各品类的具体产品/品牌可以不同，增加多样性

## 提示词结构（3 模块）

### 模块 1: 格式 + 风格定位 + 全景视角

固定前缀，每条提示词都必须以此开头：

```
VERTICAL PORTRAIT, 1080x1440 pixels, 3:4 aspect ratio.
Editorial desk setup photography, [风格名] aesthetic.
Full room panoramic view, shot from front center showing the entire space from wall to wall.
Wide-angle 24mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
```

### 模块 2: 场景描述

从 style-dna.md 提取，组合成自然描述段落：

- **空间美学** → 设计流派 + 材质语言
- **色彩美学** → 主色 + 辅色 + 点缀色
- **光线系统** → 主光源 + 方向 + 色温分层
- **标配物件** → 选择 5-8 个核心物件，用品类+视觉特征描述
- **禁止元素** → 转为 negative prompt，必须包含 `no cropped corner view, no close-up, no side angle, no L-shaped desk corner`

### 模块 2.5：预算视觉约束（条件激活）

**仅当 plan 阶段指定了预算范围时激活此模块，追加到场景描述之后。**

#### 低预算（≤¥5,000）
```
Budget-conscious setup. Compact single-desk arrangement, efficiently organized with 3-5 key items each serving clear purpose. Clean laminate or basic wood surfaces, fabric and plastic accents. Simple lighting with 1-2 sources: one desk lamp and soft screen glow. Minimal but intentional decoration. Smart use of small space.
```

#### 中预算（¥5,000-20,000）
```
Well-appointed desk setup. Balanced mix of function and style with 6-8 visible items including quality peripherals and a few statement pieces. Solid wood desk surface with metal accents. Layered lighting from 3-4 sources creating depth. Thoughtful cable management and organized accessories.
```

#### 高预算（¥20,000-50,000）
```
Premium dedicated workspace. Curated collection of 8-12 items including high-end gear and display pieces. Premium wood surfaces, brushed aluminum accents, glass display elements. Multi-zone lighting design with ambient, accent, and task layers. Spacious layout with intentional negative space.
```

#### 旗舰预算（>¥50,000）
```
Dream studio setup. Gallery-like dedicated space with 12+ items forming a comprehensive ecosystem. Custom furniture, designer pieces, studio-grade equipment. Professional multi-zone lighting with smart integration. Expansive layout, every detail curated to perfection.
```

**选择规则：** 根据 plan 阶段的预算参数，选择对应的约束段落追加到模块 2 末尾。若内容角色为「预算分级」，同一篇笔记中不同图使用不同预算约束。

### 模块 3: 差异化变量

每张图不同的部分（在全景视角约束下做差异化）：

- **机位微调**：正面平视 / 略低仰视 / 略高俯视（均为正面中心机位，禁止侧面或角落视角）
- **焦点产品**：不同物件作为画面重心
- **色调微调**：同风格下的冷暖变体
- **光线变化**：日光 / 暖光夜景 / RGB氛围光

## 图组编排参考

| 位置 | 作用 | 视角建议 |
|------|------|---------|
| 图1（封面） | 信息流吸引点击 | 正面广角全景，核心产品全入镜 |
| 图2 | 氛围变体 | 正面广角，暗调/夜景灯光 |
| 图3 | 展示重点 | 正面广角，突出墙面陈列系统 |
| 图4 | 色调变体 | 正面广角，同布局但暖/冷色调 |
| 图5 | 风格变体 | 正面广角，不同子风格主题 |
| 图6 | 氛围收尾 | 正面广角，最大化视觉冲击 |

> **禁止**：侧面视角、角落L形构图、局部特写裁切。所有图必须展示完整桌面+墙面空间。

## 品牌白名单（分层）

### Tier 1：全球知名（AI 渲染辨识度极高，提示词直接用品牌名）
```
Marshall, iMac, Apple, PlayStation 5, Xbox, Nintendo Switch,
Samsung Odyssey, Coca-Cola, IKEA DETOLF, Razer, Alienware
```

### Tier 2：赛道知名（提示词可用品牌名，生成后需 review 确认辨识度）
```
Logitech, Keychron, Corsair, HyperX, SteelSeries,
Dell UltraSharp, LG UltraFine, BenQ ScreenBar,
Kanto, Edifier, JBL,
NZXT, Lian Li,
Herman Miller, Secretlab,
IKEA SKÅDIS, IKEA Alex, IKEA Karlby
```

### Tier 3：平价/国产品牌（提示词只用品类+视觉特征描述，文案中用品牌名）

Tier 3 品牌**不在提示词中使用品牌名**，改用视觉特征描述：
- 小米/米家 → "compact white smart device"
- 公牛/绿联 → "minimal white cable organizer"
- AOC/HKC → "budget monitor with thin black bezel"
- 网易严选 → "简约风格+品类描述"

### 使用规则
- **Tier 1**：提示词直接写品牌名
- **Tier 2**：提示词可写品牌名，review 阶段检查是否渲染准确
- **Tier 3**：提示词只用「品类+视觉特征」，文案中标注真实品牌名

## 生成执行

### 1. 输出 prompts.md

保存到 `prompts.md`，格式：

```markdown
## Image 1
[完整提示词]

---

## Image 2
[完整提示词]

---

...（共6张）
```

### 2. 调用 generate_image.py

```bash
python generate_image.py prompts.md ./ --count 3
```

- 每张生成 **3 个版本**
- 共 **18 张**候选图
- 输出命名：`image_N_vM.png`

### 3. 如需重生成某张

```bash
python generate_image.py prompts.md ./ --index 3 --count 3
```

仅重新生成第 3 张的 3 个版本。

## 质量自检

生成完成后快速检查每张图：
- [ ] 是否竖版 3:4
- [ ] 是否有明显畸形（手指、物体变形）
- [ ] 是否有文字乱码
- [ ] 风格是否匹配 DNA

有问题的立即标记，后续 review 阶段处理。
