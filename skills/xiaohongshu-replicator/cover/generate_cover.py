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
from typing import Optional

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


def make_compare_background(
    left_path: str,
    right_path: str,
    overlay_rgba: tuple,
    left_label: str = "",
    right_label: str = "",
) -> Image.Image:
    """左右分屏对比背景，用于预算对比封面"""
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    half_w = WIDTH // 2
    # 图片区域占画面上半部 55%
    img_area_h = int(HEIGHT * 0.55)

    for i, path in enumerate([left_path, right_path]):
        img = Image.open(path).convert("RGBA")
        ratio = max(half_w / img.width, img_area_h / img.height)
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
        left_crop = (img.width - half_w) // 2
        top_crop = (img.height - img_area_h) // 2
        img = img.crop((left_crop, top_crop, left_crop + half_w, top_crop + img_area_h))
        x_offset = i * half_w
        bg.paste(img, (x_offset, 0))

    # 中间分割线
    draw = ImageDraw.Draw(bg)
    draw.line([(half_w, 0), (half_w, img_area_h)], fill=(255, 255, 255, 200), width=4)

    # 每侧底部渐变遮罩
    gradient = Image.new("RGBA", (half_w, 120), (0, 0, 0, 0))
    for y in range(120):
        alpha = int(180 * (y / 120))
        for x in range(half_w):
            gradient.putpixel((x, y), (0, 0, 0, alpha))
    bg.paste(gradient, (0, img_area_h - 120), gradient)
    bg.paste(gradient, (half_w, img_area_h - 120), gradient)

    # 预算标签
    if left_label or right_label:
        font_label = load_font(FONT_BODY, 40)
        label_y = img_area_h - 40
        colors = {"left": "#4CAF50", "right": "#FFB300"}  # 绿=低预算, 金=高预算
        if left_label:
            draw_tag_pill(draw, (half_w // 2, label_y), left_label, font_label, colors["left"], "#FFFFFF")
        if right_label:
            draw_tag_pill(draw, (half_w + half_w // 2, label_y), right_label, font_label, colors["right"], "#1A1A1A")

    # 下半部分暗化（文字区域）
    overlay = Image.new("RGBA", (WIDTH, HEIGHT - img_area_h), overlay_rgba)
    bg.paste(overlay, (0, img_area_h), overlay)

    return bg


def make_vote_background(
    top_path: str,
    bottom_path: str,
    overlay_rgba: tuple,
    top_label: str = "",
    bottom_label: str = "",
) -> Image.Image:
    """上下分屏 A/B 投票背景"""
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    half_h = HEIGHT // 2
    divider_h = 80  # VS 分割带高度

    # 上半区 + 下半区
    for path, area_h, y_offset in [
        (top_path, half_h - divider_h // 2, 0),
        (bottom_path, half_h - divider_h // 2, half_h + divider_h // 2),
    ]:
        img = Image.open(path).convert("RGBA")
        ratio = max(WIDTH / img.width, area_h / img.height)
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
        left_crop = (img.width - WIDTH) // 2
        top_crop = (img.height - area_h) // 2
        img = img.crop((left_crop, top_crop, left_crop + WIDTH, top_crop + area_h))
        bg.paste(img, (0, y_offset))

    # VS 分割带
    divider = Image.new("RGBA", (WIDTH, divider_h), (0, 0, 0, 180))
    bg.paste(divider, (0, half_h - divider_h // 2), divider)
    draw = ImageDraw.Draw(bg)
    font_vs = load_font(FONT_TITLE, 48)
    vs_y = half_h
    draw.text((WIDTH // 2, vs_y), "VS", font=font_vs, fill=(255, 255, 255), anchor="mm")

    # 方案标签
    if top_label or bottom_label:
        font_label = load_font(FONT_BODY, 36)
        if top_label:
            draw_tag_pill(draw, (WIDTH // 4, vs_y), top_label, font_label, "#FFFFFF", "#1A1A1A")
        if bottom_label:
            draw_tag_pill(draw, (WIDTH * 3 // 4, vs_y), bottom_label, font_label, "#FFFFFF", "#1A1A1A")

    # 整体暗化遮罩
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), overlay_rgba)
    bg = Image.alpha_composite(bg, overlay)
    return bg


def make_before_after_background(
    before_path: str,
    after_path: str,
    overlay_rgba: tuple,
) -> Image.Image:
    """左右分屏前后对比背景：左40% BEFORE（降饱和）+ 右60% AFTER（全彩）"""
    from PIL import ImageEnhance

    bg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    left_w = int(WIDTH * 0.4)
    right_w = WIDTH - left_w
    # 图片区域占画面上部 75%
    img_area_h = int(HEIGHT * 0.75)

    # BEFORE（左侧，降饱和）
    img_before = Image.open(before_path).convert("RGBA")
    ratio = max(left_w / img_before.width, img_area_h / img_before.height)
    img_before = img_before.resize(
        (int(img_before.width * ratio), int(img_before.height * ratio)), Image.LANCZOS
    )
    crop_left = (img_before.width - left_w) // 2
    crop_top = (img_before.height - img_area_h) // 2
    img_before = img_before.crop((crop_left, crop_top, crop_left + left_w, crop_top + img_area_h))
    # 降饱和
    img_before_rgb = img_before.convert("RGB")
    enhancer = ImageEnhance.Color(img_before_rgb)
    img_before_desat = enhancer.enhance(0.3).convert("RGBA")
    bg.paste(img_before_desat, (0, 0))

    # AFTER（右侧，全彩）
    img_after = Image.open(after_path).convert("RGBA")
    ratio = max(right_w / img_after.width, img_area_h / img_after.height)
    img_after = img_after.resize(
        (int(img_after.width * ratio), int(img_after.height * ratio)), Image.LANCZOS
    )
    crop_left = (img_after.width - right_w) // 2
    crop_top = (img_after.height - img_area_h) // 2
    img_after = img_after.crop((crop_left, crop_top, crop_left + right_w, crop_top + img_area_h))
    bg.paste(img_after, (left_w, 0))

    # 中间箭头
    draw = ImageDraw.Draw(bg)
    arrow_x = left_w
    arrow_y = img_area_h // 2
    font_arrow = load_font(FONT_TITLE, 64)
    # 白色圆形背景
    circle_r = 40
    draw.ellipse(
        [arrow_x - circle_r, arrow_y - circle_r, arrow_x + circle_r, arrow_y + circle_r],
        fill=(255, 255, 255, 220),
    )
    draw.text((arrow_x, arrow_y), "→", font=font_arrow, fill=(0, 0, 0), anchor="mm")

    # BEFORE / AFTER 标签
    font_label = load_font(FONT_BODY, 32)
    label_y = img_area_h - 50
    draw_tag_pill(draw, (left_w // 2, label_y), "BEFORE", font_label, "#666666", "#FFFFFF")
    draw_tag_pill(draw, (left_w + right_w // 2, label_y), "AFTER", font_label, "#4CAF50", "#FFFFFF")

    # 下半部分暗化
    overlay = Image.new("RGBA", (WIDTH, HEIGHT - img_area_h), overlay_rgba)
    bg.paste(overlay, (0, img_area_h), overlay)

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
    budget_labels: Optional[list] = None,
):
    scheme = SCHEMES.get(scheme_name, SCHEMES["dark"])

    # 1. 背景
    if style == "vote" and len(image_paths) >= 2:
        top_label = budget_labels[0] if budget_labels and len(budget_labels) > 0 else ""
        bottom_label = budget_labels[1] if budget_labels and len(budget_labels) > 1 else ""
        bg = make_vote_background(image_paths[0], image_paths[1], scheme["overlay"], top_label, bottom_label)
    elif style == "before-after" and len(image_paths) >= 2:
        bg = make_before_after_background(image_paths[0], image_paths[1], scheme["overlay"])
    elif style == "compare" and len(image_paths) >= 2:
        left_label = budget_labels[0] if budget_labels and len(budget_labels) > 0 else ""
        right_label = budget_labels[1] if budget_labels and len(budget_labels) > 1 else ""
        bg = make_compare_background(image_paths[0], image_paths[1], scheme["overlay"], left_label, right_label)
    elif style == "grid" and len(image_paths) >= 3:
        bg = make_grid_background(image_paths, scheme["overlay"])
    else:
        bg = make_single_background(image_paths[0], scheme["overlay"])

    draw = ImageDraw.Draw(bg)

    # 2. 文字
    font_title = load_font(FONT_TITLE, 100)
    font_subtitle = load_font(FONT_BODY, 48)
    font_tag = load_font(FONT_BODY, 36)

    center_x = WIDTH // 2
    if style == "compare":
        title_y = HEIGHT * 0.65 + title_y_offset
    else:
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
    parser.add_argument("--style", choices=["grid", "single", "compare", "vote", "before-after"], default="grid", help="封面类型")
    parser.add_argument("--budget-labels", nargs="*", default=None, help="预算标签（compare 模式，如 ¥3,000 ¥30,000）")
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
        budget_labels=args.budget_labels,
    )


if __name__ == "__main__":
    main()
