---
name: audio-transcriber
description: 使用 Whisper API 转录音频文件为文本，支持多语言和时间戳。当需要音频转文字、视频字幕提取、会议记录转录时使用。
---

# 音频转录器

## 概述

使用 Whisper API 将音频/视频文件转录为文本。

**核心功能**：
- 音频提取（从视频）
- Whisper 转录
- 多语言支持
- 时间戳标注

---

## 使用场景

- 视频字幕提取
- 会议记录转录
- 播客内容整理
- 语音备忘录转文字

---

## 快速开始

```bash
# 转录音频文件
python3 -c "
from _shared.scripts.whisper_api import WhisperClient
client = WhisperClient(model='base')
text = client.transcribe('audio.wav', language='zh')
print(text)
"

# 从视频提取并转录
python3 -c "
from _shared.scripts.whisper_api import WhisperClient
client = WhisperClient(model='base')
text = client.transcribe_video('video.mp4', language='zh')
print(text)
"
```

---

## 实现步骤

### Step 1: 检查依赖
- Whisper: `pip install openai-whisper`
- ffmpeg: `brew install ffmpeg`

### Step 2: 初始化客户端
```python
from _shared.scripts.whisper_api import WhisperClient
client = WhisperClient(model="base")
```

### Step 3: 转录
- 音频文件：`client.transcribe(audio_path, language="zh")`
- 视频文件：`client.transcribe_video(video_path, language="zh")`

---

## 模型选择

| 模型 | 速度 | 准确度 | 推荐场景 |
|------|------|--------|---------|
| tiny | 最快 | 较低 | 快速测试 |
| base | 快 | 中等 | **默认推荐** |
| small | 中等 | 较高 | 高质量需求 |
| medium | 慢 | 高 | 专业场景 |
| large | 最慢 | 最高 | 极致质量 |

---

## 注意事项

1. 使用 `_shared/scripts/whisper_api.py` 的 WhisperClient
2. 默认使用 base 模型
3. 支持中文、英文等多语言
4. 临时音频文件可选保留或删除
