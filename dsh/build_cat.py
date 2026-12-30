#!/usr/bin/env python3
"""Generate the pink pixel cat (from the user's reference) and its heart sprite.

The 28 x 31 cat silhouette is sampled from the supplied blue reference image
and repainted pink.  The cat is one static frame; the separate 11 x 9 heart is
scaled by CSS in client.js, so it grows in place instead of moving around.
Running this file rewrites CAT_SPRITE and HEART_SPRITE in client.js.
"""
from pathlib import Path
import base64
import re

CAT_ROWS = [
    ".....OOOOP..................",
    ".....OPPOP..................",
    ".....OPPOOP.................",
    ".....OPPPOP..OOOO...........",
    ".....OPPPOP.OOPPPO....OOO...",
    ".....OPPOP..OOPPPO...OPPO...",
    ".....OPPPOPOOPPPPPOOOPPPO...",
    ".....OPPPOPOOPPPPPPPPPPPO...",
    ".....OPPPOPOOPPPPPPPPPPPO...",
    ".....OPPPOOOOPPPPPPPPPPPO...",
    ".....OPPPPPPPPPPPPPPPPPPOO..",
    "....OOPPPPPPPPPPPEPPPPEPPO..",
    "....OOPPPPPPPPPPPEPPPPEPPO..",
    "...OOPPPPPPPPPPPOEPOOPEPPO..",
    "...OOPPPPPPPPPPOOOOPPPOOOO..",
    "..OOPPPPPPPPPPPPPPPPPPPPPO..",
    "..OOPPPPPPPPPPPPPPPPPPPPOO..",
    "..OPPPPPPPPPPPPPPPPPPPPPOO..",
    ".POPPPPPPPPPPPPPPPPPPPPOO...",
    ".OOPPPPPPPPPPPPPPPPPPPPOO...",
    ".OPPPPPPPPPPPPPPPPPPPPPPO...",
    ".OPPPPPPPPPPPPPPPPPPPPPPOO..",
    "OOPPPOOPPPPPPPPPPPPPPPPPPO..",
    "OPPPO..OOPPPPPPPPPPPPPPPPOO.",
    "OPPPO....OPPPPPOOOOOOOPPPPO.",
    "OPPO.....OPPPPOO......OPPPOO",
    "OPPO.....OPPPOOO.......OOPPO",
    ".OO......OPPPOO.........POO.",
    ".........OPPPOO.............",
    ".........OOOOOO.............",
    "..........OOOP..............",
]

W, H = 32, 40
CAT_X, CAT_Y = 2, 8

# Pink repaint of the reference palette: rose outline, blush fill, plum eyes.
PALETTE = {
    "O": "#d78ab5",
    "P": "#ffd6e8",
    "E": "#8f4877",
}

HEART_ROWS = [
    "..HH...HH..",
    ".HHHHHHHHH.",
    "HHHHHHHHHHH",
    "HHHHHHHHHHH",
    ".HHHHHHHHH.",
    "..HHHHHHH..",
    "...HHHHH...",
    "....HHH....",
    ".....H.....",
]
HEART_FILL = "#f27fae"


def runs_by_colour(g, palette):
    by = {}
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch != ".":
                by.setdefault(ch, set()).add((x, y))
    out = []
    for ch in sorted(by):
        pixels = by[ch]
        path = []
        for x, y in sorted(pixels, key=lambda p: (p[1], p[0])):
            if (x - 1, y) in pixels:
                continue
            end = x
            while (end + 1, y) in pixels:
                end += 1
            path.append(f"M{x} {y}h{end - x + 1}v1h-{end - x + 1}z")
        out.append(f'<path fill="{palette[ch]}" d="{"".join(path)}"/>')
    return "".join(out)


def cat_sprite():
    g = [["." for _ in range(W)] for _ in range(H)]
    for y, row in enumerate(CAT_ROWS):
        for x, ch in enumerate(row):
            if ch != ".":
                g[CAT_Y + y][CAT_X + x] = ch
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" shape-rendering="crispEdges" opacity="0.45">'
        + runs_by_colour(g, PALETTE)
        + "</svg>"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def heart_sprite():
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="11" height="9" '
        f'viewBox="0 0 11 9" shape-rendering="crispEdges">'
        + runs_by_colour([list(row) for row in HEART_ROWS], {"H": HEART_FILL})
        + "</svg>"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def main():
    path = Path(__file__).with_name("client.js")
    source = path.read_text(encoding="utf-8")
    for name, value in (
        ("CAT_SPRITE", cat_sprite()),
        ("HEART_SPRITE", heart_sprite()),
    ):
        source = re.sub(
            rf"const {name} = /\* {name}_START \*/[\s\S]*?/\* {name}_END \*/;",
            lambda _, n=name, v=value: f"const {n} = /* {n}_START */ " + repr(v).replace("'", '"') + f" /* {n}_END */;",
            source,
            count=1,
        )
    path.write_text(source, encoding="utf-8")
    print(f"wrote static cat + heart sprites into {path}")


if __name__ == "__main__":
    main()
