---
name: douyin-content-analyzer
description: 对抖音/TikTok 视频进行音频提取和 Whisper 转录，并自动生成知识库文档。当需要转录视频、分析抖音内容、提取短视频文字、或处理 .mp4 视频文件时使用。
---

# 抖音内容分析器

## 概述

抖音视频自动转录工具：提取音频并使用 Whisper 转录为文本，然后**委托给 obsidian-knowledge-writer skill** 完成知识文档生成和 OneDrive 存储。

**核心原则**: 质量优于速度 - 视频按顺序处理，一次一个，进行完整质量分析。

**详细文档**：
- [Whisper 配置详解](references/whisper-config.md)
- [视频格式支持](references/video-formats.md)
- [输出模板](references/output-templates.md)

---

## 使用场景

**适用于**：
- 分析本地抖音/TikTok 视频文件
- 从中文视频进行音频转录
- 从视频内容构建知识库

**不适用于**：
- 纯文本内容分析
- 直播分析
- 从 URL 下载视频

---

## 处理规则

### 关键要求

**🚫 禁止**：
1. ❌ 批量并行处理 - 绝不同时处理多个视频
2. ❌ 降低质量 - 绝不为了速度简化输出
3. ❌ 直接生成文档 - 绝不直接创建 markdown 文件
4. ❌ 创建新脚本 - 绝不编写 Python 脚本来"优化"处理

**✅ 必需**：
1. ✅ 仅串行处理 - 逐个处理视频，等待每个完成
2. ✅ 始终全质量 - 使用推荐的 Whisper 模型
3. ✅ 委托给 obsidian-knowledge-writer - 始终调用该 skill 生成文档
4. ✅ 多视频卡片式进度 - 显示紧凑的进度卡

### 工作流程

**单个视频**：
```
视频文件 → 提取音频(ffmpeg) → 转录(Whisper) →
调用 obsidian-knowledge-writer → 完成
```

**多个视频**：
```
对每个视频按顺序：
  📹 [1/5] video1.mp4 ⏳ 转录中...
  📹 [1/5] video1.mp4 ✅ 完成 → 调用 obsidian-knowledge-writer
  📹 [2/5] video2.mp4 ⏳ 转录中...
  ...
```

---

## 快速参考

| 任务 | 命令 | 输出 |
|------|------|-----|
| 分析单个视频 | `python3 simple_analyze.py <video> [author]` | 转录 → 知识文档 |
| 分析多个视频 | 逐个运行 simple_analyze.py | 卡片式进度 |
| 测试转录 | `python3 test_transcribe.py <video>` | 仅转录结果 |
| 检查依赖 | `./setup.sh` | 安装依赖 |

---

## 实现步骤

### Step 1: 检查依赖

确认已安装：
- Whisper: `pip install openai-whisper`
- ffmpeg: `brew install ffmpeg`
- PyYAML: `pip install pyyaml`

### Step 2: 提取音频

使用 `_shared/scripts/whisper_api.py` 中的 `WhisperClient.extract_audio()`：

```python
from _shared.scripts.whisper_api import WhisperClient

client = WhisperClient(model="base")
success = client.extract_audio(video_path, audio_path)
```

### Step 3: 转录文本

```python
text = client.transcribe(audio_path, language="zh")
```

### Step 4: 委托给 obsidian-knowledge-writer

调用 skill：
```
/obsidian-knowledge-writer

来源：抖音视频 - {文件名}
作者：{作者名}

{转录文本}
```

### Step 5: 清理临时文件

删除提取的音频文件（可选保留）。

---

## 注意事项

1. **串行处理**: 多个视频必须逐个处理，不并行
2. **质量优先**: 使用 base 或更高模型
3. **委托生成**: 不直接创建文档，委托给 obsidian-knowledge-writer
4. **进度展示**: 多视频时使用卡片式进度，不显示详细日志
