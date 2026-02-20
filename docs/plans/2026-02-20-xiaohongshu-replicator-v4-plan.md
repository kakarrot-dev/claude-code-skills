# xiaohongshu-replicator v4 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将 xiaohongshu-replicator 从「仿真实照片」重构为「灵感图/效果图」内容生产工具

**Architecture:** 4 个子 skill（plan → copy → generate → review），每张图独立生成，风格一致性由 style-dna.md 驱动，分辨率严格统一 1080×1440

**Tech Stack:** Claude Code Skills（SKILL.md 提示词）+ Python（Poe API 图片生成）

**设计文档：** `docs/plans/2026-02-20-xiaohongshu-replicator-v4-design.md`

---

## Task 1: 清理 v3 未提交改动，创建 v4 分支

**Files:**
- 无新建/修改，仅 git 操作

**Step 1: 丢弃 v3 未提交改动**

v4 是完全重写，v3 的未提交改动不需要保留。

```bash
cd /Users/kakarrot/Developer/skillsets
git checkout -- skills/xiaohongshu-replicator/
```

**Step 2: 创建 feature 分支**

```bash
git checkout -b feature/xiaohongshu-replicator-v4
```

**Step 3: 确认干净状态**

```bash
git status
```

Expected: 工作目录干净，在 `feature/xiaohongshu-replicator-v4` 分支上

---

## Task 2: 删除旧子 skill 目录，创建新目录结构

**Files:**
- Delete: `skills/xiaohongshu-replicator/analyze/`
- Delete: `skills/xiaohongshu-replicator/generate-panorama/`
- Delete: `skills/xiaohongshu-replicator/generate-closeups/`
- Delete: `skills/xiaohongshu-replicator/generate-images/` （保留 generate_image.py 到新目录）
- Create: `skills/xiaohongshu-replicator/plan/`
- Create: `skills/xiaohongshu-replicator/copy/`
- Create: `skills/xiaohongshu-replicator/generate/`
- Keep: `skills/xiaohongshu-replicator/review/`

**Step 1: 备份 generate_image.py**

```bash
cp skills/xiaohongshu-replicator/generate-images/generate_image.py /tmp/generate_image.py.bak
```

**Step 2: 删除旧目录**

```bash
cd /Users/kakarrot/Developer/skillsets
git rm -r skills/xiaohongshu-replicator/analyze/
git rm -r skills/xiaohongshu-replicator/generate-panorama/
git rm -r skills/xiaohongshu-replicator/generate-closeups/
git rm -r skills/xiaohongshu-replicator/generate-images/
```

**Step 3: 创建新目录**

```bash
mkdir -p skills/xiaohongshu-replicator/plan
mkdir -p skills/xiaohongshu-replicator/copy
mkdir -p skills/xiaohongshu-replicator/generate
```

**Step 4: 恢复 generate_image.py 到新目录**

```bash
cp /tmp/generate_image.py.bak skills/xiaohongshu-replicator/generate/generate_image.py
```

**Step 5: Commit**

```bash
git add -A skills/xiaohongshu-replicator/
git commit -m "refactor: restructure xiaohongshu-replicator for v4 - remove old sub-skills, create new directories"
```

---

## Task 3: 写主入口 SKILL.md + skill.json

**Files:**
- Modify: `skills/xiaohongshu-replicator/skill.json`
- Modify: `skills/xiaohongshu-replicator/SKILL.md`

**Step 1: 更新 skill.json**

```json
{
  "name": "xiaohongshu-replicator",
  "description": "小红书桌搭灵感图生成器（主入口），选题策划 → 文案生成 → 批量生图 → 审核选图，专为数码桌搭赛道设计"
}
```

**Step 2: 重写 SKILL.md**

主入口职责：
- 接收用户输入（风格 + 预算 + 目标人群 + 内容角色）
- 介绍 4 步工作流
- 按顺序调用子 skill
- 管理用户确认节点

SKILL.md 必须包含以下章节：

```markdown
# 小红书数码桌搭灵感图生成器

## 概述
- v4 灵感图模式，不是仿真实照片
- 4 个子 skill：plan → copy → generate → review
- 每张图独立生成，风格一致性由 style-dna.md 驱动

## 启动流程
1. 询问用户：风格选择（列出 clusters/ 下可用风格）
2. 询问用户：预算范围、目标人群、内容角色
3. 确认参数后开始执行

## 工作流

### Phase 1: 选题策划
调用 xiaohongshu-replicator:plan
输入：用户参数 + style-dna.md
输出：选题方案（图组编排 + 产品推荐清单）

### Phase 2: 文案生成
调用 xiaohongshu-replicator:copy
输入：选题方案
输出：note.md

### Phase 3: 批量生图
调用 xiaohongshu-replicator:generate
输入：选题方案 + style-dna.md
输出：prompts.md + 18张候选图

⏸ 用户确认节点：查看候选图，可要求重生成

### Phase 4: 审核选图
调用 xiaohongshu-replicator:review
输入：18张候选图 + note.md
输出：review.md + 推荐6张最终组合

⏸ 用户确认节点：选择最终发布组合

## 输出目录结构
out/ 包含：note.md + prompts.md + review.md + image_*.jpg

## 合规提醒
发布时必须勾选「AI辅助创作」标识
```

关键规则：
- 风格库路径：`/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/`
- 启动时读取 clusters/ 目录列表展示可用风格
- 4 种内容角色：风格合集 / 预算分级 / 氛围沉浸 / 单品种草

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/skill.json skills/xiaohongshu-replicator/SKILL.md
git commit -m "feat: rewrite xiaohongshu-replicator main entry for v4 inspiration mode"
```

---

## Task 4: 写 plan 子 skill（选题策划）

**Files:**
- Create: `skills/xiaohongshu-replicator/plan/skill.json`
- Create: `skills/xiaohongshu-replicator/plan/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:plan",
  "description": "选题策划：加载风格DNA，确定内容角色、图组编排和产品推荐清单"
}
```

**Step 2: 写 SKILL.md**

SKILL.md 必须包含以下章节：

```markdown
# 选题策划（Plan）

## 职责
接收用户参数，加载 style-dna.md，输出完整选题方案

## 输入
- 风格名称（对应 clusters/ 下的目录）
- 预算范围（如 ¥10,000 / ¥30,000 / ¥50,000）
- 目标人群（如 程序员/游戏玩家/设计师/大学生）
- 内容角色（风格合集/预算分级/氛围沉浸/单品种草）

## 执行流程

### 1. 加载风格 DNA
读取 /Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/clusters/{风格名}/style-dna.md
提取：材质语言、色彩美学、光线系统、标配物件、禁止元素、气氛关键词

### 2. 确定图组编排
根据内容角色规划 6 张图的分工：
- 风格合集：6张不同风格变体
- 预算分级：2-3组不同预算方案
- 氛围沉浸：同风格6个不同视角/氛围
- 单品种草：1个核心产品在6种场景中

每张图定义：
- 视角（正面广角/45°俯拍/侧面/低角度）
- 核心产品焦点（品类+视觉特征，不写品牌型号）
- 差异化变量（色调/布局/氛围变化）

### 3. 产品推荐清单
为文案准备真实产品推荐（这部分写品牌+型号+价格）：
- 每张图对应 2-3 个产品推荐
- 必须是真实可购买的产品
- 包含：品牌、型号、参考价格、推荐理由
- 围绕预算合理搭配

### 4. 全球知名产品判断
仅以下高辨识度产品可在提示词中写品牌名：
Marshall、iMac、PlayStation 5、Xbox、Nintendo Switch、
Samsung Odyssey、Coca-Cola、IKEA（特定产品如 DETOLF）
其余产品在提示词中一律用「品类+视觉特征」描述

## 输出格式
输出一份结构化的选题方案（Markdown），包含：
1. 风格DNA摘要
2. 内容角色和标题方向
3. 6张图的编排表（每张的视角/焦点/差异点）
4. 产品推荐清单（真实品牌+价格）
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/plan/
git commit -m "feat: add plan sub-skill for topic planning and style-dna loading"
```

---

## Task 5: 写 copy 子 skill（文案生成）

**Files:**
- Create: `skills/xiaohongshu-replicator/copy/skill.json`
- Create: `skills/xiaohongshu-replicator/copy/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:copy",
  "description": "文案生成：基于选题方案生成灵感推荐风格的小红书笔记文案"
}
```

**Step 2: 写 SKILL.md**

SKILL.md 必须包含以下章节：

```markdown
# 文案生成（Copy）

## 职责
基于 plan 阶段的选题方案，生成灵感推荐风格的小红书笔记文案

## 输入
- 选题方案（来自 plan 阶段）
- 图组编排表
- 产品推荐清单

## 定位
灵感推荐 / 方案种草，不是第一人称桌搭分享

## 标题公式

### 数字型
"{N}种{风格}电竞房灵感｜{情绪钩子}"
示例：6种暗黑风电竞房灵感｜直男审美天花板

### 预算型
"{低价}vs{高价} 桌搭效果对比｜你选哪个"
示例：1万vs3万桌搭效果对比｜预算不同差距这么大？

### 人群型
"{人群}必看！{风格}桌搭方案"
示例：程序员必看！极简工作站方案｜效率翻倍

### 种草型
"这组{风格}桌搭我能看一整天"
示例：这组暖木风桌搭我能看一整天｜治愈感拉满

## 正文结构

### 开头钩子（1句）
引发共鸣或好奇，不用第一人称"我"
示例：
- "刷了100个桌搭，整理出这6种最火的风格"
- "想装电竞房又怕翻车？这几种方案闭眼抄"

### 风格介绍（1-2句）
简要描述风格的核心特点和适合人群

### 产品推荐（核心变现段）
每张图对应 2-3 个产品：
格式：[图N] 品牌 型号 | ¥价格 | 一句话推荐理由
示例：
[图1] Marshall Stanmore III | ¥2999 | 暗黑桌搭氛围神器🔥
[图2] Dell U2723QE | ¥3299 | 4K Type-C 一线连

### CTA（收藏+评论+关注导向）
示例：
- "喜欢哪种风格？评论区告诉我 👇"
- "收藏备用！装修前一定用得上 📌"
- "关注我，持续更新桌搭灵感"

### 话题标签（三层）
- 流量池（3-4个）：#电竞房 #桌搭 #房间布置 #数码好物
- 精准赛道（3-4个）：#暗黑风桌搭 #游戏房间装修 #数码桌面
- 互动池（1-2个）：#你的桌面长什么样 #收藏备用

## 禁止事项
- 不用第一人称 "我的桌搭"、"分享我的"
- 不暗示图片是真实拍摄
- 不虚构使用体验
- 不推荐无法购买的产品

## 输出
保存为 out/note.md
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/copy/
git commit -m "feat: add copy sub-skill for inspiration-style copywriting"
```

---

## Task 6: 写 generate 子 skill（批量生图）

**Files:**
- Create: `skills/xiaohongshu-replicator/generate/skill.json`
- Create: `skills/xiaohongshu-replicator/generate/SKILL.md`

**Step 1: 写 skill.json**

```json
{
  "name": "xiaohongshu-replicator:generate",
  "description": "批量生图：基于选题方案和风格DNA生成6张灵感图提示词，调用Poe API生成18张候选图"
}
```

**Step 2: 写 SKILL.md**

SKILL.md 必须包含以下章节：

```markdown
# 批量生图（Generate）

## 职责
为每张图生成独立提示词，调用 Poe API 批量生成候选图

## 输入
- 选题方案中的图组编排表（6张图的视角/焦点/差异点）
- style-dna.md（风格DNA）

## 核心规则
- 每张图完全独立生成，不参考其他图
- 风格一致性由 style-dna.md 保证，不靠图片互相参考
- 分辨率严格 1080×1440（3:4竖版），直接在提示词中要求
- 不写具体品牌型号（高辨识度产品除外）
- 拥抱 editorial/设计感美学，不假装手机拍照

## 提示词结构（3 模块）

### 模块 1: 格式 + 风格定位
固定前缀，每条提示词都必须以此开头：
```
VERTICAL PORTRAIT, 1080x1440 pixels, 3:4 aspect ratio.
Editorial desk setup photography, [风格名] aesthetic.
```

### 模块 2: 场景描述
从 style-dna.md 提取，组合成自然描述段落：
- 空间美学 → 设计流派 + 材质语言
- 色彩美学 → 主色 + 辅色 + 点缀色
- 光线系统 → 主光源 + 方向 + 色温分层
- 标配物件 → 选择 5-8 个核心物件，用品类+视觉特征描述
- 禁止元素 → 转为 negative prompt

### 模块 3: 差异化变量
每张图不同的部分：
- 视角：overhead 45° / front eye-level / low angle / side view
- 焦点产品：不同物件作为画面重心
- 色调微调：同风格下的冷暖变体
- 构图变化：全景展示 / 局部特写区域 / 对称vs不对称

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
Marshall, iMac, Apple, PlayStation, Xbox, Nintendo Switch,
Samsung Odyssey, Coca-Cola, IKEA DETOLF, Razer, Alienware

## 生成执行

### 输出 prompts.md
格式：
```
## Image 1
[完整提示词]

---

## Image 2
[完整提示词]

...
```

### 调用 generate_image.py
```bash
python generate_image.py prompts.md out/ --count 3
```
- 每张生成 3 个版本
- 共 18 张候选图
- 输出到 out/image_N_vM.jpg

### 如需重生成某张
```bash
python generate_image.py prompts.md out/ --index 3 --count 3
```

## 质量自检
生成完成后快速检查每张图：
- 是否竖版 3:4
- 是否有明显畸形（手指、物体变形）
- 是否有文字乱码
- 风格是否匹配 DNA
有问题的立即标记，后续 review 阶段处理
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/generate/
git commit -m "feat: add generate sub-skill for batch inspiration image generation"
```

---

## Task 7: 更新 generate_image.py

**Files:**
- Modify: `skills/xiaohongshu-replicator/generate/generate_image.py`

**Step 1: 删除两阶段一致性逻辑**

移除以下功能：
- `_build_messages_style_reference()` 中的参考图逻辑
- `_build_messages_conversational_edit()` 整个函数
- `_build_messages_multi_reference()` 整个函数
- `_STRATEGY_BUILDERS` 字典
- `build_messages()` 中的 strategy 分流
- `main()` 中的「阶段1/阶段2」两阶段逻辑
- `image_1_url.txt` 的读写逻辑
- 所有 `ref_image_url` 相关参数

**Step 2: 简化为纯文本提示词生成**

所有图片统一使用纯文本提示词，不附加参考图：
```python
async def generate_single(idx, prompt, output_path, api_key, bot_name, version=None):
    messages = [fp.ProtocolMessage(role="user", content=prompt)]
    # ... 其余生成逻辑不变
```

**Step 3: 简化 main() 流程**

```python
async def main(prompts_file, output_dir, only_index=None, model_key=DEFAULT_MODEL, count=1):
    # ... 初始化不变
    prompts = parse_prompts(prompts_file)

    if only_index is not None:
        # 单张重生成（不再需要参考图URL）
        target = [p for p in prompts if p["index"] == only_index]
        for v in range(1, count + 1):
            out_file = output_path / f"image_{only_index}_v{v}.jpg" if count > 1 else output_path / f"image_{only_index}.jpg"
            await generate_single(...)
    else:
        # 全量生成：顺序生成所有图（无两阶段）
        for item in prompts:
            for v in range(1, count + 1):
                out_file = output_path / f"image_{item['index']}_v{v}.jpg" if count > 1 else output_path / f"image_{item['index']}.jpg"
                await generate_single(...)
```

**Step 4: 清理 MODEL_CONFIGS**

只保留实际使用的模型，删除实验性模型：
```python
MODEL_CONFIGS = {
    "nano-banana-pro": {
        "bot_name": "nano-banana-pro",
        "label": "Gemini 3 Pro · 默认推荐",
    },
}
```

如需保留其他模型作为备选，可以保留但去掉 strategy 字段。

**Step 5: 更新文件头注释**

```python
"""
调用 Poe API 批量生成灵感图
每张图独立生成，不依赖参考图
用法：python generate_image.py <prompts_file> <output_dir> [--index N] [--model MODEL] [--count N]
"""
```

**Step 6: 运行验证**

```bash
python skills/xiaohongshu-replicator/generate/generate_image.py --list-models
```

Expected: 显示可用模型列表，无报错

**Step 7: Commit**

```bash
git add skills/xiaohongshu-replicator/generate/generate_image.py
git commit -m "refactor: simplify generate_image.py - remove two-stage consistency, independent generation"
```

---

## Task 8: 重写 review 子 skill

**Files:**
- Modify: `skills/xiaohongshu-replicator/review/skill.json`
- Modify: `skills/xiaohongshu-replicator/review/SKILL.md`

**Step 1: 更新 skill.json**

```json
{
  "name": "xiaohongshu-replicator:review",
  "description": "审核选图：从18张候选中评估视觉质量、风格一致性和产品自然度，推荐最佳6张发布组合"
}
```

**Step 2: 重写 SKILL.md**

```markdown
# 审核选图（Review）

## 职责
从候选图中评估质量，推荐最佳 6 张发布组合

## 输入
- 18 张候选图（out/image_N_vM.jpg，6张×3版本）
- note.md（文案）
- prompts.md（提示词，用于理解每张图的意图）

## 3 维度评估

### 维度 1: 视觉质量
- 构图是否有吸引力
- 色调是否协调
- 光影是否自然
- 细节是否精致
- 信息流中是否能吸引停留
- 评分：1-5 分

### 维度 2: 风格一致性
- 6 张图是否属于同一风格体系（同一美学 DNA）
- 色调是否统一（允许微调但不能跳跃）
- 材质语言是否一致
- 光线风格是否协调
- 评分：1-5 分

### 维度 3: 产品自然度
- 有无明显 AI 瑕疵：
  - 物体畸形（手指、键盘变形）
  - 文字乱码（屏幕/键帽上的文字）
  - 透视错误（空间扭曲）
  - 不自然重复图案
- 快速浏览是否无违和感
- 评分：1-5 分

## 选图逻辑

### 第一轮：版本内选优
每张图的 3 个版本中，选出最佳 1 张
标准：综合 3 维度评分最高

### 第二轮：组合协调性
6 张最佳版本组成一组，整体评估：
- 图1（封面）是否足够抓眼
- 6 张之间有足够多样性（不重复）
- 6 张之间有风格统一感（不跳跃）
- 整组浏览体验是否流畅

### 替换建议
如某张图所有 3 个版本都不合格：
- 标记为需重生成
- 给出提示词调整建议

## 不合格标准
以下情况判为不合格：
- 明显畸形（物体变形、多余肢体）
- 文字乱码清晰可见
- 透视严重错误
- 风格与 DNA 明显不符
- 分辨率/比例不对

## 输出
保存为 out/review.md，包含：

### 1. 逐图评分表
| 图片 | 视觉质量 | 风格一致 | 产品自然 | 总分 | 是否推荐 |
|------|---------|---------|---------|------|---------|
| image_1_v1 | 4 | 5 | 3 | 12 | ✅ |
| image_1_v2 | 3 | 5 | 4 | 12 | 备选 |
| ... | ... | ... | ... | ... | ... |

### 2. 推荐发布组合
列出推荐的 6 张图文件名 + 选择理由

### 3. 需重生成的图（如有）
列出不合格图 + 提示词调整建议

### 4. 发布建议
- 封面图选择
- 图片排序建议
- 文案配合建议
```

**Step 3: Commit**

```bash
git add skills/xiaohongshu-replicator/review/
git commit -m "feat: rewrite review sub-skill for visual quality and style consistency evaluation"
```

---

## Task 9: 端到端测试

**Step 1: 验证目录结构**

```bash
find skills/xiaohongshu-replicator -name "*.md" -o -name "*.json" -o -name "*.py" | sort
```

Expected:
```
skills/xiaohongshu-replicator/SKILL.md
skills/xiaohongshu-replicator/copy/SKILL.md
skills/xiaohongshu-replicator/copy/skill.json
skills/xiaohongshu-replicator/generate/SKILL.md
skills/xiaohongshu-replicator/generate/generate_image.py
skills/xiaohongshu-replicator/generate/skill.json
skills/xiaohongshu-replicator/plan/SKILL.md
skills/xiaohongshu-replicator/plan/skill.json
skills/xiaohongshu-replicator/review/SKILL.md
skills/xiaohongshu-replicator/review/skill.json
skills/xiaohongshu-replicator/skill.json
```

**Step 2: 验证所有 skill.json name 字段正确**

```bash
for f in $(find skills/xiaohongshu-replicator -name "skill.json"); do echo "=== $f ==="; cat "$f" | python3 -c "import sys,json; print(json.load(sys.stdin)['name'])"; done
```

Expected:
```
xiaohongshu-replicator
xiaohongshu-replicator:plan
xiaohongshu-replicator:copy
xiaohongshu-replicator:generate
xiaohongshu-replicator:review
```

**Step 3: 验证 generate_image.py 可执行**

```bash
cd skills/xiaohongshu-replicator/generate
python generate_image.py --list-models
```

Expected: 显示模型列表，无 import 错误

**Step 4: 功能测试**

在 Claude Code 中调用 `/xiaohongshu-replicator`，验证：
- [ ] 启动时列出可用风格
- [ ] plan 阶段正确加载 style-dna.md
- [ ] copy 阶段生成灵感推荐风格文案
- [ ] generate 阶段生成独立提示词 + 调用 API
- [ ] review 阶段评估候选图并推荐组合

**Step 5: Commit（如有修复）**

```bash
git add -A skills/xiaohongshu-replicator/
git commit -m "fix: address issues found during end-to-end testing"
```

---

## Task 10: 合并到 main

**Step 1: 确认所有测试通过**

```bash
git log --oneline feature/xiaohongshu-replicator-v4 --not main
```

**Step 2: 合并**

```bash
git checkout main
git merge feature/xiaohongshu-replicator-v4
```

**Step 3: 验证 main 分支状态**

```bash
git status
git log --oneline -5
```

---

## 任务依赖关系

```
Task 1 (清理+分支)
  → Task 2 (目录重构)
    → Task 3 (主入口)
    → Task 4 (plan)
    → Task 5 (copy)
    → Task 6 (generate SKILL.md)
    → Task 7 (generate_image.py)
    → Task 8 (review)
      → Task 9 (端到端测试)
        → Task 10 (合并)
```

Task 3-8 可以并行执行（互不依赖），但都依赖 Task 2 完成。
