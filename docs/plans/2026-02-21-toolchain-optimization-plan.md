# 小红书变现工具链优化 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将围绕「风格展示」设计的工具链全面改造为支撑「预算方案 + 选品导购」变现策略的内容生产系统。

**Architecture:** 8 个优化项覆盖 3 层（参考库数据层 → style-dna-builder 分析层 → replicator 生产层），先改独立的 SKILL.md 提示词和 Python 代码，再处理需要依赖的数据层改造。

**Tech Stack:** Markdown（SKILL.md 提示词）、Python + Pillow（generate_cover.py）、知识库数据文件

**关键路径：** `SKILL.md 文件路径全部以 /Users/kakarrot/Developer/skillsets/skills/ 为前缀`，`知识库路径全部以 /Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/ 为前缀`

---

## Task 1: Generate SKILL.md — 加预算提示词约束

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate/SKILL.md`

**Step 1: 在提示词结构中插入「模块 2.5：预算视觉约束」**

在 generate/SKILL.md 中找到模块 2（场景描述）和模块 3（差异化变量）之间的位置，插入新模块。

用 Edit 工具，在模块 3 之前插入以下内容：

```markdown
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
```

**Step 2: 验证编辑结果**

读取 generate/SKILL.md，确认模块 2.5 已正确插入到模块 2 和模块 3 之间。

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/generate/SKILL.md
git commit -m "feat: add budget-aware prompt constraints to generate skill"
```

---

## Task 2: Generate SKILL.md — 扩充品牌白名单

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate/SKILL.md`

**Step 1: 替换现有品牌白名单为分层白名单**

找到 generate/SKILL.md 中现有的品牌白名单段落（包含 Marshall, iMac, Apple... 的部分），替换为：

```markdown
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
```

**Step 2: 同步更新 plan/SKILL.md 中的品牌判断规则**

找到 plan/SKILL.md 中「全球知名产品判断」部分，替换为与 generate/SKILL.md 一致的三层白名单引用：

```markdown
### 4. 品牌白名单引用

产品在提示词中的品牌可用性判断，参照 `generate/SKILL.md` 的三层品牌白名单：
- ✅ Tier 1：提示词直接用品牌名
- ⚠️ Tier 2：提示词可用品牌名，需 review 确认
- 📝 Tier 3：提示词用品类+视觉特征，文案用品牌名

在输出的编排表中标注每个产品的 Tier 级别。
```

**Step 3: 验证编辑结果**

读取两个文件确认白名单已更新。

**Step 4: Commit**

```bash
git add skills/xiaohongshu-replicator/generate/SKILL.md skills/xiaohongshu-replicator/plan/SKILL.md
git commit -m "feat: expand brand whitelist to 3-tier system"
```

---

## Task 3: Copy SKILL.md — 加预算对比评论格式

**Files:**
- Modify: `skills/xiaohongshu-replicator/copy/SKILL.md`

**Step 1: 在评论区规范中增加预算分级专用格式**

找到 copy/SKILL.md 中「## 评论区补充内容」段落，在「### 评论拆分规则」之前，插入一个条件分支：

```markdown
### 按内容角色分支

#### 当内容角色 = 预算分级

评论区按**方案**组织（而非按品类），格式：

```
📋 方案对比清单

💰 方案A｜{预算}元入门版
▸ {产品1} {品牌型号} ¥{价格}
▸ {产品2} {品牌型号} ¥{价格}
▸ ...
小计：¥{总价}

💰💰 方案B｜{预算}元进阶版
▸ {产品1} {品牌型号} ¥{价格}（↑ 升级点说明）
▸ {产品2} {品牌型号} ¥{价格}
▸ ...
小计：¥{总价}
```

**预算分级拆分规则：**
1. 每个方案独立一条评论（如果总字数 > 300 字符）
2. 方案内产品按「核心设备 → 外设 → 氛围配件」排序
3. 每个产品可标注升级点：相比低一档方案升级了什么（用 ↑ 标记）

**额外追加：选购建议评论**

在清单之后追加一条独立评论，点评投资优先级：

```
💡 选购建议
✅ 最值得投资：显示器（每天用8h+）、椅子（腰不等人）
✅ 性价比之选：桌垫（百元档够用）、灯带（平替效果一样）
⚠️ 可以后补：手办/潮玩（不影响使用，预算够再加）
```

#### 其他内容角色（风格合集/氛围沉浸/单品种草）

使用现有的按品类拆分规则（不变）。
```

**Step 2: 验证编辑结果**

读取 copy/SKILL.md 确认分支逻辑已正确插入。

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/copy/SKILL.md
git commit -m "feat: add budget comparison comment format to copy skill"
```

---

## Task 4: Cover — 实现对比模式（SKILL.md + Python）

**Files:**
- Modify: `skills/xiaohongshu-replicator/cover/SKILL.md`
- Modify: `skills/xiaohongshu-replicator/cover/generate_cover.py`
- Create: `skills/xiaohongshu-replicator/cover/test_generate_cover.py`

### Part A: Python 测试 + 实现

**Step 1: 写测试**

创建 `skills/xiaohongshu-replicator/cover/test_generate_cover.py`:

```python
"""Tests for generate_cover.py compare mode."""
import os
import tempfile
from pathlib import Path
from PIL import Image
import pytest

# 将 generate_cover 所在目录加入 path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from generate_cover import (
    make_compare_background,
    generate_cover,
    WIDTH,
    HEIGHT,
)


@pytest.fixture
def sample_images(tmp_path):
    """Create sample test images."""
    paths = []
    for i, color in enumerate(["red", "blue", "green", "yellow", "purple", "orange"]):
        img = Image.new("RGB", (1080, 1440), color)
        p = tmp_path / f"img_{i}.png"
        img.save(str(p))
        paths.append(str(p))
    return paths


class TestMakeCompareBackground:
    def test_returns_correct_dimensions(self, sample_images):
        bg = make_compare_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.size == (WIDTH, HEIGHT)

    def test_returns_rgba_image(self, sample_images):
        bg = make_compare_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.mode == "RGBA"

    def test_with_budget_labels(self, sample_images):
        bg = make_compare_background(
            sample_images[0], sample_images[1], (0, 0, 0, 140),
            left_label="¥3,000", right_label="¥30,000",
        )
        assert bg.size == (WIDTH, HEIGHT)


class TestGenerateCoverCompareMode:
    def test_compare_style_creates_file(self, sample_images, tmp_path):
        output = str(tmp_path / "cover.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试标题",
            subtitle="副标题",
            tags=["标签1"],
            style="compare",
            scheme_name="dark",
            output_path=output,
            budget_labels=["¥3,000", "¥30,000"],
        )
        assert os.path.exists(output)
        img = Image.open(output)
        assert img.size == (WIDTH, HEIGHT)

    def test_compare_style_with_no_labels(self, sample_images, tmp_path):
        output = str(tmp_path / "cover.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试",
            subtitle="",
            tags=[],
            style="compare",
            scheme_name="cyber",
            output_path=output,
        )
        assert os.path.exists(output)
```

**Step 2: 运行测试验证失败**

```bash
cd skills/xiaohongshu-replicator/cover && python -m pytest test_generate_cover.py -v
```

预期：FAIL — `ImportError: cannot import name 'make_compare_background'`

**Step 3: 实现 `make_compare_background` 函数**

在 `generate_cover.py` 中，在 `make_single_background` 函数之后插入：

```python
def make_compare_background(
    left_path: str,
    right_path: str,
    overlay_rgba: tuple,
    left_label: str = "",
    right_label: str = "",
) -> Image.Image:
    """左右分屏对比背景，用于预算对比封面"""
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    half_w = WIDTH // 2
    # 图片区域占画面上半部 55%
    img_area_h = int(HEIGHT * 0.55)

    for i, path in enumerate([left_path, right_path]):
        img = Image.open(path).convert("RGBA")
        ratio = max(half_w / img.width, img_area_h / img.height)
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
        left_crop = (img.width - half_w) // 2
        top_crop = (img.height - img_area_h) // 2
        img = img.crop((left_crop, top_crop, left_crop + half_w, top_crop + img_area_h))
        x_offset = i * half_w
        bg.paste(img, (x_offset, 0))

    # 中间分割线
    draw = ImageDraw.Draw(bg)
    draw.line([(half_w, 0), (half_w, img_area_h)], fill=(255, 255, 255, 200), width=4)

    # 每侧底部渐变遮罩
    gradient = Image.new("RGBA", (half_w, 120), (0, 0, 0, 0))
    for y in range(120):
        alpha = int(180 * (y / 120))
        for x in range(half_w):
            gradient.putpixel((x, y), (0, 0, 0, alpha))
    bg.paste(gradient, (0, img_area_h - 120), gradient)
    bg.paste(gradient, (half_w, img_area_h - 120), gradient)

    # 预算标签
    if left_label or right_label:
        font_label = load_font(FONT_BODY, 40)
        label_y = img_area_h - 40
        colors = {"left": "#4CAF50", "right": "#FFB300"}  # 绿=低预算, 金=高预算
        if left_label:
            draw_tag_pill(draw, (half_w // 2, label_y), left_label, font_label, colors["left"], "#FFFFFF")
        if right_label:
            draw_tag_pill(draw, (half_w + half_w // 2, label_y), right_label, font_label, colors["right"], "#1A1A1A")

    # 下半部分暗化（文字区域）
    overlay = Image.new("RGBA", (WIDTH, HEIGHT - img_area_h), overlay_rgba)
    bg.paste(overlay, (0, img_area_h), overlay)

    return bg
```

**Step 4: 更新 `generate_cover` 函数以支持 compare 模式**

在 `generate_cover` 函数中：

1. 添加 `budget_labels` 参数（默认 `None`）：

```python
def generate_cover(
    image_paths: list[str],
    title: str,
    subtitle: str,
    tags: list[str],
    style: str,
    scheme_name: str,
    output_path: str,
    title_y_offset: int = 0,
    budget_labels: list[str] | None = None,
):
```

2. 在背景生成部分（`# 1. 背景`）添加 compare 分支：

将：
```python
    if style == "grid" and len(image_paths) >= 3:
        bg = make_grid_background(image_paths, scheme["overlay"])
    else:
        bg = make_single_background(image_paths[0], scheme["overlay"])
```

替换为：
```python
    if style == "compare" and len(image_paths) >= 2:
        left_label = budget_labels[0] if budget_labels and len(budget_labels) > 0 else ""
        right_label = budget_labels[1] if budget_labels and len(budget_labels) > 1 else ""
        bg = make_compare_background(image_paths[0], image_paths[1], scheme["overlay"], left_label, right_label)
    elif style == "grid" and len(image_paths) >= 3:
        bg = make_grid_background(image_paths, scheme["overlay"])
    else:
        bg = make_single_background(image_paths[0], scheme["overlay"])
```

3. compare 模式下文字位置偏下（图片占上半 55%），修改 title_y 计算：

将：
```python
    title_y = HEIGHT * 0.38 + title_y_offset
```

替换为：
```python
    if style == "compare":
        title_y = HEIGHT * 0.65 + title_y_offset
    else:
        title_y = HEIGHT * 0.38 + title_y_offset
```

**Step 5: 更新 CLI 参数**

在 `main()` 函数中：

将：
```python
    parser.add_argument("--style", choices=["grid", "single"], default="grid", help="封面类型")
```

替换为：
```python
    parser.add_argument("--style", choices=["grid", "single", "compare"], default="grid", help="封面类型")
    parser.add_argument("--budget-labels", nargs="*", default=None, help="预算标签（compare 模式，如 ¥3,000 ¥30,000）")
```

在 `generate_cover` 调用中添加 `budget_labels=args.budget_labels`。

**Step 6: 运行测试验证通过**

```bash
cd skills/xiaohongshu-replicator/cover && python -m pytest test_generate_cover.py -v
```

预期：全部 PASS

**Step 7: Commit**

```bash
git add skills/xiaohongshu-replicator/cover/generate_cover.py skills/xiaohongshu-replicator/cover/test_generate_cover.py
git commit -m "feat: implement compare mode for budget comparison covers"
```

### Part B: Cover SKILL.md 更新

**Step 8: 更新 cover/SKILL.md**

找到 cover/SKILL.md 中「4种封面类型」的表格，确认「对比型」已列出。然后在布局模板部分，追加 compare 模式的说明：

```markdown
### 对比型（预算分级专用）

**触发条件：** 内容角色 = 预算分级

**布局：** 上半部分（55%）左右分屏对比图，下半部分（45%）文字区域

**调用方式：**
```bash
python generate_cover.py \
  --images [低预算图路径] [高预算图路径] \
  --title "主标题" --subtitle "副标题" \
  --tags "标签1" "标签2" \
  --style compare \
  --budget-labels "¥3,000" "¥30,000" \
  --scheme dark \
  --output out/cover_v1.png
```

**图片选择规则：**
- 左图：最低预算方案中视觉效果最好的一张
- 右图：最高预算方案中视觉效果最好的一张
- 对比感要明显（空间丰富度/产品密度/材质档次有可见差异）

**预算标签颜色：**
- 低预算：绿色底色（#4CAF50）+ 白色文字
- 高预算：金色底色（#FFB300）+ 深色文字
```

**Step 9: Commit**

```bash
git add skills/xiaohongshu-replicator/cover/SKILL.md
git commit -m "docs: add compare mode documentation to cover skill"
```

---

## Task 5: Plan SKILL.md — 加预算选品逻辑

**Files:**
- Modify: `skills/xiaohongshu-replicator/plan/SKILL.md`

**Step 1: 在产品推荐清单部分增加预算选品决策逻辑**

找到 plan/SKILL.md 中「### 3. 产品推荐清单」部分，在现有内容之后追加：

```markdown
### 3.1 预算选品决策逻辑

**按预算层级选品时，遵循以下优先级：**

#### 投资优先级排序（预算有限时优先投资的品类）
1. **显示器**（每天使用 8h+，视觉体验核心）
2. **椅子**（健康不可逆，长期投资）
3. **键盘/鼠标**（直接影响效率和手感）
4. **桌面/桌架**（空间基础，决定整体视觉）
5. **灯光**（氛围感性价比最高的品类）
6. **收纳/理线**（整洁度 > 贵的设备）
7. **装饰/潮玩**（最后添加，预算充裕再考虑）

#### 预算分配参考

| 预算 | 显示器 | 椅子 | 键鼠 | 桌面 | 灯光 | 收纳 | 装饰 |
|------|--------|------|------|------|------|------|------|
| ≤¥3,000 | 35% | 0%（用现有） | 20% | 20% | 15% | 10% | 0% |
| ¥5,000 | 30% | 15% | 15% | 15% | 10% | 10% | 5% |
| ¥10,000 | 25% | 20% | 15% | 15% | 10% | 8% | 7% |
| ¥30,000 | 20% | 15% | 12% | 15% | 10% | 8% | 20% |
| ¥50,000+ | 15% | 12% | 10% | 13% | 10% | 5% | 35% |

#### 选品来源

- **参考 item-library.md**：优先从物品库中选择出现频率高的产品
- **价格验证**：每个产品的参考价格必须可在京东/淘宝查到
- **平替逻辑**：高预算方案中的产品，应在低预算方案中提供平替选项
```

**Step 2: 验证编辑结果**

读取 plan/SKILL.md 确认选品逻辑已正确插入。

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/plan/SKILL.md
git commit -m "feat: add budget-aware product selection logic to plan skill"
```

---

## Task 6: style-dna-builder — 加价格估算维度

**Files:**
- Modify: `skills/style-dna-builder/SKILL.md`

**Step 1: 扩展第 5 层物品识别，增加价格估算**

找到 style-dna-builder/SKILL.md 中「### 第 5 层：物品识别清单」，在其内容末尾追加：

```markdown
- **参考价区间**：基于品牌/型号推测市场价格范围（如 ¥2,500-3,000）
- **预算标签**：入门(<¥500) / 中端(¥500-2,000) / 高端(¥2,000-5,000) / 旗舰(>¥5,000)
- **平替建议**：对中端及以上物品，推测一个低一档的平替选择
```

**Step 2: 新增第 5.5 层：整体预算估算**

在第 5 层和第 6 层之间插入：

```markdown
### 第 5.5 层：预算估算
- **整体预算估算**：基于识别的所有物品价格总和，估算这套桌搭的总花费
- **预算层级判定**：入门(<¥5,000) / 中端(¥5,000-20,000) / 高端(¥20,000-50,000) / 旗舰(>¥50,000)
- **核心投资品类**：占总预算比例最高的 Top 3 品类
- **性价比亮点**：被识别为「低价但视觉效果好」的物品（如 LED灯带、桌垫）
```

**Step 3: 更新 item-library.md 写入规则**

找到 Step 4 中「4.3 递增更新 item-library.md」部分，替换为：

```markdown
**4.3 递增更新 item-library.md**

读取现有 item-library.md，对每张新图识别到的物品：
- 已存在（同品类+品牌/特征匹配）→ 出现次数 +1，补充新信息（若有）
- 不存在 → 追加新行

**表格列定义（新增价格列）：**

| 品类 | 品牌/型号 | 外观特征 | 参考价区间 | 预算标签 | 平替推荐 | 出现风格 | 出现次数 |
|------|----------|---------|----------|---------|---------|---------|---------|

- 参考价区间：如 ¥2,500-3,000
- 预算标签：入门/中端/高端/旗舰
- 平替推荐：低一档的替代品（品牌+型号+参考价），入门级产品此列为 `-`

更新文件头部：「最后更新」改为今日日期，「累计识别物品」更新计数。
```

**Step 4: 验证编辑结果**

读取 style-dna-builder/SKILL.md 确认三处修改正确。

**Step 5: Commit**

```bash
git add skills/style-dna-builder/SKILL.md
git commit -m "feat: add price estimation dimension to style-dna-builder"
```

---

## Task 7: item-library.md — 补价格分层数据

**Files:**
- Modify: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/item-library.md`

**Step 1: 重写 item-library.md 表头和全部 42 条数据**

将现有表格从 5 列扩展为 8 列，为每个物品补充价格信息。

新表头：
```markdown
# 全局物品库

**最后更新：** 2026-02-21
**累计识别物品：** 42 条

| 品类 | 品牌/型号 | 外观特征 | 参考价区间 | 预算标签 | 平替推荐 | 出现风格 | 出现次数 |
|------|----------|---------|----------|---------|---------|---------|---------|
```

**价格数据来源：** 基于 2026 年 2 月京东/淘宝主流售价估算。

以下为完整的 42 条数据（含新增的 3 列）：

```
| 显示器 | Dell U2723QE / U2722D | 银色边框，4K IPS，USB-C | ¥2,500-3,500 | 高端 | AOC U28P2U（¥1,500） | 极简职人/暖木/实木 | 18 |
| 显示器 | LG UltraFine / UltraGear | 黑色超窄边框 | ¥2,000-4,000 | 高端 | HKC T2752Q（¥1,200） | 暖木/暗黑/实木 | 12 |
| 显示器 | Samsung Odyssey 曲面 | 黑色，34"/49" 超宽曲面 | ¥3,000-8,000 | 高端-旗舰 | AOC CU34G2X（¥2,000） | 暗黑科技 | 8 |
| 显示器 | Apple Studio Display | 银色铝合金，5K | ¥11,499 | 旗舰 | Dell U2723QE（¥3,000） | 极简职人 | 4 |
| 显示器 | iMac | 银色/彩色，一体机 | ¥9,999-17,999 | 旗舰 | - | 北欧绿植/暖木 | 5 |
| 键盘 | Logitech MX Keys Mini | 深灰低矮，无线 | ¥500-700 | 中端 | 罗技 K380（¥150） | 极简职人 | 12 |
| 键盘 | Keychron 系列 | 75%/65%，铝合金框 | ¥400-800 | 中端 | RK G68（¥200） | 暖木/实木 | 15 |
| 键盘 | 客制化机械键盘 | 彩色键帽，多种布局 | ¥1,000-3,500 | 高端 | Keychron V1（¥350） | 潮玩/暖木 | 10 |
| 键盘 | Apple Magic Keyboard | 银色/黑色，低矮 | ¥699-1,499 | 中端 | 罗技 K380（¥150） | 极简职人/北欧 | 6 |
| 鼠标 | Logitech MX Master 3S | 深灰/浅灰，人体工学 | ¥500-700 | 中端 | 罗技 M750（¥250） | 极简职人/暖木/实木 | 22 |
| 鼠标 | Apple Magic Mouse | 白色/黑色，扁平 | ¥599-799 | 中端 | - | 极简职人/北欧 | 5 |
| 台灯 | BenQ ScreenBar / Plus | 黑色长条，夹显示器顶部 | ¥300-600 | 中端 | 米家屏幕挂灯（¥170） | 极简职人/暖木 | 14 |
| 台灯 | 暖色工业风台灯 | 黑色/黄铜可调臂 | ¥200-800 | 入门-中端 | 宜家 TERTIAL（¥30） | 暖木/实木 | 12 |
| 台灯 | 北欧风小台灯 | 白色/木质底座 | ¥100-400 | 入门 | - | 北欧绿植 | 5 |
| 台灯 | 爱迪生灯泡台灯 | 复古圆球/水滴型 | ¥50-200 | 入门 | - | 暖木氛围 | 8 |
| 桌垫 | 毛毡桌垫 | 深灰/黑，大尺寸 | ¥30-100 | 入门 | - | 暖木/极简 | 22 |
| 桌垫 | PU皮桌垫 | 黑色/深棕 | ¥50-200 | 入门 | - | 极简职人 | 8 |
| 桌垫 | 超大鼠标垫 | 黑色，全桌覆盖 | ¥30-80 | 入门 | - | 暗黑/实木 | 11 |
| 增高架 | 胡桃木显示器增高架 | 胡桃木/橡木，实木 | ¥100-400 | 入门-中端 | 松木增高架（¥50） | 暖木/极简 | 18 |
| 搁板 | 实木浮动搁板 | 胡桃木/橡木，1-2层 | ¥50-200/块 | 入门 | - | 暖木/极简/北欧 | 25 |
| 洞洞板 | IKEA SKÅDIS | 白色/黑色，方孔 | ¥80-300 | 入门 | - | 潮玩/实木 | 12 |
| 椅子 | Herman Miller Aeron | 黑色网面，人体工学 | ¥8,000-12,000 | 旗舰 | 西昊 Doro C300（¥1,500） | 极简职人/实木 | 8 |
| 椅子 | 白色人体工学椅 | 白色网面/框架 | ¥800-2,000 | 中端 | 黑白调 E2（¥600） | 暖木/北欧/潮玩 | 10 |
| 椅子 | Eames DAW 复刻 | 白色塑料壳+木腿 | ¥300-800 | 入门-中端 | - | 北欧绿植 | 4 |
| 椅子 | 电竞椅 | 黑色/黑红 | ¥800-3,000 | 中端-高端 | - | 暗黑科技 | 8 |
| MacBook | MacBook Pro M系列 | 深灰/银色，合盖竖立 | ¥9,999-19,999 | 旗舰 | - | 极简/暖木/实木 | 18 |
| 笔记本支架 | 铝合金竖立式 | 银色/深灰 | ¥50-200 | 入门 | - | 极简职人/暖木 | 10 |
| 耳机 | 头戴式（Sony/AirPods Max等） | 黑色/银色 | ¥1,500-4,000 | 高端 | 漫步者 W820NB（¥300） | 全风格 | 15 |
| 耳机架 | 金属/木质耳机架 | 黑色/胡桃木 | ¥30-150 | 入门 | - | 暖木/暗黑/实木 | 10 |
| 音响 | Kanto YU 系列 | 白色/黑色，小型桌面 | ¥800-1,500 | 中端 | 漫步者 R1280T（¥350） | 暖木/实木 | 6 |
| 绿植 | 绿萝/龟背竹/多肉 | 多品种，白色花盆 | ¥20-100 | 入门 | - | 全风格 | 45 |
| LED灯带 | 桌后/显示器背后 | 暖黄/RGB | ¥20-100 | 入门 | - | 暖木/暗黑/实木 | 28 |
| 木条纹墙板 | 竖条纹装饰板 | 胡桃木/橡木/白色 | ¥200-800/㎡ | 中端 | PVC 仿木纹墙贴（¥30/㎡） | 暖木/暗黑/潮玩 | 15 |
| 数字时钟 | LED数字显示 | 黑色/白色 | ¥30-100 | 入门 | - | 暖木/暗黑 | 10 |
| 机箱 | 透明侧板中塔 | 白色/黑色+RGB风扇 | ¥300-1,500 | 入门-中端 | - | 暗黑/实木 | 12 |
| Nanoleaf | 智能灯板 | 三角/六角白色面板 | ¥500-2,000 | 中端-高端 | 拾光灯板（¥150） | 暗黑科技 | 4 |
| 手办 | Bearbrick/Funko Pop | 多色多系列 | ¥100-3,000 | 入门-高端 | - | 潮玩文化 | 13 |
| 手柄 | Xbox/PS5/Switch | 白色/黑色 | ¥300-500 | 入门-中端 | - | 潮玩/暗黑/实木 | 12 |
| 桌面 | IKEA Karlby 实木台面 | 胡桃木色，186/246cm | ¥800-1,500 | 中端 | 松木定制桌板（¥300） | 实木工作站 | 10 |
| 抽屉柜 | IKEA Alex | 白色/黑色，5抽 | ¥500-800 | 中端 | - | 实木/北欧 | 10 |
| 蜡烛/香薰 | 香薰蜡烛/扩香 | 玻璃容器 | ¥50-300 | 入门-中端 | - | 暖木氛围 | 6 |
| 相机 | Sony A7/Fuji X | 银色/黑色 | ¥5,000-15,000 | 高端-旗舰 | - | 暖木/极简 | 4 |
```

**Step 2: 验证表格完整性**

读取 item-library.md 确认 42 行数据完整且表格对齐。

**Step 3: Commit**

```bash
cd /Users/kakarrot/Developer/skillsets
git add "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/item-library.md"
git commit -m "feat: add price tiers and budget labels to item-library"
```

> **注意：** 如果 OneDrive 目录不在 git 仓库中，则此文件无需 commit，直接编辑保存即可。仅 commit skillsets 仓库内的文件。

---

## Task 8: 低预算参考图采集指南

**Files:**
- Create: `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/budget-collection-guide.md`

**Step 1: 创建采集指南文档**

```markdown
# 低预算参考图采集指南

## 目标

为每个风格簇补充 5-10 张低预算变体参考图，让 Style DNA 覆盖「好看但不贵」的视觉语言。

## 采集来源

**小红书：**
- 搜索词：「3000元桌搭」「大学生桌搭」「租房桌搭」「穷装桌搭」「千元桌搭」
- 筛选：收藏 > 500 的笔记优先

**Reddit:**
- r/battlestations → Sort by: Top, flair: Budget
- r/AverageBattlestations → Top all time

**B站：**
- 搜索：「千元桌搭」「学生党桌搭」「低预算桌面改造」

## 采集标准

### 必须满足
- ✅ 画面干净整洁（低预算 ≠ 杂乱）
- ✅ 有明确的风格取向（能归入现有 6 个风格之一）
- ✅ 产品可识别（能看出用了什么设备）
- ✅ 总预算明显 < ¥5,000

### 排除条件
- ❌ 脏乱差的图（低预算不等于低品质）
- ❌ 过度后期/滤镜的图（要有真实感）
- ❌ 无法判断风格归属的图
- ❌ 图片分辨率 < 720p

## 采集数量目标

| 风格簇 | 现有图片 | 需补充低预算图 |
|--------|---------|-------------|
| 暖木氛围风 | 29 张 | 5-8 张 |
| 极简职人风 | 16 张 | 5-8 张 |
| 暗黑科技风 | 15 张 | 5-8 张 |
| 北欧绿植风 | 12 张 | 5-8 张 |
| 潮玩文化风 | 13 张 | 5-8 张 |
| 实木工作站 | 15 张 | 5-8 张 |

## 文件命名

```
{风格名}-budget-{序号}.jpg
```

示例：
- `暗黑科技风-budget-01.jpg`
- `暖木氛围风-budget-03.jpg`

## 操作流程

1. 按上方来源收集图片，存入 `inbox/` 文件夹
2. 运行 `/style-dna-builder`，它会自动分析并归入对应风格簇
3. 新图会自动与现有参考图合并，更新 style-dna.md
4. 低预算图的加入会让 DNA 覆盖更广的预算视觉范围

## 采集要点

**低预算桌搭的视觉共性（帮助 AI 学习）：**
- 空间更紧凑（单桌，无额外展示柜）
- 产品数量更少（3-5 件核心设备）
- 灯光更简单（1-2 个光源）
- 装饰更克制（少量或无装饰品）
- 但仍然有风格感（通过灯光/桌垫/理线实现）
```

**Step 2: Commit**（如果在 git 仓库内；否则跳过）

---

## Task 9: 风格 DNA 预算变体

**Files:**
- Modify: 6 个 `clusters/{风格名}/style-dna.md` 文件

**前置依赖：** Task 7（item-library 价格数据）需先完成。

**Step 1: 对每个风格的 style-dna.md，在末尾追加「预算变体」章节**

对以下 6 个文件逐一操作：
```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/暖木氛围风/style-dna.md
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/极简职人风/style-dna.md
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/暗黑科技风/style-dna.md
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/北欧绿植风/style-dna.md
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/潮玩文化风/style-dna.md
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/实木工作站/style-dna.md
```

**对每个文件：**

1. 先读取完整内容，理解该风格的标配物件和设计特点
2. 参考 item-library.md 的价格数据，为该风格生成 3 个预算变体
3. 在文件末尾追加：

```markdown
---

## 预算变体

### 入门版（≤¥5,000）

**保留元素：** {该风格最核心的 2-3 个视觉元素，去掉这些就不是这个风格了}
**降级策略：** {哪些用平替、哪些省略}
**视觉补偿：** {用什么低成本手段维持风格感}
**示例配置：**
- {产品1} {品牌型号} ¥{价格}
- {产品2} ...
- {产品3} ...
- 总计约 ¥{总价}

### 标准版（¥5,000-20,000）

**保留元素：** {该风格完整表达所需的核心物件}
**升级重点：** {相比入门版最该投资的品类}
**示例配置：**
- {产品1} {品牌型号} ¥{价格}
- ...（5-8 个产品）
- 总计约 ¥{总价}

### 旗舰版（>¥20,000）

**完整表达：** {该风格的理想状态}
**差异化投资：** {让人「wow」的投资点}
**示例配置：**
- {产品1} {品牌型号} ¥{价格}
- ...（8-12 个产品）
- 总计约 ¥{总价}
```

**关键要求：**
- 每个产品必须在 item-library.md 中有记录（或是其平替）
- 入门版的产品要能在淘宝/京东找到
- 标准版到旗舰版的升级点要有明确的视觉差异
- 3 个版本的总价要分别落在对应的预算区间内

**Step 2: 逐一验证 6 个文件的预算变体完整性**

读取每个文件，确认：
- 3 个预算等级都有
- 产品和价格合理
- 总价落在对应区间

**Step 3: Commit**（如果在 git 仓库内）

---

## Task 10: 主 SKILL.md — 更新反映新能力

**Files:**
- Modify: `skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 更新 cover 子 skill 描述**

在主 SKILL.md 的架构表格中，将 cover 的描述更新：

将：
```
| `xiaohongshu-replicator:cover` | 封面合成：配图网格/单图 + 文字排版，生成高点击率封面 |
```

替换为：
```
| `xiaohongshu-replicator:cover` | 封面合成：配图网格/单图/对比分屏 + 文字排版，生成高点击率封面 |
```

**Step 2: 更新 Phase 5 封面合成说明**

在「### Phase 5：封面合成」部分，更新命令示例以反映内容角色决定封面类型：

在现有的 `generate_cover.py` 命令示例之后追加：

```markdown
**预算分级模式：**
```bash
python generate_cover.py \
  --images [低预算最佳图] [高预算最佳图] \
  --title "主标题" --subtitle "副标题" \
  --tags "标签1" "标签2" \
  --style compare --budget-labels "¥3,000" "¥30,000" \
  --scheme dark \
  --output out/cover_v1.png
```

**封面类型选择规则：**
| 内容角色 | 封面类型 | `--style` 参数 |
|---------|---------|---------------|
| 风格合集 | 拼图网格 | `grid` |
| 预算分级 | 对比分屏 | `compare` |
| 氛围沉浸 | 单图暗化 | `single` |
| 单品种草 | 单图暗化 | `single` |
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/SKILL.md
git commit -m "docs: update main SKILL.md to reflect budget and compare features"
```

---

## 执行顺序和依赖

```
可并行执行（无依赖）：
├── Task 1: Generate 预算约束
├── Task 2: Generate 品牌白名单
├── Task 3: Copy 预算评论格式
├── Task 4: Cover 对比模式（唯一含 Python 代码）
├── Task 5: Plan 预算选品逻辑
├── Task 6: style-dna-builder 价格维度
└── Task 8: 低预算采集指南

顺序执行（有依赖）：
Task 7: item-library 价格数据
    ↓
Task 9: 风格 DNA 预算变体（依赖 Task 7 的价格数据）
    ↓
Task 10: 主 SKILL.md 更新（最后执行）
```

## 验证清单

完成所有 Task 后，执行以下验证：

- [ ] `generate/SKILL.md` 包含模块 2.5 预算约束 + 三层品牌白名单
- [ ] `copy/SKILL.md` 包含预算分级评论格式分支
- [ ] `cover/generate_cover.py` 通过所有测试（`python -m pytest test_generate_cover.py -v`）
- [ ] `cover/SKILL.md` 包含 compare 模式文档
- [ ] `plan/SKILL.md` 包含预算选品逻辑 + 三层品牌引用
- [ ] `style-dna-builder/SKILL.md` 包含第 5.5 层 + 新表格列定义
- [ ] `item-library.md` 42 条记录全部含价格/标签/平替
- [ ] 6 个 style-dna.md 全部含预算变体章节
- [ ] 主 SKILL.md 反映 compare 模式和封面类型选择规则
- [ ] 所有改动已 commit
