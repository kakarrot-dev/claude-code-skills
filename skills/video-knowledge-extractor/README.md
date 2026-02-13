# Video Knowledge Extractor

自动分析本地视频内容，提炼总结成完整准确的知识库文章。

## 快速开始

### 1. 安装依赖

```bash
cd ~/Developer/skillsets/skills/video-knowledge-extractor/
pip install -r requirements.txt

# macOS 用户
brew install ffmpeg

# Linux 用户
sudo apt-get install ffmpeg
```

### 2. 配置知识库路径

编辑 `config.yaml`：

```yaml
knowledge_base:
  root_path: "/Users/你的用户名/Library/CloudStorage/OneDrive-个人/知识库"
```

### 3. 分析视频

```bash
python3 scripts/analyze_video.py "/path/to/video.mp4"
```

### 4. 提供内容分析

当脚本提示需要分析时：
- 粘贴 Claude 的 JSON 响应
- 或保存到 `~/.cache/video-knowledge-extractor/analysis_result.json`

## 功能特性

- ✅ 自动语音转录（Whisper）
- ✅ 繁简体自动转换
- ✅ 智能分类归档
- ✅ Obsidian 格式优化
- ✅ 自动索引维护
- ✅ 标题去重处理

## 输出格式

```yaml
---
title: 分类 · 核心主题
type: 视频笔记
created: YYYY-MM-DD
tags:
  - 标签1
  - 标签2
---

# 分类 · 核心主题

## 内容摘要
...

## 核心知识点
...

## 详细笔记
...
```

## 文档

- [完整使用指南](SKILL.md)
- [设计文档](../../docs/plans/2026-02-13-video-knowledge-extractor-design.md)
- [实现计划](../../docs/plans/2026-02-13-video-knowledge-extractor.md)

## 许可

MIT License
