# xiaohongshu-replicator 迭代：双模式 + 多样性引导 + 构图约束

## 概述

本次迭代包含三个改动：

1. **多样性引导** — plan 阶段扫描已发布笔记的 plan.md，提取设计指纹，选品和构图时主动偏离已用风格
2. **Light + Night 双模式** — review 选出 6 张后，为每张生成对应光线翻转版本，最终 12 张图 + 封面
3. **构图约束收紧** — 正面为主（左右偏幅 < 20°），避免平视，统一稍俯视机位

## 改动 1：多样性引导

### 目标

避免账号内容审美疲劳和平台因重复率高限流。不是硬约束，是软性创意引导。

### 实现

**plan/SKILL.md 新增步骤：「已发布设计指纹扫描」**

在选品决策之前，扫描 `小红书发布库/*/plan.md`，提取每篇笔记的：

- **风格 DNA 摘要**：设计流派、材质语言、色彩系统、光线系统、气氛关键词
- **差异化变量**：机位、色调微调、光线方案、屏幕内容
- **选品清单**：装饰物品、挂画内容、绿植类型、灯具类型

生成一段「已发布设计指纹」摘要，格式示例：

```
## 已发布设计指纹

已发布 5 篇笔记，覆盖以下设计方向：

| 笔记 | 设计流派 | 色彩体系 | 材质语言 | 高频装饰 |
|------|---------|---------|---------|---------|
| 潮玩程序员 | 赛博朋克+潮玩 | 深灰+霓虹 | 金属+亚克力 | Bearbrick、高达模型 |
| 极简职人 | 北欧极简 | 暖白+胡桃木 | 木质+黄铜 | 爱迪生灯泡、蜡烛 |
| 复古收藏风 | 折衷主义 | 暖棕+墨绿 | 皮革+黄铜+木质 | 画廊墙、黑胶唱盘、吉他 |
| 白色科技风×2 | 苹果极简 | 纯白+银灰 | 白色烤漆+铝合金 | 极简线条画、PS5 |

建议本次回避：纯白苹果美学（已用2次）、Bearbrick、极简线条画、绿萝（已用5次）
建议尝试：日式侘寂、地中海、Mid-Century Modern 等未覆盖流派
```

### 引导维度

plan 在做选品和构图决策时，参考指纹摘要，在以下维度主动求变：

1. **设计流派** — 避免连续使用相同流派
2. **色彩体系** — 主色调和点缀色要有区分
3. **材质语言** — 木/金属/布艺/石材/玻璃等组合变化
4. **光线哲学** — 冷暖调性、自然光/人工光比例变化
5. **装饰物品** — 挂画内容、摆件类型、绿植品种换新
6. **空间布局** — 信息密度、前景/背景关系变化

### 发布库路径

```
/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/小红书发布库/
```

---

## 改动 2：灯具必备

### 必备品类扩展

从 7 类 → 8 类：

1. 显示器（双屏优先）
2. 键盘
3. 鼠标
4. 耳机（头戴式挂架）
5. 音箱（桌面两侧对称）
6. 椅子（人体工学/电竞椅）
7. 装饰（绿植/蜡烛/art print/时钟等）
8. **灯具**（台灯/落地灯/吸顶灯/ScreenBar/灯带，至少 1 件可亮灯具）

### 灯具在双模式中的表现

| 模式 | 灯具状态 | 主光源 |
|------|---------|-------|
| Light（日光） | 灯具在画面中但**不亮** | 自然窗光为主，5500-6500K |
| Night（夜景） | 灯具**亮起**，发出可见光晕 | 灯具+屏幕光+LED灯带，3500-5000K |

### 涉及文件

- `plan/SKILL.md` — 必备品类清单新增灯具
- `generate/SKILL.md` — 灯具描述规则（亮/不亮）

---

## 改动 3：Light + Night 双模式

### 新增流程

在原 Phase 4（review）之后、cover 之前，插入双模式生成阶段：

```
Phase 1: plan（选题策划）→ 执行指令包（含灯具选品）
Phase 2: copy（文案生成）→ note.md
Phase 3: generate（批量生图）→ 18 张候选图
  ⏸ 确认节点 1（查看候选图）
Phase 4: review（审核选图）→ 6 张推荐组合
  ⏸ 确认节点 2（选择发布组合）

--- 以下为新增 ---

Phase 5: dual-mode generate（双模式生成）
  5.1 分析每张选中图的光线条件，判定为 light 或 night
  5.2 为每张生成对应翻转模式的提示词：
      - light → night：自然光改为灯具光+屏幕光，色温降低，灯具亮起，加夜景氛围
      - night → light：人工光改为自然窗光，色温升高，灯具不亮，加日光明亮感
  5.3 每张生成 3 个变体（共 18 张候选）
  5.4 复用 generate_image.py 脚本生成图片
  ⏸ 确认节点 3（查看双模式候选图）

Phase 6: dual-mode review（双模式审核）
  6.1 对 18 张候选进行 review，每张选中图选 1 个最佳变体
  6.2 最终确定 6 对配对（12 张图）
  ⏸ 确认节点 4（确认最终 12 张配对）

Phase 7: cover（封面合成）
Phase 8: 打包输出 + 自动归档
```

### 提示词翻转规则

双模式提示词改写时，只修改以下段落，其余保持不变：

| 段落 | light → night 改写 | night → light 改写 |
|------|-------------------|-------------------|
| 风格定位行 | 加 "evening/night ambient" | 加 "natural daylight" |
| 色彩指令 | 降低白色占比，增加暖光反射描述 | 提高白色占比，去除人工光色彩 |
| 光线指令 | 自然光 → 灯具光+屏幕光+LED灯带，色温 3500-5000K | 人工光 → 窗光 5500-6500K，关闭所有灯具 |
| 灯具描述 | "turned on, emitting warm/cool glow" | "turned off, present but unlit" |
| 窗户描述 | "dark evening sky visible through window" | "soft daylight entering through window" |
| 负面提示 | 加 "no complete darkness" | 加 "no artificial colored light" |

### 文件命名

```
image_1_light.png   image_1_night.png
image_2_light.png   image_2_night.png
image_3_light.png   image_3_night.png
image_4_light.png   image_4_night.png
image_5_light.png   image_5_night.png
image_6_light.png   image_6_night.png
cover.png
```

### 变体文件命名（生成阶段）

```
# 双模式候选图（每张 3 变体）
dual_1_v1.png  dual_1_v2.png  dual_1_v3.png
dual_2_v1.png  dual_2_v2.png  dual_2_v3.png
...
dual_6_v1.png  dual_6_v2.png  dual_6_v3.png
```

review 选中后重命名为 `image_N_light/night.png`。

---

## 改动 4：构图约束收紧

### 新规则

| 维度 | 旧规则 | 新规则 |
|------|-------|-------|
| 水平角度 | 允许 0-30° 侧面 | **正面为主，左右偏幅 < 20°** |
| 垂直角度 | 平视为主（5° 俯角） | **稍俯视，15-25° 俯角** |
| 机位高度 | 110-120cm | **140-160cm**（抬高） |
| 焦距 | 24-50mm 混用 | 24-35mm 广角为主（俯视需更广） |

### 提示词模板更新

旧：
```
Camera position at eye level 120cm height, 150cm from desk front edge, straight-on with 5-degree downward angle.
```

新：
```
Camera position elevated at 150cm height, 160cm from desk front edge, front-facing with 20-degree downward angle. Slight overhead perspective showing desk surface layout clearly while maintaining full room context.
```

### 涉及文件

- `generate/SKILL.md` — 构图规则段落更新
- `plan/SKILL.md` — 构图指令模板中的机位参数更新

---

## 涉及文件汇总

| 文件 | 改动内容 |
|------|---------|
| `plan/SKILL.md` | ① 新增多样性扫描步骤 ② 灯具必备品类 ③ 构图指令机位参数 |
| `generate/SKILL.md` | ① 灯具日光/夜景描述规则 ② 双模式提示词翻转规则 ③ 构图约束更新 |
| `review/SKILL.md` | 支持双模式轮 review（Phase 6） |
| 主 `SKILL.md` | ① 新增 Phase 5-6 双模式流程 ② 输出结构更新（12 张 + 封面）③ 确认节点更新 |

**不需要新建子 skill，不需要改 Python 脚本。**

---

## 测试计划

1. **多样性引导测试** — 执行 plan，检查是否生成了「已发布设计指纹」摘要，选品是否与已有笔记有明显差异
2. **灯具必备测试** — 检查 plan 输出的选品清单是否包含灯具，generate 提示词中灯具是否按模式正确描述
3. **双模式流程测试** — 完整走一遍 Phase 5-6，验证提示词翻转质量和图片配对效果
4. **构图约束测试** — 检查生成图片是否符合俯视角度和正面约束
5. **端到端测试** — 完整执行一次全流程，验证 12 张图 + 封面输出
