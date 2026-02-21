# 小红书变现工具链全面优化设计

> 日期：2026-02-21
> 关联策略：2026-02-21-xiaohongshu-monetization-strategy-design.md

---

## 背景

现有工具链（style-dna-builder → 参考库 → xiaohongshu-replicator）围绕「风格展示」设计，但变现策略核心是「预算方案 + 选品导购」。需要全面改造以支撑 40% 预算方案 + 30% 风格合集 + 20% 对比型 + 10% 趋势盘点的内容矩阵。

---

## 优化项总览

| # | 模块 | 优化项 | 优先级 |
|---|------|-------|-------|
| 1 | 参考库 item-library.md | 补价格分层 | P0 |
| 2 | replicator/generate | 加预算提示词约束 | P0 |
| 3 | replicator/copy | 加预算对比评论格式 | P0 |
| 4 | replicator/cover | 实现对比模式封面 | P1 |
| 5 | style-dna-builder | 加价格估算维度 | P1 |
| 6 | 参考库 | 补低预算桌搭参考图指引 | P1 |
| 7 | 参考库 + replicator/plan | 每个风格 DNA 出预算变体 | P2 |
| 8 | replicator/generate | 扩充品牌白名单 | P2 |

---

## 优化项 1：item-library.md 补价格分层

### 现状

item-library.md 记录了 42 个品类的物品，包含品牌、型号、外观特征、出现次数，但**没有价格信息**。

### 目标

每个物品增加价格区间和预算分层标签，让 plan skill 能按预算自动选品。

### 设计

在 item-library.md 的每个物品条目中增加字段：

```markdown
### Marshall Stanmore II
- 品类：蓝牙音箱
- 品牌：Marshall
- 参考价：¥1,999-2,499
- 预算标签：中端
- 平替推荐：哈曼卡顿 Aura Studio 3（¥1,299）/ 小米音箱 Art（¥499）
```

**预算标签定义**：
| 标签 | 单品价格 | 说明 |
|------|---------|------|
| 入门 | <¥500 | 大学生/极限预算 |
| 中端 | ¥500-2,000 | 性价比之选 |
| 高端 | ¥2,000-5,000 | 品质升级 |
| 旗舰 | >¥5,000 | 发烧级 |

**平替推荐规则**：
- 每个中端/高端/旗舰物品至少标注 1 个低一档的平替
- 平替必须是真实可购买的产品（京东/淘宝可查）
- 平替需保持视觉风格兼容（不能推荐外观完全不搭的产品）

### 涉及文件

- `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/item-library.md`

---

## 优化项 2：Generate Skill 加预算提示词约束

### 现状

generate/SKILL.md 的提示词 3 模块结构中，没有任何预算相关的视觉约束。¥3,000 和 ¥50,000 的桌搭生成的图看起来一样豪华。

### 目标

当内容角色为「预算分级」或 plan 指定了预算参数时，提示词自动注入预算视觉约束。

### 设计

在模块 2（场景描述）和模块 3（差异化变量）之间，新增**模块 2.5：预算视觉约束**（仅在有预算参数时激活）：

```markdown
## 模块 2.5：预算视觉约束（条件激活）

当 plan 指定了预算范围时，在场景描述后追加以下约束：

### 低预算（≤¥5,000）
- 空间特征：compact single-desk setup, efficiently organized, minimal but intentional
- 产品密度：3-5 key items visible, each serving clear purpose
- 材质暗示：clean laminate or basic wood surfaces, fabric and plastic accents
- 灯光：1-2 light sources (desk lamp + screen light), warm and simple
- 关键词追加：budget-friendly, smart setup, student room

### 中预算（¥5,000-20,000）
- 空间特征：well-appointed desk area, balanced decoration and function
- 产品密度：6-8 items, mix of statement pieces and practical tools
- 材质暗示：solid wood desk, metal accents, quality peripherals
- 灯光：3-4 light sources with intentional layering
- 关键词追加：quality upgrade, balanced investment

### 高预算（¥20,000-50,000）
- 空间特征：spacious dedicated workspace, curated collection display
- 产品密度：8-12 items including collectibles and premium gear
- 材质暗示：premium wood, brushed aluminum, glass display cases
- 灯光：multi-zone lighting design with ambient + accent + task layers
- 关键词追加：premium setup, enthusiast grade, flagship

### 旗舰预算（>¥50,000）
- 空间特征：dedicated room or large L-desk, gallery-like display
- 产品密度：12+ items, comprehensive ecosystem
- 材质暗示：custom furniture, designer pieces, studio-grade equipment
- 灯光：professional lighting design, smart home integration
- 关键词追加：dream setup, no-compromise, studio grade
```

### 涉及文件

- `skills/xiaohongshu-replicator/generate/SKILL.md`

---

## 优化项 3：Copy Skill 加预算对比评论格式

### 现状

copy/SKILL.md 的评论区拆分规则按「品类」分（设备/潮玩/收纳），对预算方案内容不友好。

### 目标

当内容角色为「预算分级」时，评论区使用专用的预算对比格式。

### 设计

在 copy/SKILL.md 的评论区规范部分，增加条件分支：

```markdown
## 评论区格式（按内容角色分支）

### 当内容角色 = 预算分级

评论区按**方案**组织，而非按品类：

**格式模板**：
---
📋 方案对比清单

💰 方案A｜{预算}元入门版
▸ {产品1} {品牌型号} ¥{价格}
▸ {产品2} {品牌型号} ¥{价格}
▸ ...
小计：¥{总价}

💰💰 方案B｜{预算}元进阶版
▸ {产品1} {品牌型号} ¥{价格}
▸ {产品2} {品牌型号} ¥{价格}
▸ ...
小计：¥{总价}

💰💰💰 方案C｜{预算}元旗舰版（如有）
▸ ...
小计：¥{总价}
---

**拆分规则**：
- 每个方案独立一条评论（如果总字数 > 300）
- 方案内产品按「核心设备 → 外设 → 氛围配件」排序
- 每个产品标注「升级点」：相比低一档方案升级了什么

**升级点标注示例**：
▸ 显示器 Dell U2723QE ¥2,899（↑ 从1080p升级4K）
▸ 键盘 Keychron Q1 Pro ¥1,299（↑ 从薄膜升级客制化机械）
```

### 额外新增：单品性价比点评

在产品清单后追加一条评论，点评 2-3 个「最值得投资」和 1-2 个「可以省钱」的品类：

```markdown
💡 选购建议
✅ 最值得投资：显示器（每天看8h+）、椅子（腰不等人）
✅ 性价比之选：桌垫（百元档就够用）、灯带（淘宝平替效果一样）
⚠️ 可以后补：手办/潮玩（不影响使用，等预算充裕再加）
```

### 涉及文件

- `skills/xiaohongshu-replicator/copy/SKILL.md`

---

## 优化项 4：Cover Skill 实现对比模式封面

### 现状

cover/SKILL.md 定义了预算分级用「对比型封面（左右分屏）」，但 generate_cover.py 只实现了 `grid` 和 `single` 两种布局。

### 目标

实现 `compare` 布局模式，支持左右分屏对比封面。

### 设计

**布局规格**：
```
┌─────────────────────────────┐
│  [安全区 5%]                 │
│                             │
│  ┌──────────┬──────────┐    │
│  │          │          │    │
│  │  低预算图  │  高预算图  │    │
│  │          │          │    │
│  │  ¥3,000  │  ¥30,000 │    │
│  │          │          │    │
│  └──────────┴──────────┘    │
│                             │
│  ┌─────────────────────┐    │
│  │     主标题文字        │    │
│  │     副标题/标签       │    │
│  └─────────────────────┘    │
│  [危险区 20%]                │
└─────────────────────────────┘
```

**尺寸**：1080 × 1440 px（3:4 竖版）

**实现要点**：
- 左右两图各占 50% 宽度，之间 4px 白色分割线
- 图片区域占画面 40-55%（垂直方向）
- 每侧底部叠加半透明黑色渐变 + 预算标签（如 `¥3,000` / `¥30,000`）
- 预算标签用彩色底色标签样式（低预算绿色、高预算金色）
- 底部文字区域放主标题 + 副标题

**generate_cover.py 改动**：
- 新增 `make_compare_background(left_image, right_image, overlay)` 函数
- 新增 `--budget-labels` 参数（如 `"¥3,000" "¥30,000"`）
- `style` 参数新增 `"compare"` 选项
- 在主函数中增加 compare 模式的分支

**cover/SKILL.md 改动**：
- 补充 compare 模式的调用示例
- 说明低预算图放左侧、高预算图放右侧的规则

### 涉及文件

- `skills/xiaohongshu-replicator/cover/SKILL.md`
- `skills/xiaohongshu-replicator/cover/generate_cover.py`（或对应的封面生成脚本）

---

## 优化项 5：style-dna-builder 加价格估算维度

### 现状

style-dna-builder 的 6 层分析维度中，第 5 层「物品识别清单」只识别品类/品牌/型号/外观，不估算价格。

### 目标

在物品识别时自动估算单品价格区间和整体桌搭预算，写入 item-library.md。

### 设计

**第 5 层扩展**：

在现有的物品识别输出中，每个物品追加：

```markdown
| 物品 | 品牌/型号推测 | 参考价区间 | 预算标签 | 平替建议 |
|------|-------------|----------|---------|---------|
| 显示器 | Dell U2723QE | ¥2,500-3,000 | 高端 | AOC U2790PQU（¥1,500） |
| 键盘 | Keychron K2 | ¥400-600 | 入门 | - |
```

**新增第 5.5 层：预算估算**

```markdown
## 第 5.5 层：预算估算（新增）

### 分析项
- 整体预算估算：基于识别的所有物品价格总和
- 预算层级判定：入门(<¥5,000) / 中端(¥5,000-20,000) / 高端(¥20,000-50,000) / 旗舰(>¥50,000)
- 核心投资品类：占总预算比例最高的 Top 3 品类
- 性价比亮点：被识别为「低价但视觉效果好」的物品
```

**item-library.md 写入规则更新**：
- 新物品写入时自动带价格区间和预算标签
- 已有物品如果在新图中再次出现，更新出现次数但不覆盖价格（除非差异 >30%）

### 涉及文件

- `skills/style-dna-builder/SKILL.md`

---

## 优化项 6：参考库补低预算桌搭参考图指引

### 现状

100 张参考图整体偏高端美学，AI 生图时无法呈现低预算的视觉特征。

### 目标

为参考库建立「低预算参考图采集指南」，指导用户收集低预算但好看的桌搭图片。

### 设计

不改代码，而是在参考库中新增一份采集指引文档：

```markdown
# 低预算参考图采集指南

## 目标
为每个风格簇补充 5-10 张低预算变体参考图，让 Style DNA 覆盖预算维度。

## 采集来源
- 小红书搜索：「3000元桌搭」「大学生桌搭」「租房桌搭」「穷装桌搭」
- Reddit: r/battlestations → Sort by: Budget
- B站：「千元桌搭」「学生党桌搭」

## 采集标准
- ✅ 画面干净整洁（虽然预算低但不杂乱）
- ✅ 有明确的风格取向（能归入现有 6 个风格之一）
- ✅ 产品可识别（能看出用了什么设备）
- ❌ 不收脏乱差的图（低预算≠低品质）
- ❌ 不收过度后期的图（要有真实感）

## 采集数量目标
每个风格簇补充 5-10 张低预算参考图，标注到 inbox 后通过 style-dna-builder 分析入库。

## 标注建议
文件名格式：{风格}-budget-{序号}.jpg
如：暗黑科技风-budget-01.jpg
```

### 涉及文件

- 新建 `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/budget-collection-guide.md`

---

## 优化项 7：风格 DNA 预算变体

### 现状

每个风格只有一个 DNA（代表「理想态」），不区分预算层级。

### 目标

为每个风格的 style-dna.md 增加预算变体段落，描述不同预算下的视觉降级/升级策略。

### 设计

在每个 style-dna.md 末尾追加「预算变体」章节：

```markdown
## 预算变体

### 入门版（≤¥5,000）
- 保留元素：{该风格最核心的 2-3 个视觉元素}
- 降级策略：{哪些可以用平替、哪些可以省略}
- 视觉补偿：{用什么低成本手段维持风格感}（如灯带、桌垫、壁纸）
- 示例配置：{3-5 个具体产品}

### 标准版（¥5,000-20,000）
- 保留元素：{该风格完整表达所需的核心物件}
- 升级重点：{相比入门版最该投资的品类}
- 示例配置：{5-8 个具体产品}

### 旗舰版（>¥20,000）
- 完整表达：{该风格的理想状态，即现有 DNA 描述}
- 差异化投资：{让人「wow」的投资点}
- 示例配置：{8-12 个具体产品}
```

**执行方式**：
- 需要结合 item-library.md 的价格数据
- 依赖优化项 1 和优化项 6 先完成
- 6 个风格 × 3 个预算变体 = 18 套配置

### 涉及文件

- 每个 `clusters/{风格名}/style-dna.md`（6 个文件）

---

## 优化项 8：扩充品牌白名单

### 现状

generate/SKILL.md 的品牌白名单只有 11 个全球知名品牌，对预算方案内容来说太窄。

### 目标

扩充白名单，覆盖更多桌搭赛道常见品牌，尤其是平价品牌。

### 设计

**新增品牌分层白名单**：

```markdown
## 品牌白名单（扩充版）

### Tier 1：全球知名（原有，AI 渲染辨识度极高）
Marshall, iMac, Apple, PlayStation 5, Xbox, Nintendo Switch,
Samsung Odyssey, Coca-Cola, IKEA, Razer, Alienware

### Tier 2：赛道知名（新增，AI 可能识别）
**外设**：Logitech, Keychron, Corsair, HyperX, SteelSeries
**显示器**：Dell UltraSharp, LG UltraFine, BenQ ScreenBar
**音箱**：Kanto, Edifier, JBL
**机箱**：NZXT, Lian Li
**椅子**：Herman Miller, Secretlab
**收纳**：IKEA SKÅDIS, IKEA Alex, IKEA Karlby

### Tier 3：平价品牌（新增，提示词用品类+外观描述，不用品牌名）
小米、公牛、绿联、奥睿科 → 用 "compact white USB hub" 等描述
AOC、HKC → 用 "budget 4K monitor with thin bezel" 等描述

### 使用规则
- Tier 1：提示词直接用品牌名
- Tier 2：提示词可用品牌名，但生成后需 review 确认辨识度
- Tier 3：提示词只用品类+视觉特征描述，文案中用品牌名
```

### 涉及文件

- `skills/xiaohongshu-replicator/generate/SKILL.md`

---

## 依赖关系

```
优化项 1（item-library 加价格）
    ↓ 被依赖
优化项 7（风格 DNA 预算变体）← 也依赖 → 优化项 6（补低预算参考图指引）

优化项 5（builder 加价格维度）→ 长期自动补充 → 优化项 1

优化项 2（generate 加预算约束）← 独立
优化项 3（copy 加预算格式）← 独立
优化项 4（cover 对比模式）← 独立
优化项 8（扩充白名单）← 独立
```

**建议执行顺序**：
1. 独立项并行：2、3、4、8（改 SKILL.md + 代码）
2. 数据项：1（item-library 补价格）→ 7（DNA 预算变体）
3. builder 改进：5
4. 指引文档：6
