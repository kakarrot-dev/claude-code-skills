---
name: xiaohongshu-replicator:generate
description: 消费 plan 输出的执行指令包，组装提示词并调用 Poe API 批量生成候选配图。由主入口路由调用。
user-invocable: false
---

# 批量生图（Generate）

## 职责

消费 plan 子 skill 输出的**每张图执行指令包**（动态食谱），组装最终提示词，调用 Poe API 批量生成候选图。

generate 是**执行者**，不做创作决策——构图、色彩、光线、选品均由 plan 决定。

## 输入

- plan 输出的**每张图执行指令包**（含构图/色彩/光线/布局/选品指令，均为英文）
- plan 输出的**差异化变量**（机位/色调/光线微调）

## 核心规则

- 每张图**完全独立生成**，不参考其他图
- 风格一致性由 plan 的执行指令包保证，不靠图片互相参考
- 分辨率严格 **1080×1440**（3:4 竖版），直接在提示词中要求
- 不写具体品牌型号（高辨识度产品除外）
- 拥抱 **editorial / 设计感**美学，不假装手机拍照
- **构图模式约束**：每张图的构图模式由 plan 的「构图分配」指定（front-wide / overhead-45 / diagonal / doorframe / split-ab），默认 front-wide。6 张图至少使用 2 种不同构图模式

## 必备物件清单

**每张图必须包含以下 7 大品类 + 装饰物件，缺一不可：**

| 品类 | 说明 | 最低数量 |
|------|------|---------|
| 显示器 | **必须双屏**，使用 LG/Samsung/Apple 品牌 + 显示器支架（禁止底座） | 2 |
| 键盘 | 与风格匹配的键盘 | 1 |
| 鼠标 | 与键盘同色系 | 1 |
| 耳机 | 头戴式（Sennheiser/Beyerdynamic/Bose/AirPods Max），挂架或桌面 | 1 |
| 音箱 | 桌面两侧对称摆放，增强画面丰富度 | 1对 |
| 椅子 | 人体工学椅或电竞椅，展示完整工作站 | 1 |
| 灯具 | 台灯/落地灯/吸顶灯/ScreenBar/灯带，至少 1 件可亮灯具。**日光模式灯不亮但在画面中，夜景模式灯亮起** | 1+ |
| 装饰物件 | 见下方「空间层次填充规则」 | 8+ |

## 空间层次填充规则

装饰物件不按品类硬分配，而是从**家装设计 + 空间美感**角度，按三个空间层次自然填充：

| 空间层 | 区域 | 填充原则 | 示例物品 |
|--------|------|---------|---------|
| **墙面层** | 显示器上方到天花板 | 视觉背景支撑，避免大面积空白墙。显示器上方至少 2 件陈列物 | 书架、挂画/海报框、洞洞板+配件、相框、黑胶唱片、投影幕布、搁板摆件 |
| **桌面层** | 桌面从左到右 | 核心设备之外的空隙自然填充。左右两翼各 1-2 件非核心物品，前景（键盘前方）放 1-2 件生活小物增加纵深感 | 咖啡杯、水杯、iPhone支架、AirPods、笔记本、笔筒、收纳托盘、扩展坞、耳放/DAC、书立+书籍、纸巾盒、iPad、掌机 |
| **氛围层** | 贯穿整个空间 | 灯光/植物/蜡烛等营造空间的呼吸感和温度 | ScreenBar、氛围灯带、小型氛围灯、蜡烛/香薰、绿植、干花、水培 |

**空间填充硬性规则：**
- 装饰物品总量 **≥8 件**（不含 6 大核心设备品类）
- 墙面层 ≥2 件，桌面层 ≥4 件，氛围层 ≥1 件
- 物品分散在三个景深层（前景/中景/背景），禁止所有装饰堆在同一区域
- 追求**视觉平衡**而非数量堆砌——遵循家装设计+空间美感原则

**注意：**
- 即使是极简风，这 6 类也必须出现，通过材质/色系/摆放的克制来体现极简，而非减少物件
- **显示器强制规则：** 所有图必须使用双屏配置，显示器品牌限 LG / Samsung / Apple，全部使用显示器支架（单臂或双臂），禁止使用显示器自带底座
- **显示器外观一致性规则：** 双屏必须使用相同品牌、相同型号、相同边框颜色的显示器（禁止一黑一白、一宽一窄等不匹配组合）。所有显示器必须是**窄边框或无边框**设计（提示词中必须写明 "thin bezel" 或 "borderless"），禁止粗边框显示器
- **屏幕内容规则：** 显示器必须显示真实的 Windows 或 macOS 桌面界面（含任务栏/Dock、桌面图标、打开的应用窗口等），禁止纯壁纸/纯色/关机黑屏。屏幕不得出现反光、镜面高光或过曝，保持屏幕内容清晰可读
- **屏幕一致性规则：** 双屏必须显示同一操作系统（禁止一屏 Win 一屏 macOS 穿帮）。屏幕 OS 必须与画面中可见的主机匹配：有 Mac mini / MacBook 外接时显示 macOS，有 PC 主机时显示 Windows。Mac 主机可以是桌面上的 Mac mini 或合盖竖立的 MacBook 外接双屏
- **主机必须可见规则：** 无论屏幕亮或灭，画面中都必须有主机出现（Mac mini 放桌面、MacBook 合盖竖立在支架上、或 PC 主机放桌下/桌面均可）。没有主机的桌搭不完整、不真实。提示词中必须明确描述主机的类型、位置和外观
- **灯具双模式规则：** 所有图必须包含灯具（台灯/ScreenBar/灯带等）。日光模式（Light）：灯具在画面中但不亮，描述为 "turned off, present but unlit"，主光源为窗光 5500-6500K；夜景模式（Night）：灯具亮起，描述为 "turned on, emitting warm/cool glow"，主光源为灯具+屏幕光+LED灯带 3500-5000K
- 耳机可以挂在搁板上的耳机架、显示器侧面、或放在桌面，但必须可见
- 6 张图之间各品类的具体产品/品牌可以不同，增加多样性

## 构图模式库

每张图的构图模式由 plan 的「营销策略指令 → 构图分配」指定。generate 按指定的模式 ID 选择对应的提示词指令。

### front-wide（正面广角全景，默认）

```
Full room panoramic view, shot from front center showing the entire space from wall to wall.
Wide-angle 24-35mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
Camera position elevated at 140-160cm height, front-facing with 15-25 degree downward angle, horizontal deviation less than 20 degrees from center.
```

**约束：** 严格全景，所有物件完整入画。

### overhead-45（俯拍 45°）

```
45-degree overhead angle looking down at desk surface and surrounding space.
Medium-wide lens 35-50mm, deep depth of field f/5.6.
Camera position elevated at 180-200cm height, angled 40-50 degrees downward from horizontal.
Desk surface layout clearly visible, wall decorations partially visible in upper portion.
Warm ambient lighting emphasizing desk surface textures and object details.
```

**约束：** 桌面主体完整，允许墙面上方超出画幅。

### diagonal（对角线构图）

```
Diagonal composition from room corner, creating dynamic perspective lines converging toward desk area.
Wide-angle 24-35mm lens, selective depth of field f/2.8-4.0 with desk area in sharp focus.
Camera position at 130-150cm height, 30-45 degree angle from desk front-center.
Cold-warm color contrast between foreground shadows and background warm lighting.
```

**约束：** 桌面核心区（显示器+桌面设备）必须完整，允许前景有虚化的环境元素（植物/书架边缘）。

### doorframe（门框窥探）

```
Shot through doorframe or architectural opening, room interior with desk setup visible beyond the threshold.
Doorframe/archway edges visible on left and right sides of image creating natural vignette frame.
Medium lens 35-50mm, deep depth of field f/5.6.
Voyeuristic framing creating sense of discovering a private space.
Warm interior light contrasting with darker doorframe foreground.
```

**约束：** 桌面主体必须完整可见，门框/建筑结构可裁切画面边缘。

### split-ab（A/B 分屏对比）

```
Split-screen comparison layout. Top half and bottom half show two different desk setup designs in the same room structure.
Clear horizontal dividing line at image center.
Both halves use matching camera angle (front-wide 24mm) for fair comparison.
Top half: [方案A描述]. Bottom half: [方案B描述].
```

**约束：** 每个半区独立遵守 front-wide 的全景约束。仅在「选择困难钩」标题配合使用。

### 构图约束总则

- **全局约束**（所有模式共享）：`All objects fully visible within frame, 5% safety margin from all edges`（桌面核心区）
- **全局距离约束**：Camera must be positioned at least 150-180cm horizontal distance from desk front edge. Desk area should occupy 40-70% of frame area. Prohibit close-up framing where desk fills more than 80% of frame. Room must feel spacious with visible floor/ceiling/wall margins.
- `front-wide` / `overhead-45`：严格全景，所有物件完整入画
- `diagonal` / `doorframe`：桌面核心区完整，允许环境边缘元素裁切。Must show at least 50cm foreground space for depth. Full desk setup must be visible, not close-up partial view.
- `split-ab`：两个半区各自独立约束
- **6 张图至少 2 种不同构图**（由 plan 保证）

## 构图完整性规则（严格执行）

**所有物件必须完整入画，禁止任何物体被画面边缘裁切。**

- **椅子**：`front-wide` 模式必须完整可见（至少椅背+扶手+坐垫）；`overhead-45` 模式允许仅显示椅背上方部分（俯拍角度几何限制）
- **音箱**：左右两只必须完整可见，不能被画面边缘切掉一半
- **显示器**：双屏必须完整可见，不能有任何一边被裁切
- **桌面**：桌面左右两端必须在画面内，不能超出画幅
- **墙面装饰**：搁板、挂画、武士刀等必须完整入画，不能只露出一截
- **构图安全边距**：所有物件距画面边缘至少保留 5% 的空间，防止生成时被裁切
- 提示词中必须包含：`All objects fully visible within frame, no objects cropped by image edges, 5% safety margin from all edges`

## 提示词结构（3 模块）

### 模块 1: 格式 + 风格定位 + 构图模式

**模块 1a：通用约束（每条提示词固定前缀）：**

```
VERTICAL PORTRAIT, 1080x1440 pixels, 3:4 aspect ratio.
Editorial desk setup photography, [风格名] aesthetic.
All objects fully visible within frame, no objects cropped by image edges, 5% safety margin from all edges.
Exactly TWO monitors only (no more, no less), must be identical model with matching thin bezels, same bezel color. No triple monitor setup, no ultrawide plus secondary monitor. A visible computer host (Mac mini, MacBook on stand, or PC tower) must be present.
```

**模块 1b：构图模式指令（从构图模式库动态切换）：**

读取 plan.md 中该图的构图模式 ID，从「构图模式库」中复制对应的提示词段落。

示例（front-wide）：
```
Full room panoramic view, shot from front center showing the entire space from wall to wall.
Wide-angle 24-35mm lens, deep depth of field f/5.6, everything sharp from foreground to background.
Camera position elevated at 140-160cm height, front-facing with 15-25 degree downward angle, horizontal deviation less than 20 degrees from center. Slight overhead perspective showing desk surface layout clearly while maintaining full room context.
```

### 模块 2: 场景描述（从执行指令包组装）

**直接嵌入 plan 传来的执行指令包中的英文指令：**

1. **构图指令** → 从食谱的 Prompt 构图指令复制
2. **色彩指令** → 从食谱的 Prompt 色彩指令复制
3. **光线指令** → 从食谱的 Prompt 光线指令复制
4. **3D 布局** → 从食谱的 Prompt 空间指令复制
5. **物品描述** → 从食谱的选品清单，按视觉权重从高到低排序，用品类+视觉特征描述每件物品及其摆放位置
6. **禁止元素** → 从食谱的禁止列表转为 negative prompt：
   - 所有模式共用：`no objects cropped by image edges, no mismatched monitor bezels, no thick bezels, no missing computer host`
   - front-wide / overhead-45 额外：`no cropped corner view, no close-up, no side angle, no L-shaped desk corner`
   - diagonal / doorframe：`no close-up, no desk surface only`（允许环境边缘裁切）

**组装顺序：** 构图 → 色彩 → 光线 → 3D布局 → 物品（按权重排序）→ 禁止元素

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

每张图不同的部分（从 plan 的执行指令包中读取差异化变量）：

- **构图模式**：由 plan 指定（front-wide / overhead-45 / diagonal / doorframe / split-ab）
- **焦点产品**：不同物件作为画面重心
- **色调微调**：同风格下的冷暖变体
- **光线变化**：日光 / 暖光夜景 / RGB氛围光

## 图组编排参考

| 位置 | 作用 | 推荐构图 |
|------|------|---------|
| 图1（封面） | 信息流截流 | front-wide 或 overhead-45（信息密度最大化） |
| 图2 | 氛围变体 | front-wide（夜景灯光） |
| 图3 | 多样化 | overhead-45 或 diagonal（与图1不同） |
| 图4 | 色调/风格变体 | front-wide |
| 图5 | 深入展示 | diagonal 或 doorframe（代入感） |
| 图6 | 视觉收尾 | front-wide 或 overhead-45（最大冲击） |

> **约束**：6 张图至少使用 2 种不同构图模式。所有构图必须展示完整桌面核心区。

## 品牌白名单（分层）

### Tier 1：全球知名（AI 渲染辨识度极高，提示词直接用品牌名）
```
Marshall, iMac, Apple, PlayStation 5, Xbox, Nintendo Switch,
Samsung Odyssey, Coca-Cola, IKEA DETOLF, Razer, Alienware,
Nespresso, iPhone, iPad, Apple Watch, AirPods,
HomePod mini, Fuji Instax, KAWS
```

### Tier 2：赛道知名（提示词可用品牌名，生成后需 review 确认辨识度）
```
Logitech, Keychron, Corsair, HyperX, SteelSeries,
Dell UltraSharp, LG UltraFine, BenQ ScreenBar,
Kanto, Edifier, JBL,
NZXT, Lian Li,
Herman Miller, Secretlab,
IKEA SKÅDIS, IKEA Alex, IKEA Karlby,
Sennheiser, Beyerdynamic, Bose,
CalDigit, FiiO, Samsung T7, Belkin,
Stanley, Moleskine, Steam Deck, Bearbrick, Lego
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
python3 generate_image.py dual_prompts.md ./ --count 3 --prefix dual
```

- 每张生成 3 个变体
- 共 18 张候选
- 输出命名：`dual_N_vM.png`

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
python3 generate_image.py prompts.md ./ --count 3
```

- 每张生成 **3 个版本**
- 共 **18 张**候选图
- 输出命名：`image_N_vM.png`

### 3. 如需重生成某张

```bash
python3 generate_image.py prompts.md ./ --index 3 --count 3
```

仅重新生成第 3 张的 3 个版本。

## 质量自检

生成完成后快速检查每张图：
- [ ] 是否竖版 3:4
- [ ] 是否有明显畸形（手指、物体变形）
- [ ] 是否有文字乱码
- [ ] 风格是否匹配 DNA
- [ ] **显示器数量是否恰好为 2**（禁止三屏/超宽+侧屏/单屏）
- [ ] 双屏边框颜色是否一致（禁止一黑一白）
- [ ] 双屏是否都是窄边框/无边框
- [ ] 所有物件是否完整入画（椅子/音箱/显示器/桌面/墙饰未被裁切）
- [ ] 是否有可见的主机（Mac mini/MacBook/PC）
- [ ] 白天场景台灯是否关闭（不发光）
- [ ] 屏幕是否显示OS界面（非纯壁纸/黑屏）
- [ ] **视角是否足够宽**（桌面不超过画面 80%，可见地板/天花板/墙壁留白）

有问题的立即标记，后续 review 阶段处理。
