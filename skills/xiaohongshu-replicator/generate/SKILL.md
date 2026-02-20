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

## 提示词结构（3 模块）

### 模块 1: 格式 + 风格定位

固定前缀，每条提示词都必须以此开头：

```
VERTICAL PORTRAIT, 1080x1440 pixels, 3:4 aspect ratio.
Editorial desk setup photography, [风格名] aesthetic.
```

### 模块 2: 场景描述

从 style-dna.md 提取，组合成自然描述段落：

- **空间美学** → 设计流派 + 材质语言
- **色彩美学** → 主色 + 辅色 + 点缀色
- **光线系统** → 主光源 + 方向 + 色温分层
- **标配物件** → 选择 5-8 个核心物件，用品类+视觉特征描述
- **禁止元素** → 转为 negative prompt

### 模块 3: 差异化变量

每张图不同的部分：

- **视角**：overhead 45° / front eye-level / low angle / side view
- **焦点产品**：不同物件作为画面重心
- **色调微调**：同风格下的冷暖变体
- **构图变化**：全景展示 / 局部特写区域 / 对称 vs 不对称

## 图组编排参考

| 位置 | 作用 | 视角建议 |
|------|------|---------|
| 图1（封面） | 信息流吸引点击 | 正面广角，核心产品全入镜 |
| 图2 | 不同角度 | 45°俯拍桌面全貌 |
| 图3 | 局部氛围 | 侧面展示搁板/墙面装饰 |
| 图4 | 色调变体 | 同布局但暖色调 |
| 图5 | 焦点切换 | 特定产品区域放大 |
| 图6 | 氛围收尾 | 低角度仰拍或远景 |

## 高辨识度品牌白名单

以下品牌可在提示词中使用品牌名：

```
Marshall, iMac, Apple, PlayStation, Xbox, Nintendo Switch,
Samsung Odyssey, Coca-Cola, IKEA DETOLF, Razer, Alienware
```

其余产品一律用「品类+视觉特征」描述。

## 生成执行

### 1. 输出 prompts.md

保存到 `out/prompts.md`，格式：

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
python generate_image.py prompts.md out/ --count 3
```

- 每张生成 **3 个版本**
- 共 **18 张**候选图
- 输出命名：`out/image_N_vM.jpg`

### 3. 如需重生成某张

```bash
python generate_image.py prompts.md out/ --index 3 --count 3
```

仅重新生成第 3 张的 3 个版本。

## 质量自检

生成完成后快速检查每张图：
- [ ] 是否竖版 3:4
- [ ] 是否有明显畸形（手指、物体变形）
- [ ] 是否有文字乱码
- [ ] 风格是否匹配 DNA

有问题的立即标记，后续 review 阶段处理。
