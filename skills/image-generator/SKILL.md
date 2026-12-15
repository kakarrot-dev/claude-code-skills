---
name: image-generator
description: 通过 Poe API 生成单张或批量图片，支持图片提示词测试。当需要生成图片、批量生图或调用 Poe 图片生成接口时使用。
---

# AI 图片生成器

## 概述

使用 Poe API 生成图片，默认模型为 `nano-banana-pro`。Gemini 和 DALL-E 暂未接入。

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
