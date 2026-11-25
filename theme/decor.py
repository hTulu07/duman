#!/usr/bin/env python3
"""Generates the Duman Aurorae window decoration and the Duman Plasma theme from palette.py.

Frame: Gece-Classic's frame (shadow + 1 px border) recoloured, square corners. Buttons: minimize and
maximize are short bars, close is a red dot."""
import json, os, re, shutil, sys
from palette import P, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
GECE = os.path.expanduser("~/Projects/gece-dotfiles/share/aurorae/themes/Gece-Classic")
AUR = os.path.join(ROOT, "share", "aurorae", "themes", "Duman")
DTH = os.path.join(ROOT, "share", "desktoptheme", "Duman")

FRAME_MAP = {"#263142": P["line2"], "#1c2430": P["line"], "#141a24": P["window"],
             "#0f141c": P["window"], "#0a0e13": P["accent"]}   # last: active title underline = red

BAR = '<rect x="4" y="10" width="14" height="2" rx="1" fill="{c}"/>'
GLYPHS = {
    "close": '<circle cx="11" cy="11" r="{r}" fill="{c}"/>',
    "maximize": BAR, "restore": BAR, "minimize": BAR,
    "alldesktops": '<circle cx="11" cy="11" r="2.6" fill="{c}"/>',
    "keepabove": '<path d="M7 13 L11 9 L15 13" stroke="{c}" stroke-width="1.5" stroke-linecap="round" fill="none"/>',
    "keepbelow": '<path d="M7 9 L11 13 L15 9" stroke="{c}" stroke-width="1.5" stroke-linecap="round" fill="none"/>',
}
# state -> (hover circle or None, glyph colour)
STATES = [("active", None, P["text"]), ("hover", P["raised"], P["text"]), ("pressed", P["line2"], P["text"]),
          ("deactivated", None, P["muted"]), ("inactive", None, P["muted"]),
          ("hover-inactive", P["raised"], P["text"]), ("pressed-inactive", P["line2"], P["text"]),
          ("deactivated-inactive", None, P["line2"])]
# close: (radius, colour) — always the red dot, a bit bigger on hover; grey when the window is inactive
CLOSE = {"active": (6, P["accent"]), "hover": (7, "#ff3b45"), "pressed": (6, P["accent_dark"]),
         "deactivated": (6, P["muted"]), "inactive": (6, P["muted"]), "hover-inactive": (7, P["accent"]),
         "pressed-inactive": (6, P["accent_dark"]), "deactivated-inactive": (6, P["line2"])}


def button_svg(kind):
    parts = []
    for i, (state, bg, fg) in enumerate(STATES):
        box = '<rect x="0" y="0" width="22" height="22" fill="none"/>'
        if kind == "close":
            r, c = CLOSE[state]
            glyph = GLYPHS["close"].format(r=r, c=c)
        else:
            if bg:
                box += f'<rect x="0" y="0" width="22" height="22" rx="11" fill="{bg}"/>'
            glyph = GLYPHS[kind].format(c=fg)
        parts.append(f'<g id="{state}-center" transform="translate({i * 28},0)">{box}{glyph}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(STATES) * 28}" height="22">' + "".join(parts) + "</svg>"


RC = f"""[General]
ActiveTextColor={P['text']}
InactiveTextColor={P['dim']}
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=120
Shadow=false

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=1
TitleEdgeBottom=0
TitleEdgeLeft=8
TitleEdgeRight=6
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=6
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight=30
ButtonWidth=22
ButtonHeight=22
ButtonSpacing=4
ButtonMarginTop=4
ExplicitButtonSpacer=8
PaddingTop=14
PaddingBottom=14
PaddingLeft=14
PaddingRight=14
"""


def aurorae():
    shutil.rmtree(AUR, ignore_errors=True)
    os.makedirs(AUR)
    svg = open(os.path.join(GECE, "decoration.svg")).read()
    for a, b in FRAME_MAP.items():
        svg = re.sub(a, b, svg, flags=re.I)
    open(os.path.join(AUR, "decoration.svg"), "w").write(svg)
    for kind in GLYPHS:
        open(os.path.join(AUR, f"{kind}.svg"), "w").write(button_svg(kind))
    open(os.path.join(AUR, "Dumanrc"), "w").write(RC)
    meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}], "Description": "Near-black frame, red close dot",
                        "Id": "Duman", "License": "MIT", "Name": "Duman", "Version": "1.0"},
            "X-Plasma-API-Minimum-Version": "6.0"}
    json.dump(meta, open(os.path.join(AUR, "metadata.json"), "w"), indent=4, ensure_ascii=False)
    open(os.path.join(AUR, "metadata.desktop"), "w").write(
        "[Desktop Entry]\nName=Duman\nX-KDE-PluginInfo-Name=Duman\nX-KDE-ServiceTypes=KWin/Decoration\n"
        "X-Plasma-API=javascript\nX-Plasma-MainScript=decoration.svg\n")


def desktoptheme():
    """Breeze SVGs (inherited from 'default') painted with the Duman colors."""
    shutil.rmtree(DTH, ignore_errors=True)
    os.makedirs(DTH)
    meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}], "Description": "Breeze shapes in Duman colors",
                        "Id": "Duman", "License": "MIT", "Name": "Duman", "Version": "1.0"},
            "X-Plasma-API-Minimum-Version": "6.0", "X-Plasma-Theme": {"FallbackTheme": "default"}}
    json.dump(meta, open(os.path.join(DTH, "metadata.json"), "w"), indent=4, ensure_ascii=False)
    shutil.copy(os.path.join(ROOT, "build", "Duman.colors"), os.path.join(DTH, "colors"))
    open(os.path.join(DTH, "plasmarc"), "w").write("[ContrastEffect]\nenabled=true\ncontrast=0.3\nintensity=1.4\nsaturation=1.2\n\n"
                                                   "[AdaptiveTransparency]\nenabled=true\n")


if __name__ == "__main__":
    aurorae()
    desktoptheme()
    print(AUR, DTH)
