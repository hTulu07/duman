#!/usr/bin/env python3
"""Duman wallpaper, option 1 "nokta ızgara": pure black, a faint dot grid over the whole screen and a big
dot-matrix ring rising from the bottom-left corner (Nothing OS style). Mockup 1280x720 at 3x. PIL only."""
import math, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "theme"))
from palette import P, hex2rgb

W, H, S = 3840, 2160, 3
BG = (4, 4, 4)
GRID = 16 * S                              # grid pitch; dots sit in the middle of each cell
GRID_DOT, GRID_COLOR = 1.4 * S, (0x22, 0x22, 0x22)
RING = (160 * S, 670 * S, 300 * S, 380 * S)   # centre x, centre y, inner radius, outer radius
RING_DOT, RING_COLOR = 2.6 * S, (0x4a, 0x4a, 0x47)   # ring = brighter, bigger dots on the same grid


def dot(d, x, y, r, fill):
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def main(out_dir=os.path.expanduser("~/Pictures/Wallpapers")):
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # one grid; dots inside the ring band are "lit" (bigger, brighter, fading at the band edges)
    cx, cy, r_in, r_out = RING
    for y in range(GRID // 2, H, GRID):
        for x in range(GRID // 2, W, GRID):
            r = math.hypot(x - cx, y - cy)
            if r_in <= r <= r_out:
                k = max(0.45, min(1.0, min(r - r_in, r_out - r) / (GRID * 1.2)))
                c = tuple(int(GRID_COLOR[i] + (RING_COLOR[i] - GRID_COLOR[i]) * k) for i in range(3))
                dot(d, x, y, GRID_DOT + (RING_DOT - GRID_DOT) * k, c)
            else:
                dot(d, x, y, GRID_DOT, GRID_COLOR)

    # one red dot on the ring, like a Glyph LED
    # the lit grid dot closest to the middle of the band at -38°
    a, rm = math.radians(-38), (r_in + r_out) / 2
    gx = round((cx + rm * math.cos(a) - GRID // 2) / GRID) * GRID + GRID // 2
    gy = round((cy + rm * math.sin(a) - GRID // 2) / GRID) * GRID + GRID // 2
    dot(d, gx, gy, RING_DOT * 1.15, hex2rgb(P["accent"]))

    # light grain, centred on zero
    noise = Image.effect_noise((W, H), 50).convert("L").point(lambda v: v * 8 // 255)
    img = ImageChops.add(img, Image.merge("RGB", (noise,) * 3), offset=-4)

    png = os.path.join(out_dir, "duman.png")
    img.save(png, optimize=True)
    blur = os.path.join(out_dir, "duman-blur.jpg")
    small = img.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10))
    small.resize((1920, 1080), Image.BICUBIC).save(blur, quality=92)
    return png, blur


if __name__ == "__main__":
    print(*main(*sys.argv[1:]))
