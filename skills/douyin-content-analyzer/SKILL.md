---
name: douyin-content-analyzer
description: 对抖音/TikTok 视频进行音频提取和 Whisper 转录，并自动调用 obsidian-knowledge-writer 生成知识库文档。当需要从短视频中提取内容时使用。
---

# 抖音内容分析器

## 概述

抖音（中文TikTok）视频自动转录工具：提取音频并使用Whisper转录为文本，然后**委托给obsidian-knowledge-writer技能**完成知识文档生成和OneDrive存储。

**核心原则：** 质量优于速度 - 视频按顺序处理，一次一个，进行完整质量分析。

## 使用场景

**适用于：**
- 用户想要分析本地抖音/TikTok视频文件
- 需要从中文视频进行音频转录
- 想要从视频内容构建知识库

**不适用于：**
- 纯文本内容分析（使用直接文本处理）
- 直播分析（这是用于已保存的视频文件）
- 从URL下载视频（请使用手动下载方法）

## 处理规则

```dot
digraph processing_rules {
    "多个视频?" [shape=diamond];
    "串行处理" [shape=box, style=filled, fillcolor=lightgreen];
    "处理单个视频" [shape=box, style=filled, fillcolor=lightgreen];
    "一个视频完成?" [shape=diamond];
    "还有视频?" [shape=diamond];
    "全部完成" [shape=doublecircle];

    "多个视频?" -> "串行处理" [label="是"];
    "多个视频?" -> "处理单个视频" [label="否"];
    "串行处理" -> "一个视频完成?";
    "一个视频完成?" -> "还有视频?" [label="是"];
    "还有视频?" -> "串行处理" [label="是"];
    "还有视频?" -> "全部完成" [label="否"];
    "处理单个视频" -> "全部完成";
}
```

### 关键要求

**🚫 禁止 - 绝不这样做：**
1. ❌ **禁止批量并行处理** - 绝不同时处理多个视频
2. ❌ **禁止降低质量** - 绝不为了速度简化输出或降低质量
3. ❌ **禁止直接生成文档** - 绝不直接创建markdown文件
4. ❌ **禁止冗长的多视频输出** - 绝不为多个视频显示完整详情
5. ❌ **禁止为速度/效率创建脚本** - 绝不编写Python脚本来"优化"或"加速"处理

**✅ 必需 - 始终这样做：**
1. ✅ **仅串行处理** - 逐个处理视频，等待每个完成
2. ✅ **始终全质量** - 使用推荐的Whisper模型，完整分析
3. ✅ **委托给obsidian-knowledge-writer** - 始终调用obsidian-knowledge-writer技能生成文档
4. ✅ **多视频卡片式进度** - 显示紧凑的进度卡，不显示详细日志
5. ✅ **仅使用现有脚本** - 仅使用simple_analyze.py，绝不创建新脚本

### 工作流程

```
单个视频：
  视频文件 → 提取音频(ffmpeg) → 转录(Whisper) →
  调用obsidian-knowledge-writer技能 → 完成
  [显示详细进度]

多个视频：
  对每个视频按顺序：
    📹 [1/5] video1.mp4 ⏳ 转录中...
    📹 [1/5] video1.mp4 ✅ 完成 → 调用obsidian-knowledge-writer
    📹 [2/5] video2.mp4 ⏳ 转录中...
    📹 [2/5] video2.mp4 ✅ 完成 → 调用obsidian-knowledge-writer
    ...
  [仅显示卡片式进度，无详细日志]
```

**关键功能：**
- ✅ 串行处理（一次一个视频）
- ✅ 全质量转录（Whisper）
- ✅ 委托给obsidian-knowledge-writer完成文档生成
- ✅ 转录零外部API成本
- ✅ 通过OneDrive云同步（由obsidian-knowledge-writer处理）

## 快速参考

| 任务 | 命令 | 输出 |
|------|------|-----|
| **分析单个视频** | `python3 simple_analyze.py <video> [author]` | 转录 → 调用obsidian-knowledge-writer → 完整知识文档 |
| **分析多个视频** | 逐个运行simple_analyze.py（串行处理） | 每个视频完整处理，卡片式进度展示 |
| 测试转录 | `python3 test_transcribe.py <video>` | 仅显示转录结果，不生成文档 |
| 检查依赖 | `./setup.sh` | 安装Whisper、ffmpeg、PyYAML |

**重要：** 无批处理脚本。逐个处理视频以保证质量。

## 实现

### 架构

```
simple_analyze.py（协调器）
    ↓
├── 提取音频(ffmpeg)
├── 转录(Whisper)
└── 委托给obsidian-knowledge-writer技能
    ↓
    完整知识文档生成
    ↓
    OneDrive/知识库/{主题}/video-{hash}-{标题}.md
```

**此技能的职责：** 仅转录
**obsidian-knowledge-writer的职责：** 文档生成、分类、OneDrive存储

### 快速开始

```bash
# 1. 安装依赖
./setup.sh
brew install ffmpeg  # macOS

# 2. 分析单个视频
python3 simple_analyze.py "/path/to/video.mp4"

# 3. 带作者名（推荐）
python3 simple_analyze.py "/path/to/video.mp4" "作者名"

# 4. 多个视频 - 逐个处理
for video in /path/to/videos/*.mp4; do
    python3 simple_analyze.py "$video" "作者名"
    # 等待obsidian-knowledge-writer完成后再处理下一个视频
done
```

**关键：** 绝不并行运行多个`simple_analyze.py`进程。质量需要串行处理。

**如何获取视频：**
1. 抖音App → 分享 → 保存本地 → 传输到电脑
2. 在线工具：https://snaptik.app/ 或 https://douyin.wtf/

**输出：**
- 转录文件：`./douyin_analysis/{video}-转录.txt`
- 最终文档：由obsidian-knowledge-writer技能生成
  - 位置：`OneDrive/知识库/{主题}/video-{hash}-{标题}.md`
  - 格式：带YAML frontmatter的完整8模块知识文档
  - 索引：自动更新在`OneDrive/知识库/index.md`

### 与obsidian-knowledge-writer集成

转录完成后，此技能：
1. 将转录传递给obsidian-knowledge-writer技能
2. obsidian-knowledge-writer执行：
   - 深度内容分析（Claude）
   - 主题分类
   - 完整8模块文档生成
   - YAML frontmatter元数据
   - 繁体→简体中文转换
   - OneDrive存储
   - 索引更新

详见`obsidian-knowledge-writer`技能文档了解输出格式详情。

### 配置

编辑`config.yaml`自定义：

```yaml
# Whisper模型
whisper:
  model: "small"  # 推荐：small（平衡质量/速度）
  language: "zh"

# 输出选项
output:
  keep_local_transcript: true
  show_transcript: true
```

**模型选择：**
- 使用`small`平衡质量和速度（推荐）
- 绝不为了速度降级到`base` - 质量是优先级
- 仅在转录质量差时使用`medium`

## 危险信号 - 停止并重新考虑

这些想法意味着你即将违反规则：

| 想法 | 现实 |
|------|------|
| "我可以并行处理这些视频以提高速度" | 不。串行处理是强制性的质量保证。 |
| "用户想要快，让我批处理" | 不。用户想要质量结果。速度是次要的。 |
| "我用base模型省时间" | 不。最低使用small模型。质量不能妥协。 |
| "我可以直接生成简单markdown" | 不。始终委托给obsidian-knowledge-writer生成完整文档。 |
| "让我显示这10个视频的所有转录详情" | 不。多个视频=仅卡片式进度。 |
| "用户说'快速'，我应该简化输出" | 不。'快速'意味着高效工作流，而非降低质量。 |
| "批处理更高效" | 不。质量保证需要串行处理。 |
| "简单情况我可以跳过obsidian-knowledge-writer" | 不。始终使用obsidian-knowledge-writer。无例外。 |
| "让我写个快速脚本自动化这个" | 不。绝不创建脚本。仅使用现有simple_analyze.py。 |
| "我创建个批处理脚本加速" | 不。创建脚本=走捷径=违反质量标准。 |
| "简单Python循环会更快" | 不。更快≠更好。质量需要正确使用现有工具。 |
| "让我写个包装器优化工作流" | 不。工作流已经优化。不要创建脚本。 |

**所有这些都意味着：严格遵循处理规则。无捷径。**

## 常见错误

### ❌ 找不到配置文件

**问题：** `FileNotFoundError: config.yaml`

**修复：**
```bash
# 确保在技能目录中
cd /Users/kakarrot/Developer/skillsets/skills/douyin-content-analyzer/
python3 simple_analyze.py ./video.mp4
```

### ❌ ffmpeg未找到

**问题：** `ffmpeg: command not found`

**修复：**
```bash
# macOS
brew install ffmpeg

# Linux (Ubuntu/Debian)
sudo apt install ffmpeg
```

### ❌ Whisper识别不准确

**问题：** 中文转录质量差

**修复：** 检查config.yaml模型设置：
```yaml
whisper:
  model: "small"  # 推荐默认
```

如果仍然差，使用`medium`模型（更慢但更准确）。

**绝不**为了速度降级到`base` - 质量是优先级。

### ❌ 尝试批处理

**问题：** 尝试并行运行多个视频

**修复：** 这是禁止的。串行处理视频：
```bash
# ❌ 错误 - 并行处理
python3 simple_analyze.py video1.mp4 &
python3 simple_analyze.py video2.mp4 &

# ✅ 正确 - 串行处理
python3 simple_analyze.py video1.mp4
python3 simple_analyze.py video2.mp4
```

### ❌ 不调用obsidian-knowledge-writer

**问题：** 直接生成markdown文件

**修复：** 此技能仅转录。始终委托给obsidian-knowledge-writer生成文档。

## 性能说明

**每个视频处理时间（使用'small'模型）：**
- 音频提取：~5秒
- 转录：~30秒-2分钟（取决于视频长度）
- obsidian-knowledge-writer处理：~1-2分钟（Claude分析）

**总计：** 每个视频~2-4分钟

**重要：**
- 串行处理是强制性的（一次一个视频）
- 绝不为速度牺牲质量
- obsidian-knowledge-writer确保完整、准确的知识文档

## 使用示例

### 示例1：单视频分析

```bash
cd /Users/kakarrot/Developer/skillsets/skills/douyin-content-analyzer/

# 基础用法
python3 simple_analyze.py "/path/to/video.mp4"

# 带作者名（推荐）
python3 simple_analyze.py "/path/to/video.mp4" "刺猬星球super-i"
```

**输出：**
```
============================================================
🎬 处理视频: video.mp4
============================================================
   🎙️  提取音频: video.mp4
   🤖 使用Whisper转录音频（模型: small）...
   ✅ 转录完成，文本长度: 1234字符

   📝 调用obsidian-knowledge-writer技能...

[obsidian-knowledge-writer完成文档生成]

============================================================
✅ 处理完成！
============================================================
📄 知识文档已保存到OneDrive知识库
💡 完整的8模块知识结构，包含Claude深度分析
============================================================
```

### 示例2：多视频串行处理（卡片式进度）

```bash
# 多视频串行处理
for video in /path/to/videos/*.mp4; do
    python3 simple_analyze.py "$video" "作者名"
done
```

**输出（卡片式进度）：**
```
============================================================
📹 批量处理：共5个视频（串行处理）
============================================================

📹 [1/5] flux_tutorial_1.mp4
   ⏳ 转录中...
   ✅ 转录完成 → 调用obsidian-knowledge-writer
   ✅ 文档已保存

📹 [2/5] flux_tutorial_2.mp4
   ⏳ 转录中...
   ✅ 转录完成 → 调用obsidian-knowledge-writer
   ✅ 文档已保存

📹 [3/5] flux_tutorial_3.mp4
   ⏳ 转录中...
   ✅ 转录完成 → 调用obsidian-knowledge-writer
   ✅ 文档已保存

[... 继续直到完成所有视频 ...]

============================================================
✅ 全部完成！处理了5个视频
============================================================
```

**注意：** 多个视频无详细转录日志 - 仅卡片式进度。

### 示例3：Claude Code集成

转录后，obsidian-knowledge-writer自动：
- 用Claude分析内容
- 生成完整8模块知识文档
- 按主题分类
- 保存到OneDrive并带YAML frontmatter
- 更新知识库索引

无需手动干预。

## 实际效果

**之前：**
- 视频内容分散，难以引用
- 手动记笔记耗时
- 知识分散在各处

**之后：**
- 统一OneDrive知识库（通过obsidian-knowledge-writer）
- 按主题自动分类
- 带Claude分析的完整8模块知识文档
- 可搜索（Spotlight、OneDrive搜索）
- 跨设备同步
- 结构化供AI使用

**用例：**
- 从教程视频构建AI提示词库
- 学习技术技能（编码、设计等）
- 组织教育内容
- 创建个人知识库

**质量保证：**
- 串行处理确保一致质量
- obsidian-knowledge-writer提供完整分析
- 无捷径或质量妥协

## 依赖

**系统：**
- Python 3.8+
- openai-whisper
- ffmpeg
- PyYAML
- pathlib, hashlib, re（内置）

**技能：**
- obsidian-knowledge-writer技能（用于文档生成）

**安装：**
```bash
./setup.sh
brew install ffmpeg  # macOS
```
