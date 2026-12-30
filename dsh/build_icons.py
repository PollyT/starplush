#!/usr/bin/env python3
"""Generate the original pixel-art icon replacements for 星棉猫 Starplush.

The icon drawings are authored here as 16 x 16 character grids. Run this file
to rewrite the `ICONS` literal in client.js (the only generated output).
"""
from pathlib import Path
import json
import re

W = H = 16
TRANSPARENT = "."

# Palette characters used in the grids. The ink and coloured tones resolve
# through theme tokens on <use>, so the same glyph reads on light and dark.
PALETTE = {
    "k": "var(--dsw-starplush-ink, #7c4575)",
    "p": "var(--dsw-starplush-pink, #f58bb8)",
    "P": "var(--dsw-starplush-blush, #ffd6e8)",
    "d": "var(--dsw-starplush-deep, #c85d93)",
    "l": "var(--dsw-starplush-lilac, #b59be9)",
    "L": "var(--dsw-starplush-lilac-pale, #eee3ff)",
    "w": "var(--dsw-starplush-cream, #fffafd)",
    "y": "var(--dsw-starplush-gold, #ffe7a3)",
    "b": "var(--dsw-starplush-sky, #aed9f1)",
    "g": "var(--dsw-starplush-mint, #9ed9c0)",
}


def grid():
    return [[TRANSPARENT for _ in range(W)] for _ in range(H)]


def put(g, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c


def fill(g, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(g, x, y, c)
    return g


def clear(g, x0, y0, x1, y1):
    return fill(g, x0, y0, x1, y1, TRANSPARENT)


def ellipse(g, cx, cy, rx, ry, c):
    for y in range(H):
        for x in range(W):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(g, x, y, c)
    return g


def diamond(g, cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if abs(x - cx) + abs(y - cy) <= r:
                put(g, x, y, c)
    return g


def line(g, x0, y0, x1, y1, c, thick=1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    half = (thick - 1) // 2
    reach = (thick - 1) - half
    for i in range(n + 1):
        t = i / n
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t)
        for dy in range(-half, reach + 1):
            for dx in range(-half, reach + 1):
                put(g, x + dx, y + dy, c)
    return g


def outline(g, ink="k"):
    """Add a one-pixel outline in the empty cells around the artwork."""
    old = [row[:] for row in g]
    for y in range(H):
        for x in range(W):
            if old[y][x] != TRANSPARENT:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and old[ny][nx] != TRANSPARENT:
                    g[y][x] = ink
                    break
    return g


def rows(g):
    return ["".join(row) for row in g]


def show(name, g):
    print(f"\n{name}")
    for row in rows(g):
        print(row)


def finalize(g):
    outline(g)
    return rows(g)


# ---------------------------------------------------------------------------
# Icon masks. Each function returns the final 16 x 16 grid (outline included).
# ---------------------------------------------------------------------------

def icon_new_chat():
    g = grid()
    fill(g, 1, 1, 14, 10, "P")
    # soft corners
    for x, y in ((1, 1), (14, 1), (1, 10), (14, 10)):
        put(g, x, y, TRANSPARENT)
    # speech tail
    fill(g, 2, 10, 5, 11, "P")
    fill(g, 2, 12, 3, 12, "P")
    fill(g, 2, 13, 2, 13, "P")
    # little star at the centre
    diamond(g, 8, 5, 2, "y")
    put(g, 8, 5, "w")
    # one accent dot
    put(g, 12, 3, "p")
    put(g, 3, 3, "p")
    return g, outline(g)


def icon_search():
    g = grid()
    fill(g, 2, 2, 12, 12, "L")
    for x, y in ((2, 2), (3, 2), (2, 3), (12, 2), (11, 2), (12, 3),
                 (2, 12), (3, 12), (2, 11), (12, 12), (11, 12), (12, 11)):
        put(g, x, y, TRANSPARENT)
    ellipse(g, 7, 7, 2, 2, "w")
    diamond(g, 7, 7, 1, "y")
    line(g, 11, 11, 14, 14, "p", 2)
    return g, outline(g)


def icon_settings():
    g = grid()
    # magic gear with a pink heart-gem in the middle
    fill(g, 4, 4, 11, 11, "L")
    fill(g, 6, 1, 9, 3, "L")
    fill(g, 6, 12, 9, 14, "L")
    fill(g, 1, 6, 3, 9, "L")
    fill(g, 12, 6, 14, 9, "L")
    fill(g, 3, 3, 4, 4, "l")
    fill(g, 11, 3, 12, 4, "l")
    fill(g, 3, 11, 4, 12, "l")
    fill(g, 11, 11, 12, 12, "l")
    ellipse(g, 7.5, 7.5, 2.2, 2.2, "p")
    put(g, 7, 8, "P")
    put(g, 8, 8, "P")
    return g, outline(g)


def icon_panel_left():
    g = grid()
    fill(g, 1, 1, 14, 14, "w")
    fill(g, 1, 1, 5, 14, "P")
    fill(g, 1, 1, 14, 2, "L")
    line(g, 5, 1, 5, 14, "k", 1)
    diamond(g, 3, 7, 1, "p")
    put(g, 3, 7, "w")
    return g, outline(g)


def icon_sparkle():
    g = grid()
    diamond(g, 8, 7, 4, "y")
    diamond(g, 8, 7, 2, "w")
    diamond(g, 12, 12, 1, "p")
    diamond(g, 3, 12, 1, "l")
    put(g, 8, 7, "y")
    return g, outline(g)


def icon_plus():
    g = grid()
    fill(g, 6, 2, 9, 13, "p")
    fill(g, 2, 6, 13, 9, "p")
    fill(g, 7, 3, 8, 12, "P")
    fill(g, 3, 7, 12, 8, "P")
    put(g, 8, 7, "w")
    return g, outline(g)


def icon_ellipsis():
    g = grid()
    for cx, col in ((3, "p"), (8, "l"), (13, "p")):
        ellipse(g, cx, 8, 1.4, 1.4, col)
    return g, outline(g)


def icon_check():
    g = grid()
    line(g, 3, 8, 6, 11, "p", 2)
    line(g, 6, 11, 12, 4, "p", 2)
    put(g, 5, 9, "P")
    return g, outline(g)


def icon_chevron_down():
    g = grid()
    line(g, 3, 5, 8, 10, "p", 2)
    line(g, 8, 10, 13, 5, "p", 2)
    return g, outline(g)


def icon_chevron_up():
    g = grid()
    line(g, 3, 11, 8, 6, "p", 2)
    line(g, 8, 6, 13, 11, "p", 2)
    return g, outline(g)


def icon_chevron_right():
    g = grid()
    line(g, 6, 3, 11, 8, "p", 2)
    line(g, 11, 8, 6, 13, "p", 2)
    return g, outline(g)


def icon_chevron_left():
    g = grid()
    line(g, 10, 3, 5, 8, "p", 2)
    line(g, 5, 8, 10, 13, "p", 2)
    return g, outline(g)


def icon_close():
    g = grid()
    line(g, 4, 4, 12, 12, "p", 2)
    line(g, 12, 4, 4, 12, "p", 2)
    return g, outline(g)


def heart_mask():
    return [
        "..PP...PP..",
        ".PPPPPPPPP.",
        "PPPPPPPPPPP",
        "PPPPPPPPPPP",
        ".PPPPPPPPP.",
        "..PPPPPPP..",
        "...PPPPP...",
        "....PPP....",
        ".....P.....",
    ]


def icon_like_outline():
    g = grid()
    for y, row in enumerate(heart_mask()):
        for x, ch in enumerate(row):
            if ch != TRANSPARENT:
                put(g, x + 2, y + 3, "w")
    # soft pink inner rim
    for x, y in ((4, 6), (12, 6)):
        put(g, x, y, "P")
    return g, outline(g)


def icon_like_fill():
    g = grid()
    for y, row in enumerate(heart_mask()):
        for x, ch in enumerate(row):
            if ch != TRANSPARENT:
                put(g, x + 2, y + 3, "p")
    for x, y in ((4, 5), (5, 5), (4, 6)):
        put(g, x, y, "P")
    return g, outline(g)


def icon_trash():
    g = grid()
    # handle and rim
    fill(g, 5, 1, 10, 2, "L")
    fill(g, 2, 3, 13, 4, "L")
    # bin body, tapering at the base
    fill(g, 3, 5, 12, 12, "P")
    fill(g, 4, 13, 11, 13, "P")
    # little heart on the front
    for y, row in enumerate(["PP.PP", "PPPPP", ".PPP.", "..P.."]):
        for x, ch in enumerate(row):
            if ch != ".":
                put(g, 4 + x, 6 + y, "p")
    # highlight
    fill(g, 5, 5, 5, 12, "w")
    return g, outline(g)


def icon_folder():
    g = grid()
    fill(g, 1, 1, 5, 2, "P")
    fill(g, 1, 2, 14, 11, "P")
    fill(g, 1, 4, 13, 10, "L")
    # star on the folder cover
    diamond(g, 8, 7, 2, "y")
    put(g, 8, 7, "w")
    return g, outline(g)


def icon_folder_open():
    g = grid()
    fill(g, 1, 1, 5, 2, "P")
    fill(g, 1, 2, 14, 11, "P")
    fill(g, 1, 4, 14, 11, "L")
    fill(g, 2, 4, 12, 10, "P")
    diamond(g, 7, 7, 2, "y")
    put(g, 7, 7, "w")
    return g, outline(g)


def icon_terminal():
    g = grid()
    # monitor
    fill(g, 2, 1, 13, 9, "P")
    fill(g, 4, 3, 11, 7, "L")
    # crescent moon on the screen
    ellipse(g, 6, 5, 1.4, 1.4, "w")
    ellipse(g, 7, 4, 1.3, 1.3, "L")
    # base and heart
    fill(g, 2, 10, 13, 13, "P")
    fill(g, 3, 10, 12, 11, "w")
    fill(g, 9, 11, 12, 13, "p")
    put(g, 10, 11, "w")
    put(g, 4, 12, "l")
    put(g, 5, 12, "l")
    return g, outline(g)


def icon_edit():
    g = grid()
    line(g, 2, 13, 10, 5, "p", 3)
    line(g, 4, 11, 10, 5, "P", 1)
    fill(g, 10, 3, 12, 5, "p")
    diamond(g, 13, 3, 1, "y")
    return g, outline(g)


def icon_think():
    g = grid()
    ellipse(g, 8, 6, 5, 3, "L")
    ellipse(g, 4, 9, 2, 2, "L")
    ellipse(g, 12, 9, 2, 2, "L")
    diamond(g, 8, 6, 2, "y")
    put(g, 8, 6, "w")
    # trail bubbles
    put(g, 3, 13, "l")
    put(g, 2, 14, "l")
    return g, outline(g)


def icon_light():
    g = grid()
    ellipse(g, 8, 8, 3, 3, "P")
    diamond(g, 8, 8, 1, "y")
    for x, y in ((8, 1), (8, 15), (1, 8), (15, 8)):
        put(g, x, y, "p")
    for x, y in ((4, 4), (12, 4), (4, 12), (12, 12)):
        put(g, x, y, "p")
    return g, outline(g)


def icon_dark():
    g = grid()
    ellipse(g, 8, 8, 5, 5, "L")
    ellipse(g, 10, 6, 4.5, 4.5, TRANSPARENT)
    diamond(g, 12, 4, 1, "y")
    return g, outline(g)


def icon_followsystem():
    g = grid()
    ellipse(g, 8, 8, 5, 5, "P")
    # the right half of the disc is the night half
    for y in range(H):
        for x in range(8, W):
            if g[y][x] != TRANSPARENT:
                g[y][x] = "L"
    line(g, 8, 3, 8, 13, "l", 1)
    diamond(g, 5, 6, 1, "y")
    diamond(g, 11, 10, 1, "y")
    return g, outline(g)


def icon_personalization():
    g = grid()
    line(g, 2, 13, 8, 7, "l", 2)
    diamond(g, 11, 4, 2, "y")
    put(g, 11, 4, "w")
    diamond(g, 4, 4, 1, "p")
    diamond(g, 12, 12, 1, "p")
    return g, outline(g)


def icon_goal():
    g = grid()
    ellipse(g, 8, 8, 6, 6, "p")
    ellipse(g, 8, 8, 4, 4, TRANSPARENT)
    ellipse(g, 8, 8, 2, 2, "y")
    put(g, 8, 8, "w")
    return g, outline(g)


def icon_clock():
    g = grid()
    ellipse(g, 8, 8, 5, 5, "L")
    line(g, 8, 8, 8, 4, "p", 1)
    line(g, 8, 8, 11, 8, "p", 1)
    put(g, 8, 8, "d")
    for x, y in ((8, 3), (13, 8), (8, 13), (3, 8)):
        put(g, x, y, "l")
    return g, outline(g)


def icon_deliver_doc():
    g = grid()
    fill(g, 3, 1, 12, 14, "w")
    fill(g, 9, 1, 12, 4, "L")
    fill(g, 7, 1, 8, 4, "L")
    # writing lines and a star seal
    for y in (5, 7):
        fill(g, 5, y, 10, y, "p")
    diamond(g, 8, 11, 2, "y")
    put(g, 8, 11, "w")
    return g, outline(g)


def icon_pinwheel():
    g = grid()
    # four pinwheel petals around a small hub
    fill(g, 7, 1, 8, 7, "p")
    fill(g, 8, 7, 14, 8, "L")
    fill(g, 7, 8, 8, 14, "l")
    fill(g, 1, 7, 7, 8, "P")
    ellipse(g, 7, 7, 2, 2, "y")
    put(g, 7, 7, "w")
    return g, outline(g)


def icon_skill():
    g = grid()
    fill(g, 2, 2, 13, 13, "L")
    fill(g, 2, 2, 4, 13, "P")
    fill(g, 5, 3, 12, 12, "w")
    diamond(g, 8, 7, 2, "y")
    put(g, 8, 7, "w")
    fill(g, 5, 10, 11, 11, "p")
    return g, outline(g)


def icon_user():
    g = grid()
    ellipse(g, 8, 5, 3, 3, "P")
    fill(g, 3, 10, 12, 14, "L")
    fill(g, 5, 9, 10, 11, "L")
    diamond(g, 8, 12, 1, "p")
    return g, outline(g)


def icon_code():
    g = grid()
    line(g, 6, 3, 1, 8, "p", 2)
    line(g, 1, 8, 6, 13, "p", 2)
    line(g, 10, 3, 15, 8, "p", 2)
    line(g, 15, 8, 10, 13, "p", 2)
    fill(g, 7, 7, 8, 9, "y")
    return g, outline(g)


def icon_archive():
    g = grid()
    fill(g, 1, 2, 14, 4, "L")
    fill(g, 2, 5, 13, 13, "P")
    fill(g, 1, 5, 14, 5, "p")
    diamond(g, 8, 9, 2, "y")
    put(g, 8, 9, "w")
    fill(g, 8, 6, 14, 13, "L")
    diamond(g, 11, 9, 1, "w")
    return g, outline(g)


def icon_warning():
    g = grid()
    ellipse(g, 8, 8, 5, 5, "P")
    fill(g, 7, 4, 8, 9, "d")
    fill(g, 7, 11, 8, 12, "d")
    return g, outline(g)


def icon_dislike_outline():
    g = grid()
    for y, row in enumerate(heart_mask()):
        for x, ch in enumerate(row):
            if ch != TRANSPARENT:
                put(g, x + 2, y + 3, "w")
    for x, y in ((4, 6), (12, 6)):
        put(g, x, y, "P")
    outline(g)
    # a zig-zag crack makes it the broken-heart counterpart to the like heart
    for x, y in ((8, 4), (7, 6), (9, 7), (7, 9), (8, 11)):
        put(g, x, y, "k")
    return g, g


def icon_dislike_fill():
    g = grid()
    for y, row in enumerate(heart_mask()):
        for x, ch in enumerate(row):
            if ch != TRANSPARENT:
                put(g, x + 2, y + 3, "l")
    for x, y in ((4, 5), (5, 5), (4, 6)):
        put(g, x, y, "L")
    outline(g)
    for x, y in ((8, 4), (7, 6), (9, 7), (7, 9), (8, 11)):
        put(g, x, y, "k")
    return g, g


def icon_copy():
    g = grid()
    fill(g, 5, 2, 13, 10, "L")
    fill(g, 2, 5, 11, 14, "w")
    fill(g, 4, 7, 9, 7, "p")
    fill(g, 4, 9, 9, 9, "p")
    fill(g, 4, 11, 8, 11, "p")
    return g, outline(g)


def icon_refresh():
    g = grid()
    ellipse(g, 8, 8, 5, 5, "P")
    ellipse(g, 8, 8, 3, 3, TRANSPARENT)
    # open the ring at the upper right, then draw the arrow head there
    for x, y in ((8, 2), (9, 2), (10, 3), (11, 4), (12, 5), (13, 6), (13, 7)):
        put(g, x, y, TRANSPARENT)
    fill(g, 10, 1, 11, 5, "p")
    fill(g, 9, 2, 9, 4, "p")
    fill(g, 12, 3, 14, 5, "p")
    return g, outline(g)


def icon_play():
    g = grid()
    for i, y in enumerate(range(3, 13)):
        right = 4 + i
        fill(g, 4, y, min(right, 12), y, "p")
    fill(g, 5, 5, 9, 10, "P")
    return g, outline(g)


def icon_pause():
    g = grid()
    fill(g, 4, 3, 6, 12, "p")
    fill(g, 9, 3, 11, 12, "l")
    fill(g, 4, 4, 5, 11, "P")
    fill(g, 9, 4, 10, 11, "L")
    return g, outline(g)


def icon_download():
    g = grid()
    fill(g, 6, 2, 9, 9, "p")
    fill(g, 3, 8, 5, 10, "p")
    fill(g, 10, 8, 12, 10, "p")
    fill(g, 5, 10, 10, 11, "p")
    fill(g, 7, 12, 8, 13, "p")
    fill(g, 2, 13, 13, 14, "l")
    fill(g, 7, 4, 8, 9, "P")
    return g, outline(g)


def icon_upload():
    g = grid()
    fill(g, 6, 5, 9, 13, "p")
    fill(g, 2, 12, 13, 13, "l")
    fill(g, 7, 4, 8, 12, "P")
    # arrow head above the stem
    for i, y in enumerate(range(0, 4)):
        fill(g, 8 - i, y, 7 + i, y, "p")
    return g, outline(g)


def icon_question():
    g = grid()
    ellipse(g, 8, 8, 7, 7, "L")
    ellipse(g, 8, 8, 5, 5, TRANSPARENT)
    fill(g, 6, 4, 9, 5, "p")
    fill(g, 9, 5, 11, 7, "p")
    fill(g, 9, 7, 10, 8, "p")
    fill(g, 7, 8, 9, 10, "p")
    fill(g, 7, 11, 8, 12, "p")
    return g, outline(g)


def icon_info():
    g = grid()
    ellipse(g, 8, 8, 6, 6, "L")
    fill(g, 7, 3, 8, 4, "p")
    fill(g, 7, 6, 8, 11, "p")
    fill(g, 6, 11, 9, 12, "p")
    return g, outline(g)


def icon_checklist():
    g = grid()
    for y in (2, 7, 11):
        fill(g, 2, y, 4, y + 2, "l")
        put(g, 3, y + 1, "w")
        fill(g, 6, y + 1, 13, y + 1, "p")
        fill(g, 6, y + 2, 11, y + 2, "L")
    return g, outline(g)


def icon_pin():
    g = grid()
    ellipse(g, 8, 6, 4, 4, "p")
    for i, y in enumerate(range(9, 14)):
        fill(g, 8 - i // 2, y, 7 + i // 2, y, "p")
    ellipse(g, 8, 6, 1.5, 1.5, "L")
    return g, outline(g)


def icon_globe():
    g = grid()
    ellipse(g, 8, 8, 5, 5, "L")
    line(g, 8, 3, 8, 13, "p")
    line(g, 3, 8, 13, 8, "p")
    line(g, 4, 5, 12, 5, "p")
    line(g, 4, 11, 12, 11, "p")
    return g, outline(g)


def icon_branch():
    g = grid()
    line(g, 4, 3, 4, 12, "p")
    line(g, 4, 7, 11, 3, "p")
    line(g, 4, 9, 11, 12, "p")
    for x, y in ((3, 2), (11, 2), (11, 12)):
        fill(g, x, y, x + 2, y + 2, "l")
    return g, outline(g)


def icon_right_up():
    g = grid()
    line(g, 3, 13, 12, 4, "p", 2)
    fill(g, 8, 2, 13, 4, "p")
    fill(g, 12, 4, 14, 9, "p")
    return g, outline(g)


def icon_database():
    g = grid()
    ellipse(g, 8, 4, 5, 2, "L")
    fill(g, 3, 4, 13, 10, "L")
    ellipse(g, 8, 10, 5, 2, "L")
    line(g, 3, 7, 13, 7, "p")
    line(g, 3, 11, 13, 11, "p")
    return g, outline(g)


def icon_hub():
    g = grid()
    ellipse(g, 8, 8, 2, 2, "y")
    for x, y in ((2, 3), (13, 3), (2, 12), (13, 12)):
        line(g, 8, 8, x, y, "l")
        fill(g, x, y, x + 1, y + 1, "p")
    return g, outline(g)


def icon_paper_plane():
    g = grid()
    for i, y in enumerate(range(2, 9)):
        fill(g, 3 + i, y, 13, y, "L")
    fill(g, 4, 8, 8, 10, "p")
    fill(g, 6, 10, 8, 13, "p")
    line(g, 4, 4, 11, 6, "p")
    return g, outline(g)


def icon_sliders_two():
    g = grid()
    fill(g, 2, 5, 13, 5, "l")
    fill(g, 5, 3, 7, 7, "p")
    fill(g, 2, 10, 13, 10, "p")
    fill(g, 9, 8, 11, 12, "l")
    return g, outline(g)


def icon_cursor():
    g = grid()
    for i, y in enumerate(range(1, 10)):
        fill(g, 4, y, 4 + i, y, "p")
    fill(g, 4, 9, 6, 10, "p")
    fill(g, 7, 7, 9, 12, "p")
    fill(g, 9, 12, 11, 14, "l")
    return g, outline(g)


def icon_triangle_right():
    g = grid()
    for i, y in enumerate(range(4, 12)):
        fill(g, 4, y, 4 + min(i, 4), y, "p")
    fill(g, 5, 6, 7, 9, "P")
    return g, outline(g)


def icon_stop():
    g = grid()
    fill(g, 4, 4, 11, 11, "p")
    fill(g, 5, 5, 10, 10, "P")
    return g, outline(g)


def icon_data():
    g = grid()
    fill(g, 2, 10, 4, 13, "p")
    fill(g, 6, 6, 8, 13, "l")
    fill(g, 10, 3, 12, 13, "p")
    fill(g, 2, 14, 13, 14, "k")
    return g, outline(g)


def icon_flat_list():
    g = grid()
    for y in (3, 6, 9, 12):
        fill(g, 3, y, 4, y + 1, "p")
        fill(g, 6, y, 13, y + 1, "L")
    return g, outline(g)


def _eye_grid():
    g = grid()
    ellipse(g, 8, 8, 6, 3.5, "P")
    ellipse(g, 8, 8, 2.5, 2.5, "b")
    put(g, 7, 7, "w")
    return g


def icon_eye():
    g = _eye_grid()
    return g, outline(g)


def icon_eye_off():
    g = _eye_grid()
    outline(g)
    line(g, 3, 3, 12, 12, "k", 2)
    return g, g


def _wifi_grid():
    g = grid()
    for i, row in enumerate((
        "......pppp......",
        "....pp....pp....",
        "..pp...pp...pp..",
        ".p...pppppp...p.",
        ".....pp..pp.....",
        "....pp.pp.pp....",
        ".......pp.......",
        "......pppp......",
    )):
        for j, ch in enumerate(row):
            if ch != ".":
                put(g, j, i + 2, "p")
    put(g, 7, 12, "p")
    put(g, 8, 12, "p")
    return g


def icon_wifi():
    g = _wifi_grid()
    return g, outline(g)


def icon_wifi_off():
    g = _wifi_grid()
    outline(g)
    line(g, 3, 3, 12, 12, "k", 2)
    return g, g


def icon_mic():
    g = grid()
    fill(g, 6, 1, 9, 9, "p")
    fill(g, 4, 5, 5, 10, "l")
    fill(g, 10, 5, 11, 10, "l")
    fill(g, 5, 10, 10, 11, "l")
    fill(g, 7, 11, 8, 13, "l")
    fill(g, 4, 13, 11, 14, "l")
    fill(g, 7, 4, 8, 8, "P")
    return g, outline(g)


def icon_shield():
    g = grid()
    for i, width in enumerate((8, 10, 12, 12, 12, 12, 10, 8, 6, 4, 2)):
        x0 = 8 - width // 2
        fill(g, x0, i + 1, x0 + width - 1, i + 1, "L")
    diamond(g, 7, 6, 1, "y")
    return g, outline(g)


def icon_keyboard():
    g = grid()
    fill(g, 1, 4, 14, 10, "L")
    fill(g, 2, 5, 13, 6, "P")
    fill(g, 2, 8, 13, 9, "P")
    for x in (3, 6, 9, 12):
        fill(g, x, 8, x + 1, 9, "w")
    fill(g, 5, 8, 10, 9, "p")
    return g, outline(g)


def icon_window():
    g = grid()
    fill(g, 1, 2, 14, 13, "L")
    fill(g, 1, 2, 14, 4, "p")
    fill(g, 4, 6, 11, 11, "w")
    diamond(g, 7, 8, 1, "y")
    put(g, 2, 3, "w")
    put(g, 4, 3, "w")
    put(g, 6, 3, "w")
    return g, outline(g)


def icon_screenshot():
    g = grid()
    line(g, 2, 2, 5, 2, "p", 2)
    line(g, 2, 2, 2, 4, "p", 2)
    line(g, 14, 2, 11, 2, "p", 2)
    line(g, 14, 2, 14, 4, "p", 2)
    line(g, 2, 13, 5, 13, "p", 2)
    line(g, 2, 13, 2, 11, "p", 2)
    line(g, 14, 13, 11, 13, "p", 2)
    line(g, 14, 13, 14, 11, "p", 2)
    diamond(g, 7, 7, 2, "y")
    return g, outline(g)


def icon_quote():
    g = grid()
    for x in (3, 9):
        fill(g, x, 4, x + 3, 9, "p")
        fill(g, x + 1, 3, x + 2, 4, "p")
        fill(g, x + 2, 2, x + 3, 3, "p")
    return g, outline(g)


def icon_paperclip():
    g = grid()
    fill(g, 2, 4, 5, 12, "L")
    fill(g, 3, 5, 4, 11, "P")
    line(g, 6, 6, 10, 10, "p", 2)
    line(g, 10, 10, 14, 6, "p", 2)
    return g, outline(g)


ICON_BUILDERS = {
    "new-chat-outline": icon_new_chat,
    "search-outline": icon_search,
    "settings-outline": icon_settings,
    "panel-left-outline": icon_panel_left,
    "sparkle": icon_sparkle,
    "plus-outline": icon_plus,
    "ellipsis-outline": icon_ellipsis,
    "check-outline": icon_check,
    "chevron-down-outline": icon_chevron_down,
    "chevron-up-outline": icon_chevron_up,
    "chevron-right-outline": icon_chevron_right,
    "chevron-left-outline": icon_chevron_left,
    "close-outline": icon_close,
    "like-outline": icon_like_outline,
    "like-fill": icon_like_fill,
    "trash-outline": icon_trash,
    "folder-close": icon_folder,
    "folder-open": icon_folder_open,
    "folder-open-outline": icon_folder_open,
    "terminal-outline": icon_terminal,
    "edit-outline": icon_edit,
    "think-outline": icon_think,
    "light-outline": icon_light,
    "dark-outline": icon_dark,
    "followsystem-outline": icon_followsystem,
    "personalization-outline": icon_personalization,
    "goal-outline": icon_goal,
    "clock-outline": icon_clock,
    "deliver-doc": icon_deliver_doc,
    "plugin-pinwheel-outline": icon_pinwheel,
    "skill-outline": icon_skill,
    "user-outline": icon_user,
    "code-outline": icon_code,
    "archive-outline": icon_archive,
    "warning-outline": icon_warning,
    "warning-triangle-outline": icon_warning,
    "dislike-outline": icon_dislike_outline,
    "dislike-fill": icon_dislike_fill,
    "copy-outline": icon_copy,
    "refresh-outline": icon_refresh,
    "play-outline": icon_play,
    "pause-outline": icon_pause,
    "download-outline": icon_download,
    "upload-outline": icon_upload,
    "question-outline": icon_question,
    "info-outline": icon_info,
    "checklist-outline": icon_checklist,
    "pin-outline": icon_pin,
    "pin-fill": icon_pin,
    "globe-outline": icon_globe,
    "branch-outline": icon_branch,
    "right-up-outline": icon_right_up,
    "database-outline": icon_database,
    "hub-outline": icon_hub,
    "paper-plane-outline": icon_paper_plane,
    "send-outline": icon_paper_plane,
    "sliders-two-outline": icon_sliders_two,
    "cursor-outline": icon_cursor,
    "triangle-right-fill": icon_triangle_right,
    "stop-fill": icon_stop,
    "close-fill": icon_close,
    "data-outline": icon_data,
    "flat-list-outline": icon_flat_list,
    "browse-outline": icon_search,
    "inspect-outline": icon_search,
    "plan-outline": icon_checklist,
    "loading-outline": icon_sparkle,
    "queue-outline": icon_ellipsis,
    "api-outline": icon_code,
    "agent-preset-outline": icon_skill,
    "context-injection-outline": icon_personalization,
    "agents-outline": icon_user,
    "unarchive-outline": icon_archive,
    "archive-off-outline": icon_archive,
    "archive-check-outline": icon_archive,
    "remote-connection-outline": icon_globe,
    "nowrap-fill": icon_flat_list,
    "wrap-fill": icon_flat_list,
    "wrap-lines-outline": icon_flat_list,
    "close-circle-fill": icon_close,
    "link-outline": icon_right_up,
    "check-circle-fill": icon_check,
    "check-circle-outline": icon_check,
    "project-add-outline": icon_folder,
    "gauge-outline": icon_clock,
    "list-pen-outline": icon_checklist,
    "chevrons-up-down-outline": icon_chevron_down,
    "drag-handle-outline": icon_ellipsis,
    "drag-dots-fill": icon_ellipsis,
    "apps-add-outline": icon_plus,
    "apps-add-compact-outline": icon_plus,
    "speaker-outline": icon_sparkle,
    "mail-unread-outline": icon_deliver_doc,
    "mail-read-outline": icon_deliver_doc,
    "save-outline": icon_download,
    "workspace-tree-outline": icon_database,
    "compact-outline": icon_flat_list,
    "compare-split-outline": icon_panel_left,
    "layers-outline": icon_database,
    "share-outline": icon_right_up,
    "enhance-outline": icon_sparkle,
    "users-outline": icon_user,
    "fullscreen-outline": icon_sparkle,
    "cordis-plugin-outline": icon_pinwheel,
    "alarm-clock-outline": icon_clock,
    "tree-corner": icon_branch,
    "files-diff-outline": icon_copy,
    "eye-outline": icon_eye,
    "eye-off-outline": icon_eye_off,
    "wifi-outline": icon_wifi,
    "wifi-off-outline": icon_wifi_off,
    "microphone-outline": icon_mic,
    "shield-outline": icon_shield,
    "keyboard-outline": icon_keyboard,
    "window-outline": icon_window,
    "screenshot-outline": icon_screenshot,
    "quote-outline": icon_quote,
    "paperclip-outline": icon_paperclip,
}


def grid_to_svg(g):
    parts = []
    by_colour = {}
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch == TRANSPARENT:
                continue
            by_colour.setdefault(ch, []).append((x, y))
    for ch, pixels in by_colour.items():
        # horizontal runs keep the markup small; crispEdges keeps it pixel-sharp
        runs = []
        pixels_set = set(pixels)
        for x, y in pixels:
            if (x - 1, y) in pixels_set:
                continue
            end = x
            while (end + 1, y) in pixels_set:
                end += 1
            runs.append(f"M{x} {y}h{end - x + 1}v1h-{end - x + 1}z")
        parts.append(f'<path fill="{PALETTE[ch]}" d="{"".join(runs)}"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">' + "".join(parts) + "</svg>"


def main():
    result = {}
    for glyph, builder in ICON_BUILDERS.items():
        g, final = builder()
        for row in final:
            assert len(row) == W, (glyph, len(row), row)
        for weight in ("regular", "medium"):
            result[f"dsw-icon-{glyph}-{weight}"] = grid_to_svg(final)

    out = Path(__file__).with_name("client.js")
    source = out.read_text(encoding="utf-8")
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    source = re.sub(
        r"const ICONS = /\* ICONS_START \*/[\s\S]*?/\* ICONS_END \*/;",
        lambda _: "const ICONS = /* ICONS_START */ " + payload + " /* ICONS_END */;",
        source,
        count=1,
    )
    out.write_text(source, encoding="utf-8")
    print(f"wrote {len(result)} icon replacements to {out}")


if __name__ == "__main__":
    if "--show" in __import__("sys").argv:
        for name, builder in ICON_BUILDERS.items():
            g, final = builder()
            show(name, final)
    else:
        main()
