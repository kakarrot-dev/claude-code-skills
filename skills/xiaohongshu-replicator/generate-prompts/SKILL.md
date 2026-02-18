---
name: xiaohongshu-replicator:generate-prompts
description: 根据确认的选品清单、视觉风格锚定卡和物体外形锁定卡，生成多图配图提示词，保证全系列风格统一和产品外形一致
---

# 生成配图提示词

## 职责

为每张参考图生成对应的新图提示词。所有提示词必须确保：
- 全系列风格统一（通过视觉风格锚定卡）
- 每件物品外形一致（通过物体外形锁定卡）
- 产品真实性（核心产品必须指定真实品牌+型号）
- 专业现场摄影质感（editorial photography 风格）

## 输入

- 参考图张数（N张）
- 每张参考图的构图分析（来自 analyze-images）
- 视觉风格锚定卡（全系列共用）
- 物体外形锁定卡（已确认版）

## 提示词构建规范

### 词序优化原则（每张提示词均适用）

来自摄影提示词研究：**AI 按词序权重解析，前面的词优先级最高。**

```
主体词（前）→ 光影词（中）→ 氛围词（末）
```

- **主体词**：产品名称、品牌型号、外形描述（首先写清楚是什么）
- **光影词**：光源类型、水平角度、色温、光比、反射色（决定照片真实感）
- **氛围词**：风格定位、情绪词、摄影术语（editorial photography 等抽象描述放最后）

### 每张提示词必须包含以下六个模块：

---

**① 场景基准声明（所有图共用基础，直接从锁定卡引用）**

```
[Scene] The same desk setup throughout this series:
[逐一列出物体外形锁定卡中的所有产品，品牌型号+外形描述]
[颜色/材质/位置关系保持与全景图一致]
Monitor screen displays: [从锁定卡屏幕内容字段引用]
  - PC 平台：Windows 11 dark mode desktop, taskbar at bottom, subtle system UI visible
  - Mac 平台：macOS Sonoma desktop, menu bar at top, dock at bottom, frosted glass effect
  - 游戏画面：[游戏名称] gameplay on screen, [描述画面风格]
```

注意：第一张图（全景/overview）是基准图，后续所有图的场景基准声明必须写「same room and desk as shown in the overview shot」。

---

**② 本图拍摄角度**

参照 analyze-images 中对应图片的构图分析：

```
[This shot] [角度描述]
Composition trending toward [left/center/right],
[主体描述] as focal point,
negative space in [方向] for text overlay,
[景深描述：前景/中景/远景]
```

角度多样性建议（不同图用不同视角）：
- 图1：全景 overview（45°斜俯视，展示完整桌面）
- 图2：键盘+鼠标特写（平视，浅景深）
- 图3：显示器+整体桌面（正面略俯视）
- 图4：氛围细节（斜侧，突出灯光和摆件）

---

**③ 光线（严格引用视觉风格锚定卡，使用具体参数）**

```
Primary light: [锚定卡光源类型] at [水平方向约X°] horizontal, [垂直角度高位/平位],
[色温值]K [暖/冷/中性] light,
light ratio approximately 1:[X], creating [柔和/自然/戏剧] shadow depth,
Secondary: monitor screen ambient glow, 6500K cool blue,
Supplementary: [锚定卡辅光源],
Secondary reflection: [锚定卡反射材质] surface casting [颜色] secondary light,
Mixed lighting creating natural complex reflections on desk surface,
[体积光/特殊光效，如有]
```

**禁止**：改变主光源方向、改变色温性质（暖/冷）、改变光比量级（柔和→戏剧）

---

**④ 色彩与质感（引用锚定卡）**

```
[锚定卡色调] palette, [饱和度描述],
[主要材质] visible with realistic texture,
surface micro-imperfections and natural wear,
[点缀色描述]
```

---

**⑤ 摄影参数（根据镜头类型选择焦距，其余参数固定）**

```
Shot on Sony A7IV, [按镜头类型选焦距] f/[光圈], ISO 800, 1/60s,
shallow depth of field, editorial photography,
shot on location by professional photographer,
natural color grading, slight film grain texture,
photorealistic documentary style
```

焦距规则：
- 全景/overview 图：35mm f/2.0（展示空间关系，广角无畸变）
- 显示器+桌面 图：35mm f/1.8（正面中景）
- 键盘/鼠标 特写：85mm f/1.8（压缩空间，浅景深突出细节）
- 氛围细节 图：50mm f/1.4（自然透视，突出质感）

---

**⑥ 限制规则（引用锚定卡禁止元素）**

```
NO 3D render, NO CGI, NO studio lighting setup,
NO overly-perfect AI-generated look, NO plastic texture,
NO cable clutter visible,
[从锚定卡引用的其他禁止元素]
```

---

### 封面吸引力规则（每张图必须满足）

- 明确视觉焦点：主体清晰，浅景深虚化背景
- 色彩反差：大面积低饱和主色 + 小面积点缀色（绿植/饮品/摆件）
- 预留文字叠加区：上方留白 或 左/右侧留白，供小红书标题文字叠加

---

### 物体一致性检查（生成前自查）

每张提示词写完后，对照物体外形锁定卡检查：
- [ ] 核心桌搭产品：是否引用了正确的品牌+型号+外形描述
- [ ] 技术产品：品牌+型号是否与锁定卡一致
- [ ] 日常物品：外形描述是否与锁定卡一致
- [ ] 产品位置关系是否与全景图一致（特写图视角合理性）
- [ ] 光源方向/色温/光比是否与锚定卡一致
- [ ] 显示器屏幕内容是否符合平台（PC→Windows UI / Mac→macOS UI）
- [ ] 词序是否遵循：主体词 → 光影词 → 氛围词

## 输出格式

```markdown
# 配图提示词 - {日期} {新笔记标题}

## Image 1（全景 Overview）

[完整提示词]

---

## Image 2（键盘鼠标特写）

[完整提示词]

---

## Image N

[完整提示词]
```

写入 `{参考文件夹}/out/prompts.md`。
