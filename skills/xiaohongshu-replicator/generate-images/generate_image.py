#!/usr/bin/env python3
"""
调用 Poe API（nano-banana-pro）生成图片
用法：python generate_image.py <prompts_file> <output_dir>
"""
import asyncio
import os
import re
import sys
from pathlib import Path

try:
    import fastapi_poe as fp
except ImportError:
    print("请安装依赖：pip install fastapi-poe")
    sys.exit(1)


POE_API_KEY = os.environ.get("POE_API_KEY", "")
BOT_NAME = "nano-banana-pro"


def parse_prompts(prompts_file: str) -> list[dict]:
    """从 prompts.md 按 ## Image N 章节解析提示词列表"""
    content = Path(prompts_file).read_text(encoding="utf-8")
    sections = re.split(r"^##\s+Image\s+(\d+)", content, flags=re.MULTILINE)

    prompts = []
    # sections: [前言, 编号, 内容, 编号, 内容, ...]
    i = 1
    while i < len(sections) - 1:
        index = int(sections[i].strip())
        text = sections[i + 1].strip()
        # 去掉 --- 分隔符
        text = re.sub(r"^---\s*$", "", text, flags=re.MULTILINE).strip()
        prompts.append({"index": index, "prompt": text})
        i += 2

    return prompts


async def generate_single(prompt: str, output_path: Path, api_key: str) -> bool:
    """调用 Poe API 生成单张图片，保存到 output_path"""
    try:
        message = fp.ProtocolMessage(role="user", content=prompt)
        full_response = ""
        image_url = None

        async for partial in fp.get_bot_response(
            messages=[message],
            bot_name=BOT_NAME,
            api_key=api_key,
        ):
            # 检查是否有图片附件
            if hasattr(partial, "data") and partial.data:
                for attachment in getattr(partial.data, "attachments", []):
                    if attachment.content_type.startswith("image/"):
                        image_url = attachment.url
            full_response += partial.text

        if image_url:
            # 下载图片
            import httpx
            async with httpx.AsyncClient() as client:
                resp = await client.get(image_url)
                output_path.write_bytes(resp.content)
            print(f"  ✅ 已保存：{output_path}")
            return True
        else:
            print(f"  ⚠️  未获取到图片 URL，原始响应：{full_response[:200]}")
            return False

    except Exception as e:
        print(f"  ❌ 生成失败：{e}")
        return False


async def main(prompts_file: str, output_dir: str):
    if not POE_API_KEY:
        print("错误：请设置环境变量 POE_API_KEY")
        sys.exit(1)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    prompts = parse_prompts(prompts_file)
    print(f"共 {len(prompts)} 张图片待生成")

    results = []
    for item in prompts:
        idx = item["index"]
        prompt = item["prompt"]
        img_path = output_path / f"image_{idx}.jpg"

        print(f"\n[{idx}/{len(prompts)}] 生成 image_{idx}.jpg ...")
        success = await generate_single(prompt, img_path, POE_API_KEY)
        results.append((idx, success))

    print("\n--- 生成结果 ---")
    for idx, success in results:
        status = "✅" if success else "❌"
        print(f"  {status} image_{idx}.jpg")

    failed = [idx for idx, success in results if not success]
    if failed:
        print(f"\n⚠️  以下图片生成失败，请使用 prompts.md 中对应提示词手动生成：{failed}")
    else:
        print("\n✅ 全部图片生成完成")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法：python generate_image.py <prompts.md路径> <输出目录>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1], sys.argv[2]))
