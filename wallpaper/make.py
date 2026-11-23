#!/usr/bin/env python3
"""Duman wallpaper: near-black "transparent phone back" — wireless-charging coil, PCB grid, screws,
small technical labels and film grain. Coordinates follow the B2 mockup (1280x720) at 3x. PIL only."""
import glob, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "theme"))
from palette import P, hex2rgb

W, H, S = 3840, 2160, 3                # S = mockup → wallpaper scale
COIL = (285 * S, 315 * S, 165 * S)     # centre x, centre y, outer radius
HOLE = 45 * S                          # hollow centre radius
GRID = 80 * S
LABEL_POS = (120 * S, 122 * S)
RING_LINE, RING_GAP = 2 * S, 5 * S


def font(size):
    for pat in ("~/.local/share/fonts/Duman/SpaceMono-Regular.ttf", "/usr/share/fonts/*/DejaVuSansMono.ttf"):
        hits = glob.glob(os.path.expanduser(pat))
        if hits:
            return ImageFont.truetype(hits[0], size)
    return ImageFont.load_default()


def main(out_dir=os.path.expanduser("~/Pictures/Wallpapers")):
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGB", (W, H), hex2rgb(P["bg"]))
    d = ImageDraw.Draw(img)

    # PCB grid: 1 px lines, ~3.5% white
    line = tuple(min(255, c + 9) for c in hex2rgb(P["bg"]))
    for x in range(0, W, GRID):
        d.line((x, 0, x, H), fill=line, width=2)
    for y in range(0, H, GRID):
        d.line((0, y, W, y), fill=line, width=2)

    # coil: concentric rings (line / gap), hollow centre
    cx, cy, r = COIL
    ring_line, ring_gap = (0x3a, 0x3a, 0x38), (0x22, 0x22, 0x21)
    rad, on = r, True
    while rad > HOLE:
        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=ring_line if on else ring_gap)
        rad -= RING_LINE if on else RING_GAP
        on = not on
    d.ellipse((cx - HOLE, cy - HOLE, cx + HOLE, cy + HOLE), fill=hex2rgb(P["bg"]))

    # trace from the coil + screws
    d.rectangle((452 * S, 300 * S, 752 * S, 300 * S + 9), fill=ring_line)
    for sx, sy in ((40, 600), (470, 600), (40, 70), (1220, 610)):
        x, y, rr = sx * S + 21, sy * S + 21, 21
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=ring_line, outline=(0x55, 0x55, 0x52), width=3)
        d.line((x - 12, y, x + 12, y), fill=(0x22, 0x22, 0x21), width=4)

    # labels
    f = font(30)
    dim = hex2rgb(P["dim"])
    for (x, y), text in (((120, 122), "WIRELESS CHARGING · 15W"), ((470, 310), "GLYPH-03"),
                         ((40, 40), "DUMAN / FEDORA 44"), ((1060, 640), "NFC · 13.56 MHZ")):
        d.text((x * S, y * S), text, font=f, fill=dim)
    # small red marker next to the glyph label
    d.ellipse((452 * S - 12, 316 * S - 12, 452 * S + 12, 316 * S + 12), fill=hex2rgb(P["accent"]))

    # film grain
    # film grain centred on zero (±7) so the base colour stays #151515 on average
    noise = Image.effect_noise((W, H), 60).convert("L").point(lambda v: v * 14 // 255)
    img = ImageChops.add(img, Image.merge("RGB", (noise,) * 3), offset=-7)

    png = os.path.join(out_dir, "duman.png")
    img.save(png, optimize=True)
    blur = os.path.join(out_dir, "duman-blur.jpg")
    small = img.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(14))
    small = Image.blend(small, Image.new("RGB", small.size, (0, 0, 0)), 0.25)
    small.resize((1920, 1080), Image.BICUBIC).save(blur, quality=92)
    return png, blur


if __name__ == "__main__":
    print(*main(*sys.argv[1:]))
