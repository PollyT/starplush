#!/usr/bin/env python3
"""Render a before/after contact sheet for a proposed violet outline ink."""

from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

import build_icons as b

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "2026-12-29-紫色描边试样.png"
CURRENT_INK = "#7c4575"
VIOLET_INK = "#8a63c4"

COLOURS = {
    "k": CURRENT_INK,
    "p": "#f58bb8",
    "P": "#ffd6e8",
    "d": "#c85d93",
    "l": "#b59be9",
    "L": "#eee3ff",
    "w": "#fffafd",
    "y": "#ffe7a3",
    "b": "#aed9f1",
    "g": "#9ed9c0",
}

GLYPHS = [
    ("new-chat-outline", "新会话"),
    ("search-outline", "搜索"),
    ("trash-outline", "心形垃圾桶"),
    ("terminal-outline", "终端"),
    ("sparkle", "星芒"),
]


def main():
    scale = 8
    icon_w = 16 * scale
    width = max(1000, 60 + len(GLYPHS) * (icon_w + 26))
    height = 630
    image = Image.new("RGB", (width, height), "#fff7fc")
    d = ImageDraw.Draw(image)
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 34)
        label_font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 22)
        small_font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 19)
    except OSError:
        title_font = label_font = small_font = ImageFont.load_default()

    d.text((60, 28), "紫色描边试样：只换描边色，图标形状不变", fill="#3c2948", font=title_font)
    d.text((60, 80), f"现在  {CURRENT_INK}        →        紫色  {VIOLET_INK}        （浅色主题；大图 8×，下方 16px 实际大小）", fill="#715c7b", font=small_font)

    for row, (ink, row_label) in enumerate(((CURRENT_INK, "现在"), (VIOLET_INK, "紫色试样"))):
        y = 130 + row * 210
        d.text((14, y + 48), row_label, fill="#715c7b", font=label_font)
        for col, (glyph, name) in enumerate(GLYPHS):
            g, final = b.ICON_BUILDERS[glyph]()
            x = 60 + col * (icon_w + 26)
            for yy, line in enumerate(final):
                for xx, ch in enumerate(line):
                    if ch == ".":
                        continue
                    c = ink if ch == "k" else COLOURS[ch]
                    d.rectangle([x + xx * scale, y + yy * scale,
                                 x + (xx + 1) * scale - 1, y + (yy + 1) * scale - 1], fill=c)
            # 16px actual-size proof, below the large icon
            for yy, line in enumerate(final):
                for xx, ch in enumerate(line):
                    if ch == ".":
                        continue
                    c = ink if ch == "k" else COLOURS[ch]
                    image.putpixel((x + xx, y + 16 * scale + 14 + yy), ImageColor.getrgb(c))
            d.text((x, y + 16 * scale + 44), name, fill="#715c7b", font=small_font)

    d.text((60, height - 34), "候选只用于预览，尚未全量替换。", fill="#715c7b", font=small_font)
    image.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
