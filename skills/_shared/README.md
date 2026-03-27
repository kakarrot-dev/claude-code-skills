# 共享工具库

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 概述

`_shared/` 提供跨 skills 复用的工具函数和参考文档。

---

## Scripts

### poe_api.py
Poe API 图片生成封装

**使用示例**:
```python
from _shared.scripts.poe_api import PoeClient

client = PoeClient()
success, text = await client.generate_image(
    prompt="桌面摄影",
    output_path=Path("output.png"),
)
```

### whisper_api.py
Whisper 音频转录封装

**使用示例**:
```python
from _shared.scripts.whisper_api import WhisperClient

client = WhisperClient(model="base")
text = client.transcribe_video(
    video_path=Path("video.mp4"),
    language="zh",
)
```

### file_utils.py
文件格式检测和处理

**使用示例**:
```python
from _shared.scripts.file_utils import detect_file_format

ext = detect_file_format(Path("image.png"))
```

---

## References

- `api-standards.md`: API 调用规范
- `error-handling.md`: 错误处理模式
- `output-formats.md`: 输出格式规范
