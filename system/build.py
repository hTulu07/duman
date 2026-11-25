#!/usr/bin/env python3
"""Builds the Duman boot/login assets (no root needed): GRUB theme, Plymouth theme, Plasma Login look.
Install them afterwards with:  pkexec bash system/install.sh"""
import os, re, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "theme"))
from palette import P, hex2rgb

MAC = os.path.expanduser("~/Projects/mac-deneme")
FONTS = os.path.expanduser("~/.local/share/fonts/Duman")
WALL = os.path.expanduser("~/Pictures/Wallpapers/duman.png")
BLUR = os.path.expanduser("~/Pictures/Wallpapers/duman-blur.jpg")


def rgba(name, a=255):
    return hex2rgb(P[name]) + (a,)


def rounded(size, radius, fill):
    s = 4  # supersample for smooth corners
    im = Image.new("RGBA", (size[0] * s, size[1] * s), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] * s - 1, size[1] * s - 1), radius * s, fill=fill)
    return im.resize(size, Image.LANCZOS)


def nine_slice(out, prefix, fill, radius=6):
    big = rounded((radius * 2 + 1, radius * 2 + 1), radius, fill)
    r = radius
    parts = {"nw": (0, 0, r, r), "n": (r, 0, r + 1, r), "ne": (r + 1, 0, 2 * r + 1, r),
             "w": (0, r, r, r + 1), "c": (r, r, r + 1, r + 1), "e": (r + 1, r, 2 * r + 1, r + 1),
             "sw": (0, r + 1, r, 2 * r + 1), "s": (r, r + 1, r + 1, 2 * r + 1), "se": (r + 1, r + 1, 2 * r + 1, 2 * r + 1)}
    for k, box in parts.items():
        big.crop(box).save(os.path.join(out, f"{prefix}_{k}.png"))


def mark(size, square):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sq = rounded((square, square), max(3, square // 4), rgba("accent"))
    im.paste(sq, ((size - square) // 2, (size - square) // 2), sq)
    return im


def grub():
    out = os.path.join(HERE, "grub", "duman")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "icons"))
    Image.open(WALL).convert("RGB").resize((1920, 1080), Image.LANCZOS).save(os.path.join(out, "background.png"))
    mark(96, 40).save(os.path.join(out, "mark.png"))
    nine_slice(out, "select", rgba("raised"))
    nine_slice(out, "terminal_box", rgba("rail"), radius=1)
    for f in os.listdir(os.path.join(MAC, "system", "grub", "fedora-mac", "icons")):
        shutil.copy(os.path.join(MAC, "system", "grub", "fedora-mac", "icons", f), os.path.join(out, "icons", f))
    for px in (16, 22):
        subprocess.run(["grub2-mkfont", "-s", str(px), "-o", os.path.join(out, f"duman-{px}.pf2"),
                        os.path.join(FONTS, "SpaceMono-Regular.ttf")], check=True, stderr=subprocess.DEVNULL)
    theme = open(os.path.join(MAC, "system", "grub", "fedora-mac", "theme.txt")).read()
    theme = theme.replace("# Fedora Mac GRUB theme: black screen, white Fedora logo, Fedora-blue rounded selection",
                          "# Duman GRUB theme: near-black PCB wallpaper, red selected entry, rounded selection")
    theme = theme.replace('desktop-color: "#000000"', f'desktop-color: "{P["bg"]}"')
    theme = theme.replace("Gece Regular 16", "Space Mono Regular 16").replace("Gece Regular 22", "Space Mono Regular 22")
    theme = theme.replace('item_color = "#8e8e93"', f'item_color = "{P["dim"]}"')
    theme = theme.replace('selected_item_color = "#ffffff"', f'selected_item_color = "{P["accent"]}"')
    theme = theme.replace('color = "#8e8e93"', f'color = "{P["dim"]}"').replace('color = "#48484a"', f'color = "{P["muted"]}"')
    open(os.path.join(out, "theme.txt"), "w").write(theme)
    return out


GLYPHS_5x7 = {
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
}
BOOT_WORD, BOOT_FRAMES, PITCH, DOT = "TULU", 36, 14, 5


def boot_frames():
    """[watermark, frame 1 .. BOOT_FRAMES]: same canvas, so the animation sits exactly on the watermark."""
    import random
    cols = len(BOOT_WORD) * 5 + (len(BOOT_WORD) - 1) * 2
    w, h = cols * PITCH, 7 * PITCH + 40
    letters = []
    for li, ch in enumerate(BOOT_WORD):
        for r, row in enumerate(GLYPHS_5x7[ch]):
            for q, bit in enumerate(row):
                if bit == "1":
                    letters.append((li * 7 * PITCH + q * PITCH + PITCH // 2, r * PITCH + PITCH // 2))
    order = letters[:]
    random.Random(7).shuffle(order)
    bar = [(w // 2 + (i - 9.5) * 12, h - 8) for i in range(20)]

    def frame(k):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        lit = set(order[:round(len(order) * k / BOOT_FRAMES)])
        for x, y in letters:
            d.ellipse((x - DOT, y - DOT, x + DOT, y + DOT), fill=rgba("text") if (x, y) in lit else (0x2a, 0x2a, 0x2a, 255))
        n = round(20 * k / BOOT_FRAMES)
        for i, (x, y) in enumerate(bar):
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=rgba("accent") if i < n else (0x2a, 0x2a, 0x2a, 255))
        return im
    return [frame(k) for k in range(BOOT_FRAMES + 1)]


def plymouth():
    out = os.path.join(HERE, "plymouth", "duman")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(MAC, "plymouth", "fedora-mac"), out)
    os.remove(os.path.join(out, "fedora-mac.plymouth"))
    # dot-matrix TULU: the watermark is every dot unlit (also what shutdown shows); animation-NNNN.png frames,
    # played by two-step in step with boot progress, light the letter dots in random order and fill a red dot row
    for f in os.listdir(out):
        if f.startswith(("animation-", "throbber-")):
            os.remove(os.path.join(out, f))
    for i, img in enumerate(boot_frames()):
        img.save(os.path.join(out, "watermark.png" if i == 0 else f"animation-{i:04d}.png"))
    conf = open(os.path.join(MAC, "plymouth", "fedora-mac", "fedora-mac.plymouth")).read()
    hx = lambda n: "0x" + P[n][1:]
    conf = conf.replace("Name=Fedora Mac", "Name=Duman")
    conf = re.sub(r"Description=.*", "Description=Near-black screen, TULU lit dot by dot as the system boots", conf)
    conf = conf.replace("Font=Inter 12", "Font=Space Grotesk 12").replace("TitleFont=Inter 24", "TitleFont=Space Grotesk 24")
    conf = conf.replace("/usr/share/plymouth/themes/fedora-mac", "/usr/share/plymouth/themes/duman")
    conf = conf.replace("BackgroundStartColor=0x000000", "BackgroundStartColor=" + hx("bg"))
    conf = conf.replace("BackgroundEndColor=0x000000", "BackgroundEndColor=" + hx("bg"))
    conf = conf.replace("ProgressBarBackgroundColor=0x383838", "ProgressBarBackgroundColor=" + hx("line2"))
    conf = conf.replace("ProgressBarForegroundColor=0xffffff", "ProgressBarForegroundColor=" + hx("accent"))
    conf = conf.replace("ProgressBarHeight=5", "ProgressBarHeight=2").replace("ProgressBarWidth=216", "ProgressBarWidth=200")
    # boot: the progress animation replaces the bar and sits on the watermark
    conf = re.sub(r"(?m)^VerticalAlignment=.*$", "VerticalAlignment=.467", conf)
    boot = conf.index("[boot-up]")
    end = conf.index("[", boot + 1)
    section = conf[boot:end].replace("UseAnimation=false", "UseAnimation=true").replace("UseProgressBar=true", "UseProgressBar=false")
    conf = conf[:boot] + section + conf[end:]
    open(os.path.join(out, "duman.plymouth"), "w").write(conf)
    return out


def plasmalogin():
    out = os.path.join(HERE, "plasmalogin")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    shutil.copy(BLUR, os.path.join(out, "login.jpg"))
    kg = open(os.path.join(ROOT, "build", "Duman.colors")).read()
    kg += ("\n[General]\nfont=Space Grotesk,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\n")
    open(os.path.join(out, "kdeglobals"), "w").write(kg)
    open(os.path.join(out, "plasmarc"), "w").write("[Theme]\nname=Duman\n")
    open(os.path.join(out, "kcminputrc"), "w").write("[Mouse]\ncursorTheme=breeze_cursors\n")
    return out


if __name__ == "__main__":
    for f in (grub, plymouth, plasmalogin):
        print(f.__name__, "→", f())
