#!/usr/bin/env python3
"""Duman wallpaper: graphite base, faint 40 px grid, warm amber glow in the bottom-right. PIL only."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "theme"))
from palette import P, hex2rgb

W, H, SCALE = 3840, 2160, 2


def main(out_dir=os.path.expanduser("~/Pictures/Wallpapers")):
    os.makedirs(out_dir, exist_ok=True)
    bg = hex2rgb(P["bg"])
    img = Image.new("RGB", (W, H), bg)

    # warm glow: smooth radial falloff computed in float at low resolution, upscaled (no 8-bit banding)
    lw, lh = 480, 270
    glow = Image.new("F", (lw, lh), 0.0)
    px = glow.load()
    cx, cy, rx, ry = lw * .95, lh * 1.12, lw * .62, lh * .95
    for y in range(lh):
        for x in range(lw):
            t = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** .5
            v = max(0.0, 1.0 - t)
            px[x, y] = v * v * (3 - 2 * v) * 255 * 0.75
    glow = glow.resize((W, H), Image.BILINEAR).convert("L")
    warm = Image.new("RGB", (W, H), (0x48, 0x32, 0x1a))
    img = Image.composite(warm, img, glow)

    # fine noise against banding in the soft gradient
    noise = Image.effect_noise((W, H), 48).point(lambda v: v * 6 // 255)
    img = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), img, noise)

    # grid: 1 px light lines every 40 logical px, about 2.5% white
    grid = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grid)
    step = 40 * SCALE
    for x in range(0, W, step):
        gd.line((x, 0, x, H), fill=255, width=SCALE // 2 or 1)
    for y in range(0, H, step):
        gd.line((0, y, W, y), fill=255, width=SCALE // 2 or 1)
    img = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), img, grid.point(lambda v: v * 7 // 255))

    png = os.path.join(out_dir, "duman.png")
    img.save(png, optimize=True)
    blur = os.path.join(out_dir, "duman-blur.jpg")
    img.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(12)).resize((1920, 1080), Image.BICUBIC).save(blur, quality=92)
    return png, blur


if __name__ == "__main__":
    print(*main(*sys.argv[1:]))
