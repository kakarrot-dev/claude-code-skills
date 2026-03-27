# 视频格式支持

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 支持的格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| MP4 | .mp4 | 最常见，推荐 |
| MOV | .mov | Apple 格式 |
| AVI | .avi | 传统格式 |
| MKV | .mkv | 高质量容器 |
| WebM | .webm | Web 格式 |

---

## 格式检测

使用 `_shared/scripts/file_utils.py` 中的 `detect_file_format()` 函数自动检测。

---

## 格式转换

如需转换格式：
```bash
ffmpeg -i input.mov -c:v copy -c:a copy output.mp4
```
