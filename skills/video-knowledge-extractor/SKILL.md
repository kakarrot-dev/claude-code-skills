---
name: video-knowledge-extractor
description: This skill should be used when the user wants to "analyze a video", "extract knowledge from video", "convert video to markdown", "transcribe video content", or needs to build a knowledge base from local video files.
---

# Video Knowledge Extractor

## Overview

自动分析本地视频内容，提炼总结成完整、准确的知识库文章供 AI 学习和人类阅读。

**核心原则：** 完整、准确、无误、不删减、不添油加醋

## When to Use

- 分析本地视频文件（mp4, mov, avi等）
- 将视频内容转为结构化知识文档
- 建立视频知识库
- 自动转录和提炼视频知识点

## Quick Start

在 Claude Code 中调用：

```
用户：请分析这个视频 /path/to/video.mp4

Claude 会自动：
1. 提取音频并转录
2. 识别视频类型
3. 深度分析内容
4. 生成完整文档
5. 自动分类保存
6. 更新索引
```

或直接使用 Python 脚本：

```bash
cd ~/Developer/skillsets/skills/video-knowledge-extractor/
python3 scripts/analyze_video.py "/path/to/video.mp4"
```

## Features

- **全自动化** - 一键完成转录、分析、生成、分类
- **智能识别** - 自动识别视频类型（教程/知识分享/产品演示）
- **完整准确** - 严格基于转录内容，不添加不删减
- **双重优化** - 既适合 AI 检索，也方便人类阅读
- **多语言支持** - 中文直接分析，英文精准翻译
- **自动分类** - AI 自动归档到 OneDrive 知识库

## Output Structure

生成的知识文档包含8大模块：

- 内容摘要
- 核心知识点
- 详细笔记
- 实操步骤（教程类）
- 关键概念解释
- 可操作建议
- 元数据标签
- 原始转录文本

## Configuration

编辑 `config.yaml` 自定义：
- Whisper 模型选择（base/small/medium）
- 主题分类关键词
- 文档生成选项
- 存储路径

## Workflow

1. 用户提供视频路径
2. 自动提取音频并转录（Whisper）
3. Claude Code 深度分析内容
4. 生成完整结构化文档
5. 自动分类保存到 OneDrive
6. 更新知识库索引

## Examples

参考 `examples/` 目录获取配置和输出示例。

## Troubleshooting

常见问题：

**视频无音频**
- 错误：视频不包含音频轨道
- 解决：提供包含音频的视频文件

**转录质量低**
- 问题：噪音大、口音重
- 解决：在 config.yaml 中使用更大的 Whisper 模型（small 或 medium）

**OneDrive 路径错误**
- 问题：找不到知识库路径
- 解决：在 config.yaml 中修改 knowledge_base.root_path

详见设计文档：`docs/plans/2026-02-13-video-knowledge-extractor-design.md`
