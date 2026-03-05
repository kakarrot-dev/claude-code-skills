---
name: obsidian-knowledge-writer
description: 从视频转录、文章等内容生成结构化 Obsidian 知识库文档，支持 AI 深度分析、智能分类和自动索引。当需要将内容转化为知识文档时使用。
---

# 知识库文档生成器

> **重要：** 本 skill 遵循 [Obsidian Frontmatter 统一规范](../obsidian-frontmatter-standard.md)

## 概述

自动分析本地视频内容，提炼总结成完整、准确的知识库文章供 AI 学习和人类阅读。

**核心原则：** 完整、准确、无误、不删减、不添油加醋

## 使用场景

使用此技能当用户：
- 想要"分析视频"
- 需要"提取视频知识"
- 要求"视频转文档"
- 想"转录视频内容"
- 需要从本地视频构建知识库

## 功能特性

### 核心功能

✅ **全自动化流程**
- 一键完成：转录 → 分析 → 生成 → 分类 → 索引
- 无需人工干预（除内容分析需提供 Claude 响应）

✅ **智能处理**
- 自动语言检测（中文/英文）
- 繁简体自动转换（繁体→简体）
- 智能视频类型识别（教程/知识分享/产品演示）
- AI 自动分类归档

✅ **质量保证**
- 严格基于转录内容，不添加不删减
- 完整的 8 模块知识结构
- 自动去重（标题冲突处理）

✅ **Obsidian 优化**
- YAML frontmatter 元数据
- 标签自动生成
- 知识库索引自动维护
- 支持图谱关联

### 输出结构

生成的知识文档遵循 `obsidian-markdown-formatter:format` 的格式规范：

- H1 作为主标题（全文仅 1 个）
- H2 标题带语义化 emoji 前缀
- 段落/标题/列表间恰好 1 个空行
- 无序列表统一使用 `-`
- 中英文之间加空格
- 文档末尾保留 1 个空行

包含 8 大模块：

1. **📌 内容摘要** - 2-3 句话概括主要内容
2. **🎯 核心知识点** - 提炼关键要点列表
3. **📝 详细笔记** - 完整内容展开，按逻辑组织
4. **📋 操作步骤** - 教程类视频的具体步骤（可选）
5. **💡 关键概念解释** - 重要概念的定义和说明
6. **🚀 可操作建议** - 实践指导和建议
7. **📊 元数据标签** - `<details>` 折叠展示
8. **📝 原始转录** - `<details>` 折叠展示

### 元数据

YAML frontmatter 遵循 [Obsidian Frontmatter 统一规范](../obsidian-frontmatter-standard.md)。

**视频笔记的完整 frontmatter：**
```yaml
---
title: "分类 · 核心主题"
aliases: []
tags:
  - 标签1
  - 标签2
category: "主题分类"
created: 2024-02-13
modified: 2024-02-13
description: "一句话摘要（50-100字）"
status: complete
type: video-note
cssclasses: []
video_type: 教程类
duration: 5分30秒
language: zh
difficulty: 入门
source: video.mp4
---
```

**字段说明：**

通用基础字段（所有文档必需）：
- `title` - 文档标题，格式：`"分类 · 核心主题"`，必须用双引号
- `aliases` - 别名列表，无别名时为空数组 `[]`
- `tags` - 标签列表，全小写，多词用连字符
- `category` - 主分类，用双引号包裹
- `created` - 创建日期 YYYY-MM-DD，不加引号
- `modified` - 修改日期 YYYY-MM-DD，不加引号
- `description` - 一句话摘要（50-100字），用双引号
- `status` - 状态：`draft` | `in-progress` | `complete` | `archived`
- `type` - 文档类型：`video-note`（视频笔记）
- `cssclasses` - CSS 类列表，无类时为空数组 `[]`

视频专用字段（type=video-note 时必需）：
- `video_type` - 视频类型：`教程类` | `知识分享` | `产品演示`
- `duration` - 视频时长，如：`5分30秒`
- `language` - 主要语言：`zh` | `en` | `ja`
- `difficulty` - 难度等级（可选）：`入门` | `进阶` | `高级`
- `source` - 来源文件名或 URL

**详细规范请参考：** `skills/obsidian-frontmatter-standard.md`

## 使用方法

### 方式 1：通过 Claude Code

```
用户：请分析这个视频 /path/to/video.mp4

Claude 会自动：
1. 提取音频并转录
2. 识别视频类型
3. 生成分析提示
4. 等待您提供分析（粘贴 JSON 或从文件读取）
5. 生成格式化文档
6. 自动分类保存到 OneDrive
7. 更新知识库索引
```

### 方式 2：直接使用脚本

```bash
cd ~/Developer/skillsets/skills/video-knowledge-extractor/

# 基础用法
python3 scripts/analyze_video.py "/path/to/video.mp4"

# 指定作者
python3 scripts/analyze_video.py "/path/to/video.mp4" --author "作者名"

# 使用更大的 Whisper 模型（更准确）
python3 scripts/analyze_video.py "/path/to/video.mp4" --model medium

# 强制指定语言
python3 scripts/analyze_video.py "/path/to/video.mp4" --language zh
```

### 内容分析步骤

当脚本提示需要分析时，有两种方式：

**选项 1：直接粘贴**
```
脚本会暂停并提示您粘贴 Claude 的 JSON 响应
您复制分析结果，粘贴后按回车
```

**选项 2：文件交互**
```
1. 脚本生成分析提示保存到：
   ~/.cache/video-knowledge-extractor/analysis_prompt.txt

2. 使用 Claude 分析该提示，生成 JSON 结果

3. 保存 JSON 到：
   ~/.cache/video-knowledge-extractor/analysis_result.json

4. 脚本自动读取并继续处理
```

## 配置

编辑 `config.yaml` 自定义：

### 知识库路径

```yaml
knowledge_base:
  root_path: "/Users/你的用户名/Library/CloudStorage/OneDrive-个人/知识库"
```

### Whisper 模型

```yaml
whisper:
  model: "base"  # tiny/base/small/medium/large
  # 更大的模型 = 更准确，但更慢
```

### 主题分类

```yaml
knowledge_base:
  categories:
    AI绘画:
      keywords: [...]
    提示词工程:
      keywords: [...]
    # 添加自定义分类
```

### 临时文件

```yaml
file:
  temp_dir: "~/.cache/video-knowledge-extractor"
  keep_temp_files: false  # 是否保留临时文件
```

## 工作流程

```
视频文件
  ↓
[Step 1] 提取音频 (ffmpeg)
  ↓
[Step 2] 语音转录 (Whisper) + 繁简转换
  ↓
[Step 3] 类型检测（教程/知识/演示）
  ↓
[Step 4] 内容分析（Claude 深度分析）
  ↓
[Step 5] 文档生成（8 模块 Markdown）
  ↓
[Step 6] 保存 + 索引更新
  ↓
OneDrive 知识库
```

## 示例

### 输入

视频：`AI提示词创作技巧.mp4` (64秒)

### 输出

**文档**：`video-ac5d61-提示词创作三法.md`

**标题**：`AI绘画 · 提示词创作三法`

**分类**：AI绘画

**标签**：AI绘画, 提示词, Prompt, 五模块结构, 具体化, 专业词汇...

**索引更新**：自动添加到 `index.md` 的 "AI绘画" 分类下

## 常见问题

### Q: 视频没有音频怎么办？

A: 脚本会报错提示。请确保视频包含音频轨道。

### Q: 转录质量不好？

A: 使用更大的 Whisper 模型：
```bash
python3 scripts/analyze_video.py video.mp4 --model medium
```

### Q: 如何修改知识库路径？

A: 编辑 `config.yaml` 中的 `knowledge_base.root_path`

### Q: 英文视频会翻译成中文吗？

A: 会。Claude 分析时会将内容翻译为简体中文。

### Q: 如何处理相同标题的视频？

A: 自动添加日期后缀，如 `标题 (2026-02-13)`，避免冲突。

### Q: 可以批量处理吗？

A: 可以用脚本循环：
```bash
for video in /path/to/videos/*.mp4; do
  python3 scripts/analyze_video.py "$video"
done
```

## 技术栈

- **音频提取**：ffmpeg
- **语音转录**：OpenAI Whisper
- **繁简转换**：OpenCC
- **内容分析**：Claude (Sonnet 4.5)
- **文档格式**：Obsidian-compatible Markdown
- **配置管理**：PyYAML

## 依赖安装

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 ffmpeg（macOS）
brew install ffmpeg

# 安装 ffmpeg（Ubuntu/Debian）
sudo apt-get install ffmpeg
```

## 开发

详见设计文档：
- `docs/plans/2026-02-13-video-knowledge-extractor-design.md`
- `docs/plans/2026-02-13-video-knowledge-extractor.md`

## 许可

MIT License
