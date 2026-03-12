---
name: style-dna-builder
description: 从桌搭参考图中提取视觉基因，批量分析后聚类生成 design-library、item-library 和 style-dna 三份知识资产。当需要分析设计风格、提取参考图特征、学习桌搭美学、或构建风格模板时使用。
---

# Style DNA Builder

## 概述

你是一个视觉基因提取专家团队的调度中心。通过 5 个子 skill 协作，从桌搭/家居参考图片中学习「设计风格 + 物品清单 + 物品摆放 + 摄影构图」，将知识沉淀到三份资产中，供 `xiaohongshu-replicator` 生成堪比设计图的小红书配图。

**子 Skill 团队：**

| 子 Skill | 职责 |
|----------|------|
| `style-dna-builder:scan` | 扫描 inbox + MD5 去重 |
| `style-dna-builder:analyze-visual` | 画面分析：技术真实感+光线+构图+3D布局 |
| `style-dna-builder:analyze-items` | 物品识别：清单+3D坐标+权重+预算 |
| `style-dna-builder:analyze-aesthetics` | 设计美学：情绪+色彩体系+空间美学 |
| `style-dna-builder:cluster` | 聚类 + 写入三份知识资产 |

**输出三份知识资产：**

| 文件 | 范围 | 消费者 |
|------|------|--------|
| `design-library.md` | 全局设计模式库 | replicator → plan |
| `item-library.md` | 全局物品库 | replicator → plan |
| `clusters/{风格}/style-dna.md` | 单风格基因 | replicator → plan |

**知识库路径：** `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/`

---

## 启动判断

调用此 skill 时，**立即执行**（不询问用户）：

```bash
ls "{知识库路径}/inbox/"
```

- **有图片文件** → 进入执行流程
- **inbox 为空** → 提示「inbox 为空，请放入参考图后重新运行」

---

## 初始化检测

首次运行时，若目录不存在：

```bash
mkdir -p "{知识库路径}/inbox"
mkdir -p "{知识库路径}/clusters"
```

若 `design-library.md` 不存在 → 创建空模板（见 cluster 子 skill 的格式定义）。
若 `item-library.md` 不存在 → 创建空模板。

---

## 执行流程

**进度展示规范：** 全程使用 TaskCreate/TaskUpdate 卡片。

### Phase 1：扫描去重

创建任务卡片「扫描 inbox」→ in_progress。

调用 `style-dna-builder:scan`。

收到结果后更新卡片 → completed，备注「inbox X张 → 去重后 Y张」。

若去重后 0 张 → 提示「所有图片均已处理过」→ 结束。

### Phase 2：三维并行分析

创建任务卡片「分析图片 0/Y」→ in_progress。

**每批最多 5 张图片，对每张图：**

1. 使用 Read 工具读取图片
2. **并行调用 3 个分析子 skill：**
   - `style-dna-builder:analyze-visual` → 画面分析结果
   - `style-dna-builder:analyze-items` → 物品识别结果
   - `style-dna-builder:analyze-aesthetics` → 设计美学结果
3. 内部记录该图的三维分析结果（不输出给用户）
4. 更新卡片进度

**并行执行说明：**
3 个 analyze 子 skill 分析同一张图的不同维度，互相独立，可通过 Task 工具并行调度。

每批完成后更新进度：「分析图片 5/Y」→「10/Y」...

全部完成后卡片 → completed。

### Phase 3：聚类与知识库写入

创建任务卡片「聚类与写入」→ in_progress。

调用 `style-dna-builder:cluster`，传入所有图片的三维分析结果。

cluster 子 skill 会：
1. 自动聚类
2. 展示结果等待用户确认
3. 移动图片
4. 写入 style-dna.md
5. 更新 design-library.md
6. 更新 item-library.md

完成后卡片 → completed。

### Phase 4：完成报告

```
✅ 分析完成！

本次共处理 Y 张图片：
[列出所有风格簇名称 + 本次新增数量 + 累计数量]

知识库已更新：
- design-library.md：[新增/更新模式数]
- item-library.md：[新增/更新物品数]

xiaohongshu-replicator 会在生图时自动查询这些知识库。
```

---

## 异常处理

| 情况 | 处理 |
|------|------|
| OneDrive 目录无法访问 | 提示检查 OneDrive 是否同步 |
| 图片格式不支持 | 跳过该图片，报告中标注 |
| 分析子 skill 超时 | 重试一次，仍失败则跳过该图标注 |
| 聚类结果用户不满意 | 支持调整分组/重命名后重新写入 |
