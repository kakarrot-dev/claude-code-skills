#!/usr/bin/env python3
"""
调用 Poe API 批量生成灵感图
每张图独立生成，不依赖参考图
用法：python generate_image.py <prompts_file> <output_dir> [--index N] [--model MODEL] [--count N] [--prefix PREFIX]
"""
import asyncio
import os
import re
import sys
from pathlib import Path
from typing import Optional

try:
    import fastapi_poe as fp
except ImportError:
    print("请安装依赖：pip install fastapi-poe")
    sys.exit(1)


POE_API_KEY = os.environ.get("POE_API_KEY", "")
MAX_RETRIES = 8
RETRY_INTERVAL = 20  # 秒，固定间隔

MODEL_CONFIGS = {
    "nano-banana-pro": {
        "bot_name": "nano-banana-pro",
        "label": "Gemini 3 Pro · 默认推荐",
    },
}

DEFAULT_MODEL = "nano-banana-pro"


def parse_prompts(prompts_file: str) -> "list[dict]":
    """从 prompts.md 按 ## Image N 或 ## Dual Image N 章节解析提示词列表"""
    content = Path(prompts_file).read_text(encoding="utf-8")
    sections = re.split(r"^##\s+(?:Dual\s+)?Image\s+(\d+)", content, flags=re.MULTILINE)

    prompts = []
    i = 1
    while i < len(sections) - 1:
        index = int(sections[i].strip())
        text = sections[i + 1].strip()
        text = re.sub(r"^---\s*$", "", text, flags=re.MULTILINE).strip()
        prompts.append({"index": index, "prompt": text})
        i += 2

    return prompts


async def generate_single(
    idx: int,
    prompt: str,
    output_path: Path,
    api_key: str,
    bot_name: str,
    version: Optional[int] = None,
) -> "tuple[int, bool, str]":
    """
    调用 Poe API 生成单张图片，纯文本提示词，失败后固定间隔重试。
    返回 (idx, success, bot_full_response)
    """
    version_label = f"v{version}" if version else ""
    label = f"图{idx}{version_label}"

    for attempt in range(MAX_RETRIES):
        try:
            messages = [fp.ProtocolMessage(role="user", content=prompt)]

            full_response = ""
            image_url = None

            async for partial in fp.get_bot_response(
                messages=messages,
                bot_name=bot_name,
                api_key=api_key,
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

            # 图片 URL 嵌在 text 中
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
                    # 检测实际格式，修正扩展名
                    if data[:8] == b'\x89PNG\r\n\x1a\n':
                        actual_ext = ".png"
                    elif data[:2] == b'\xff\xd8':
                        actual_ext = ".jpg"
                    elif data[:4] == b'RIFF' and data[8:12] == b'WEBP':
                        actual_ext = ".webp"
                    else:
                        actual_ext = output_path.suffix
                    if output_path.suffix != actual_ext:
                        output_path = output_path.with_suffix(actual_ext)
                    output_path.write_bytes(data)
                print(f"  ✅ [{label}] 已保存：{output_path}")
                return idx, True, full_response
            else:
                print(f"  ⚠️  [{label}] 未获取到图片 URL（第{attempt+1}/{MAX_RETRIES}次），响应：{full_response[:100]}")
                if attempt < MAX_RETRIES - 1:
                    print(f"  [{label}] 等待 {RETRY_INTERVAL}s 后重试...")
                    await asyncio.sleep(RETRY_INTERVAL)

        except Exception as e:
            print(f"  ❌ [{label}] 第{attempt+1}/{MAX_RETRIES}次失败：{str(e)[:120]}")
            if attempt < MAX_RETRIES - 1:
                print(f"  [{label}] 等待 {RETRY_INTERVAL}s 后重试...")
                await asyncio.sleep(RETRY_INTERVAL)

    return idx, False, ""


async def main(
    prompts_file: str,
    output_dir: str,
    only_index: Optional[int] = None,
    model_key: str = DEFAULT_MODEL,
    count: int = 1,
    prefix: str = "image",
):
    if not POE_API_KEY:
        print("错误：请设置环境变量 POE_API_KEY")
        sys.exit(1)

    config = MODEL_CONFIGS.get(model_key)
    if not config:
        print(f"错误：未知模型 '{model_key}'，可用模型：{list(MODEL_CONFIGS.keys())}")
        sys.exit(1)

    bot_name = config["bot_name"]
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    prompts = parse_prompts(prompts_file)
    print(f"模型：{config['label']}（{bot_name}）")
    print(f"每张生成 {count} 个版本\n")

    if only_index is not None:
        target = [p for p in prompts if p["index"] == only_index]
        if not target:
            print(f"错误：prompts.md 中找不到 Image {only_index}")
            sys.exit(1)
        items = target
        print(f"重新生成 {prefix}_{only_index} ...")
    else:
        items = prompts
        print(f"全量生成 {len(items)} 张图 ...")

    results = []
    for item in items:
        for v in range(1, count + 1):
            if count > 1:
                out_file = output_path / f"{prefix}_{item['index']}_v{v}.png"
            else:
                out_file = output_path / f"{prefix}_{item['index']}.png"
            idx, ok, _ = await generate_single(
                item["index"], item["prompt"], out_file, POE_API_KEY, bot_name, version=v if count > 1 else None,
            )
            results.append((idx, v, ok))

    print("\n--- 生成结果 ---")
    for idx, v, success in sorted(results):
        status = "✅" if success else "❌"
        name = f"{prefix}_{idx}_v{v}.png" if count > 1 else f"{prefix}_{idx}.png"
        print(f"  {status} {name}")

    failed = [(idx, v) for idx, v, success in results if not success]
    if failed:
        print(f"\n⚠️  {len(failed)} 张图片生成失败")
    else:
        print(f"\n✅ 全部 {len(results)} 张图片生成完成")


if __name__ == "__main__":
    if "--list-models" in sys.argv:
        print("可用模型：")
        for key, cfg in MODEL_CONFIGS.items():
            default = " (默认)" if key == DEFAULT_MODEL else ""
            print(f"  {key}: {cfg['label']}{default}")
        sys.exit(0)

    if len(sys.argv) < 3:
        print("用法：python generate_image.py <prompts.md路径> <输出目录> [--index N] [--model MODEL] [--count N] [--prefix PREFIX]")
        print("      python generate_image.py --list-models")
        sys.exit(1)

    only_index = None
    model_key = DEFAULT_MODEL
    count = 1
    prefix = "image"

    args = sys.argv[3:]
    i = 0
    while i < len(args):
        if args[i] == "--index" and i + 1 < len(args):
            only_index = int(args[i + 1])
            i += 2
        elif args[i] == "--model" and i + 1 < len(args):
            model_key = args[i + 1]
            i += 2
        elif args[i] == "--count" and i + 1 < len(args):
            count = int(args[i + 1])
            i += 2
        elif args[i] == "--prefix" and i + 1 < len(args):
            prefix = args[i + 1]
            i += 2
        else:
            print(f"未知参数：{args[i]}")
            sys.exit(1)

    asyncio.run(main(sys.argv[1], sys.argv[2], only_index, model_key, count, prefix))
