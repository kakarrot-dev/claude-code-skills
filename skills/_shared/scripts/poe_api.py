#!/usr/bin/env python3
"""
Poe API 通用封装
提供图片生成、文本对话等功能
"""
import asyncio
import os
import re
import sys
from pathlib import Path
from typing import Optional, Tuple

try:
    import fastapi_poe as fp
except ImportError:
    print("请安装依赖：pip install fastapi-poe")
    sys.exit(1)


class PoeClient:
    """Poe API 客户端"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("POE_API_KEY", "")
        if not self.api_key:
            raise ValueError("请设置环境变量 POE_API_KEY 或传入 api_key 参数")

        self.max_retries = 8
        self.retry_interval = 20  # 秒

        # 支持的模型配置
        self.models = {
            "nano-banana-pro": {
                "bot_name": "nano-banana-pro",
                "label": "Gemini 3 Pro · 默认推荐",
                "type": "image",
            },
        }

    def detect_image_format(self, data: bytes) -> str:
        """检测图片实际格式，返回扩展名"""
        if data[:8] == b'\x89PNG\r\n\x1a\n':
            return ".png"
        elif data[:2] == b'\xff\xd8':
            return ".jpg"
        elif data[:4] == b'RIFF' and data[8:12] == b'WEBP':
            return ".webp"
        return ".png"  # 默认

    async def generate_image(
        self,
        prompt: str,
        output_path: Path,
        model: str = "nano-banana-pro",
        label: str = "图片",
    ) -> Tuple[bool, str]:
        """
        生成单张图片

        Args:
            prompt: 文本提示词
            output_path: 输出路径
            model: 模型名称
            label: 日志标签

        Returns:
            (success, response_text)
        """
        if model not in self.models:
            raise ValueError(f"未知模型 '{model}'，可用模型：{list(self.models.keys())}")

        bot_name = self.models[model]["bot_name"]

        for attempt in range(self.max_retries):
            try:
                messages = [fp.ProtocolMessage(role="user", content=prompt)]
                full_response = ""
                image_url = None

                async for partial in fp.get_bot_response(
                    messages=messages,
                    bot_name=bot_name,
                    api_key=self.api_key,
                ):
                    if hasattr(partial, "attachment") and partial.attachment:
                        att = partial.attachment
                        if att.content_type.startswith("image/"):
                            image_url = att.url
                    if not image_url and hasattr(partial, "data") and partial.data:
                        for attachment in getattr(partial.data, "attachments", []):
                            if attachment.content_type.startswith("image/"):
                                image_url = attachment.url
                    if partial.text:
                        full_response += partial.text

                # 从响应文本中提取图片 URL
                if not image_url:
                    patterns = [
                        r'!\[.*?\]\((https?://[^\s)]+)\)',
                        r'(https://psc\d*\.cf\d*\.poecdn\.net/[^\s"\'<>]+)',
                        r'(https://[^\s"\'<>]*poecdn[^\s"\'<>]+)',
                    ]
                    for pat in patterns:
                        m = re.search(pat, full_response)
                        if m:
                            image_url = m.group(1)
                            break

                if image_url:
                    import httpx
                    async with httpx.AsyncClient(timeout=60) as client:
                        resp = await client.get(image_url)
                        data = resp.content

                        # 检测实际格式并修正扩展名
                        actual_ext = self.detect_image_format(data)
                        if output_path.suffix != actual_ext:
                            output_path = output_path.with_suffix(actual_ext)

                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        output_path.write_bytes(data)

                    print(f"  ✅ [{label}] 已保存：{output_path}")
                    return True, full_response
                else:
                    print(f"  ⚠️  [{label}] 未获取到图片 URL（第{attempt+1}/{self.max_retries}次）")
                    if attempt < self.max_retries - 1:
                        print(f"  [{label}] 等待 {self.retry_interval}s 后重试...")
                        await asyncio.sleep(self.retry_interval)

            except Exception as e:
                print(f"  ❌ [{label}] 第{attempt+1}/{self.max_retries}次失败：{str(e)[:120]}")
                if attempt < self.max_retries - 1:
                    print(f"  [{label}] 等待 {self.retry_interval}s 后重试...")
                    await asyncio.sleep(self.retry_interval)

        return False, ""

    async def generate_images_batch(
        self,
        prompts: list[dict],
        output_dir: Path,
        model: str = "nano-banana-pro",
        prefix: str = "image",
    ) -> list[Tuple[int, bool]]:
        """
        批量生成图片

        Args:
            prompts: [{"index": 1, "prompt": "..."}, ...]
            output_dir: 输出目录
            model: 模型名称
            prefix: 文件名前缀

        Returns:
            [(index, success), ...]
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        results = []

        for item in prompts:
            idx = item["index"]
            prompt = item["prompt"]
            output_path = output_dir / f"{prefix}_{idx}.png"

            success, _ = await self.generate_image(
                prompt=prompt,
                output_path=output_path,
                model=model,
                label=f"图{idx}",
            )
            results.append((idx, success))

        return results
