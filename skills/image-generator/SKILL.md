---
name: image-generator
description: 统一的 AI 图片生成接口，支持 Poe/Gemini/DALL-E 等多平台。当需要生成图片、批量生图、或调用图片 API 时使用。
---

# AI 图片生成器

## 概述

统一的 AI 图片生成接口，支持多平台。

**支持平台**：
- Poe API (nano-banana-pro)
- 未来可扩展：Gemini, DALL-E

---

## 使用场景

- 单张图片生成
- 批量图片生成
- 提示词测试

---

## 快速开始

```python
from _shared.scripts.poe_api import PoeClient

client = PoeClient()
success, text = await client.generate_image(
    prompt="桌面摄影",
    output_path=Path("output.png"),
)
```

---

## 注意事项

1. 使用 `_shared/scripts/poe_api.py` 的 PoeClient
2. 默认模型：nano-banana-pro
3. 自动检测图片格式并修正扩展名
