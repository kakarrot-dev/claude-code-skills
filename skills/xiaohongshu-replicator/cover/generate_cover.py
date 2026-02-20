#!/usr/bin/env python3
"""
小红书封面图合成工具
将配图 + 文字排版合成为高点击率封面图

用法：
  python generate_cover.py --images img1.png img2.png ... \
    --title "主标题" --subtitle "副标题" \
    --tags "标签1" "标签2" \
    --style grid|single \
    --output out/cover.png
"""
import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    print("请安装依赖：pip install Pillow")
    sys.exit(1)

# ── 常量 ──────────────────────────────────────────────
WIDTH, HEIGHT = 1080, 1440
FONT_TITLE = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_BODY = "/System/Library/Fonts/Hiragino Sans GB.ttc"

# 配色方案
SCHEMES = {
    "dark": {
        "text": "#FFFFFF",
        "subtitle": "#E0E0E0",
        "accent": "#FFE135",
        "accent_text": "#1A1A1A",
        "overlay": (0, 0, 0, 140),  # 黑色遮罩 55%
    },
    "warm": {
        "text": "#FFFFFF",
        "subtitle": "#F5E6D3",
        "accent": "#FF6B35",
        "accent_text": "#FFFFFF",
        "overlay": (30, 15, 0, 130),
    },
    "cyber": {
        "text": "#FFFFFF",
        "subtitle": "#C8B8FF",
        "accent": "#00F5D4",
        "accent_text": "#1A1A1A",
        "overlay": (10, 0, 30, 150),
    },
}


def hex_to_rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        print(f"⚠️ 字体加载失败: {path}，使用默认字体")
        return ImageFont.load_default()


def make_grid_background(image_paths: list[str], overlay_rgba: tuple) -> Image.Image:
    """将多张图拼成 2×3 网格背景"""
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    cols, rows = 2, 3
    cell_w, cell_h = WIDTH // cols, HEIGHT // rows

    for i, path in enumerate(image_paths[:6]):
        if i >= cols * rows:
            break
        img = Image.open(path).convert("RGBA")
        # 居中裁剪
        ratio = max(cell_w / img.width, cell_h / img.height)
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
        left = (img.width - cell_w) // 2
        top = (img.height - cell_h) // 2
        img = img.crop((left, top, left + cell_w, top + cell_h))
        col, row = i % cols, i // cols
        bg.paste(img, (col * cell_w, row * cell_h))

    # 暗化遮罩
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), overlay_rgba)
    bg = Image.alpha_composite(bg, overlay)
    return bg


def make_single_background(image_path: str, overlay_rgba: tuple, blur: int = 3) -> Image.Image:
    """单张图暗化 + 模糊作为背景"""
    img = Image.open(image_path).convert("RGBA")
    ratio = max(WIDTH / img.width, HEIGHT / img.height)
    img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
    left = (img.width - WIDTH) // 2
    top = (img.height - HEIGHT) // 2
    img = img.crop((left, top, left + WIDTH, top + HEIGHT))
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur))
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), overlay_rgba)
    img = Image.alpha_composite(img, overlay)
    return img


def draw_text_with_stroke(
    draw: ImageDraw.ImageDraw,
    position: tuple,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: str,
    stroke_width: int = 3,
    stroke_fill: str = "#000000",
    anchor: str = "mm",
):
    """绘制带描边的文字"""
    draw.text(
        position,
        text,
        font=font,
        fill=hex_to_rgb(fill),
        anchor=anchor,
        stroke_width=stroke_width,
        stroke_fill=hex_to_rgb(stroke_fill),
    )


def draw_tag_pill(
    draw: ImageDraw.ImageDraw,
    center: tuple,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg_color: str,
    text_color: str,
):
    """绘制胶囊标签"""
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 24, 12
    x, y = center
    rect = [
        x - tw // 2 - pad_x,
        y - th // 2 - pad_y,
        x + tw // 2 + pad_x,
        y + th // 2 + pad_y,
    ]
    radius = (rect[3] - rect[1]) // 2
    draw.rounded_rectangle(rect, radius=radius, fill=hex_to_rgb(bg_color))
    draw.text((x, y), text, font=font, fill=hex_to_rgb(text_color), anchor="mm")


def generate_cover(
    image_paths: list[str],
    title: str,
    subtitle: str,
    tags: list[str],
    style: str,
    scheme_name: str,
    output_path: str,
    title_y_offset: int = 0,
):
    scheme = SCHEMES.get(scheme_name, SCHEMES["dark"])

    # 1. 背景
    if style == "grid" and len(image_paths) >= 3:
        bg = make_grid_background(image_paths, scheme["overlay"])
    else:
        bg = make_single_background(image_paths[0], scheme["overlay"])

    draw = ImageDraw.Draw(bg)

    # 2. 文字
    font_title = load_font(FONT_TITLE, 100)
    font_subtitle = load_font(FONT_BODY, 48)
    font_tag = load_font(FONT_BODY, 36)

    center_x = WIDTH // 2
    title_y = HEIGHT * 0.38 + title_y_offset

    # 主标题
    draw_text_with_stroke(
        draw,
        (center_x, title_y),
        title,
        font_title,
        fill=scheme["text"],
        stroke_width=4,
        stroke_fill="#000000",
    )

    # 副标题
    if subtitle:
        draw_text_with_stroke(
            draw,
            (center_x, title_y + 120),
            subtitle,
            font_subtitle,
            fill=scheme["subtitle"],
            stroke_width=2,
            stroke_fill="#000000",
        )

    # 标签
    if tags:
        tag_y = title_y + 210
        total_width = sum(font_tag.getbbox(t)[2] - font_tag.getbbox(t)[0] + 64 for t in tags) + 20 * (len(tags) - 1)
        start_x = center_x - total_width // 2
        for tag in tags:
            tw = font_tag.getbbox(tag)[2] - font_tag.getbbox(tag)[0] + 64
            pill_x = start_x + tw // 2
            draw_tag_pill(draw, (pill_x, tag_y), tag, font_tag, scheme["accent"], scheme["accent_text"])
            start_x += tw + 20

    # 3. 保存
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(str(output), quality=95)
    print(f"  ✅ 封面已保存: {output}")


def main():
    parser = argparse.ArgumentParser(description="小红书封面图合成工具")
    parser.add_argument("--images", nargs="+", required=True, help="配图路径（1张或多张）")
    parser.add_argument("--title", required=True, help="主标题")
    parser.add_argument("--subtitle", default="", help="副标题")
    parser.add_argument("--tags", nargs="*", default=[], help="标签词列表")
    parser.add_argument("--style", choices=["grid", "single"], default="grid", help="封面类型")
    parser.add_argument("--scheme", choices=list(SCHEMES.keys()), default="dark", help="配色方案")
    parser.add_argument("--title-y-offset", type=int, default=0, help="标题Y轴偏移")
    parser.add_argument("--output", default="out/cover.png", help="输出路径")

    args = parser.parse_args()

    generate_cover(
        image_paths=args.images,
        title=args.title,
        subtitle=args.subtitle,
        tags=args.tags,
        style=args.style,
        scheme_name=args.scheme,
        output_path=args.output,
        title_y_offset=args.title_y_offset,
    )


if __name__ == "__main__":
    main()
