#!/usr/bin/env python3
"""
调用 Poe API（nano-banana-pro）生成图片
支持两阶段一致性生成：先生成图1作为视觉锚点，图2-N 以图1为对话上下文参考
用法：python generate_image.py <prompts_file> <output_dir> [--index N]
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
BOT_NAME = "nano-banana-pro"
MAX_RETRIES = 8
RETRY_INTERVAL = 20  # 秒，固定间隔


def parse_prompts(prompts_file: str) -> "list[dict]":
    """从 prompts.md 按 ## Image N 章节解析提示词列表"""
    content = Path(prompts_file).read_text(encoding="utf-8")
    sections = re.split(r"^##\s+Image\s+(\d+)", content, flags=re.MULTILINE)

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
    ref_image_url: Optional[str] = None,
) -> "tuple[int, bool, str, Optional[str]]":
    """
    调用 Poe API 生成单张图片，失败后固定间隔重试。
    ref_image_url：图1的实际 CDN 图片 URL，通过 Attachment 传入作为视觉参考。
    返回 (idx, success, bot_full_response, image_url)
    """
    for attempt in range(MAX_RETRIES):
        try:
            messages = []

            if ref_image_url:
                # 策略：图1图片作为独立的第一条用户消息，图2-6的角度提示词作为第二条消息
                # 这样模型先"看到"图1的完整视觉信息，再接收角度指令，
                # 避免大量文字描述覆盖视觉参考
                ref_intro = (
                    "This is the reference desk setup photo. "
                    "Study it carefully — every product, color, position, and lighting detail."
                )
                angle_instruction = (
                    "Now generate a new photo of this EXACT SAME desk setup. "
                    "Keep EVERY product identical — same brands, same models, same colors, same positions. "
                    "Only the camera angle changes. Follow the angle and composition instructions below:\n\n"
                    + prompt
                )
                try:
                    messages.append(fp.ProtocolMessage(
                        role="user",
                        content=ref_intro,
                        attachments=[fp.Attachment(url=ref_image_url, content_type="image/jpeg")],
                    ))
                    messages.append(fp.ProtocolMessage(role="bot", content="I can see the desk setup clearly. I'll generate a new photo with the exact same products, colors, positions and lighting, only changing the camera angle."))
                    messages.append(fp.ProtocolMessage(role="user", content=angle_instruction))
                except Exception:
                    # 如果多轮消息构造失败，回退到单条消息模式
                    fallback = ref_intro + "\n\n" + angle_instruction
                    messages.append(fp.ProtocolMessage(role="user", content=fallback))
            else:
                messages.append(fp.ProtocolMessage(role="user", content=prompt))

            full_response = ""
            image_url = None

            async for partial in fp.get_bot_response(
                messages=messages,
                bot_name=BOT_NAME,
                api_key=api_key,
            ):
                # 方式1：图片作为 partial.attachment 返回
                if hasattr(partial, "attachment") and partial.attachment:
                    att = partial.attachment
                    if att.content_type.startswith("image/"):
                        image_url = att.url
                # 方式2：旧格式 partial.data.attachments
                if not image_url and hasattr(partial, "data") and partial.data:
                    for attachment in getattr(partial.data, "attachments", []):
                        if attachment.content_type.startswith("image/"):
                            image_url = attachment.url
                if partial.text:
                    full_response += partial.text

            # 方式3：图片 URL 嵌在 text 中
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
                    output_path.write_bytes(resp.content)
                print(f"  ✅ [图{idx}] 已保存：{output_path}")
                return idx, True, full_response, image_url
            else:
                print(f"  ⚠️  [图{idx}] 未获取到图片 URL（第{attempt+1}/{MAX_RETRIES}次），响应：{full_response[:100]}")
                if attempt < MAX_RETRIES - 1:
                    print(f"  [图{idx}] 等待 {RETRY_INTERVAL}s 后重试...")
                    await asyncio.sleep(RETRY_INTERVAL)

        except Exception as e:
            print(f"  ❌ [图{idx}] 第{attempt+1}/{MAX_RETRIES}次失败：{str(e)[:120]}")
            if attempt < MAX_RETRIES - 1:
                print(f"  [图{idx}] 等待 {RETRY_INTERVAL}s 后重试...")
                await asyncio.sleep(RETRY_INTERVAL)

    return idx, False, "", None


async def main(prompts_file: str, output_dir: str, only_index: Optional[int] = None):
    if not POE_API_KEY:
        print("错误：请设置环境变量 POE_API_KEY")
        sys.exit(1)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    prompts = parse_prompts(prompts_file)

    if only_index is not None:
        # 单张重生成
        target = [p for p in prompts if p["index"] == only_index]
        if not target:
            print(f"错误：prompts.md 中找不到 Image {only_index}")
            sys.exit(1)
        item = target[0]
        print(f"重新生成 image_{only_index}.jpg ...")

        # 尝试加载图1的实际 CDN URL 作为视觉参考
        ref_url_path = output_path / "image_1_url.txt"
        ref_image_url = ref_url_path.read_text().strip() if ref_url_path.exists() and only_index != 1 else None

        if ref_image_url:
            print(f"  [图{only_index}] 使用图1图片 URL（Attachment 一致性模式）")
        elif only_index != 1:
            print(f"  [图{only_index}] 图1 URL 不存在，使用纯文字模式（一致性较弱）")

        results_raw = await asyncio.gather(
            generate_single(
                item["index"],
                item["prompt"],
                output_path / f"image_{item['index']}.jpg",
                POE_API_KEY,
                ref_image_url,
            )
        )
        results = [(r[0], r[1]) for r in results_raw]

    else:
        # 全量生成：两阶段
        overview = [p for p in prompts if p["index"] == 1]
        others = [p for p in prompts if p["index"] != 1]

        ref_image_url = None
        results = []

        # 阶段1：生成图1（全景，作为视觉锚点）
        if overview:
            print("阶段1：生成图1（全景参考图）...")
            idx1, ok1, resp1, img_url1 = await generate_single(
                overview[0]["index"],
                overview[0]["prompt"],
                output_path / "image_1.jpg",
                POE_API_KEY,
            )
            results.append((idx1, ok1))

            if ok1 and img_url1:
                # 保存图1的实际 CDN URL，供后续图片和单张重生成使用
                (output_path / "image_1_url.txt").write_text(img_url1)
                ref_image_url = img_url1
                print("  [图1] 已保存 CDN URL 作为视觉锚点，后续图片将以此为 Attachment 参考")
            else:
                print("⚠️  图1生成失败，后续图片将以纯文字模式生成（一致性较弱）")
        else:
            # 没有图1，尝试从已保存文件恢复 URL
            ref_url_path = output_path / "image_1_url.txt"
            if ref_url_path.exists():
                ref_image_url = ref_url_path.read_text().strip()
                print(f"  [跳过图1] 使用已保存的图1 URL")

        # 阶段2：图2-N，顺序生成，每张以图1为 Attachment 参考
        if others:
            mode = "Attachment 一致性模式（以图1为视觉参考）" if ref_image_url else "纯文字模式"
            print(f"\n阶段2：顺序生成图2–{others[-1]['index']}（{mode}）...")

            for item in others:
                idx_r, ok_r, _, _ = await generate_single(
                    item["index"],
                    item["prompt"],
                    output_path / f"image_{item['index']}.jpg",
                    POE_API_KEY,
                    ref_image_url,
                )
                results.append((idx_r, ok_r))

    print("\n--- 生成结果 ---")
    for idx, success in sorted(results):
        status = "✅" if success else "❌"
        print(f"  {status} image_{idx}.jpg")

    failed = [idx for idx, success in results if not success]
    if failed:
        print(f"\n⚠️  以下图片生成失败，请使用 prompts.md 中对应提示词手动生成：{failed}")
    else:
        print("\n✅ 全部图片生成完成")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法：python generate_image.py <prompts.md路径> <输出目录> [--index N]")
        sys.exit(1)
    only_index = None
    if "--index" in sys.argv:
        idx_pos = sys.argv.index("--index")
        only_index = int(sys.argv[idx_pos + 1])
    asyncio.run(main(sys.argv[1], sys.argv[2], only_index))
