# Whisper 配置详解

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 模型选择

| 模型 | 大小 | 速度 | 准确度 | 推荐场景 |
|------|------|------|--------|---------|
| tiny | 39M | 最快 | 较低 | 快速测试 |
| base | 74M | 快 | 中等 | **默认推荐** |
| small | 244M | 中等 | 较高 | 高质量需求 |
| medium | 769M | 慢 | 高 | 专业场景 |
| large | 1550M | 最慢 | 最高 | 极致质量 |

**默认使用 base 模型**，平衡速度和质量。

---

## 依赖安装

```bash
# 安装 Whisper
pip install openai-whisper

# 安装 ffmpeg（macOS）
brew install ffmpeg

# 安装 PyYAML
pip install pyyaml
```

---

## 音频提取

```bash
ffmpeg -i {video.mp4} -vn -acodec pcm_s16le -ar 16000 -ac 1 {audio.wav} -y
```

**参数说明**：
- `-vn`: 不处理视频
- `-acodec pcm_s16le`: 音频编码格式
- `-ar 16000`: 采样率 16kHz
- `-ac 1`: 单声道
- `-y`: 覆盖已存在文件

---

## 转录命令

```python
import whisper

model = whisper.load_model("base")
result = model.transcribe("audio.wav", language="zh")
text = result["text"]
```
