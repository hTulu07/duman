#!/usr/bin/env python3
"""Generates the Duman Aurorae window decoration and the Duman Plasma theme from palette.py.

Frame: Gece-Classic's frame geometry (shadow + 1 px border) recolored. Buttons: drawn here — a plain glyph,
hover shows a 6 px rounded square (raised; close turns red)."""
import json, os, re, shutil, sys
from palette import P, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
GECE = os.path.expanduser("~/Projects/gece-dotfiles/share/aurorae/themes/Gece-Classic")
AUR = os.path.join(ROOT, "share", "aurorae", "themes", "Duman")
DTH = os.path.join(ROOT, "share", "desktoptheme", "Duman")

FRAME_MAP = {"#263142": P["line2"], "#1c2430": P["line"], "#141a24": P["bg"],
             "#0f141c": P["bg"], "#0a0e13": P["line"]}

GLYPHS = {
    "close": '<path d="M7.5 7.5 L14.5 14.5 M14.5 7.5 L7.5 14.5" stroke="{c}" stroke-width="1.5" stroke-linecap="round" fill="none"/>',
    "maximize": '<rect x="7" y="7" width="8" height="8" rx="1.5" stroke="{c}" stroke-width="1.4" fill="none"/>',
    "restore": '<path d="M9.5 6.5 H14 a1.5 1.5 0 0 1 1.5 1.5 V12.5" stroke="{c}" stroke-width="1.3" fill="none"/>'
               '<rect x="6.5" y="9" width="6.5" height="6.5" rx="1.5" stroke="{c}" stroke-width="1.4" fill="none"/>',
    "minimize": '<path d="M7 14.5 H15" stroke="{c}" stroke-width="1.5" stroke-linecap="round" fill="none"/>',
    "alldesktops": '<circle cx="11" cy="11" r="2.6" fill="{c}"/>',
    "keepabove": '<path d="M7 13 L11 9 L15 13" stroke="{c}" stroke-width="1.5" stroke-linecap="round" fill="none"/>',
    "keepbelow": '<path d="M7 9 L11 13 L15 9" stroke="{c}" stroke-width="1.5" stroke-linecap="round" fill="none"/>',
}
# state -> (background or None, glyph color); close overrides hover/pressed
STATES = [("active", None, P["dim"]), ("hover", P["raised"], P["accent"]), ("pressed", P["line2"], P["accent"]),
          ("deactivated", None, P["muted"]), ("inactive", None, P["muted"]),
          ("hover-inactive", P["raised"], P["accent"]), ("pressed-inactive", P["line2"], P["accent"]),
          ("deactivated-inactive", None, P["line2"])]
CLOSE_HOT = {"hover": (P["red"], P["text"]), "pressed": ("#a84d37", P["text"]),
             "hover-inactive": (P["red"], P["text"]), "pressed-inactive": ("#a84d37", P["text"])}


def button_svg(kind):
    parts = []
    for i, (state, bg, fg) in enumerate(STATES):
        if kind == "close" and state in CLOSE_HOT:
            bg, fg = CLOSE_HOT[state]
        box = f'<rect x="0" y="0" width="22" height="22" rx="6" fill="{bg}"/>' if bg else \
              '<rect x="0" y="0" width="22" height="22" fill="none"/>'
        parts.append(f'<g id="{state}-center" transform="translate({i * 28},0)">{box}{GLYPHS[kind].format(c=fg)}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(STATES) * 28}" height="22">' + "".join(parts) + "</svg>"


RC = f"""[General]
ActiveTextColor={P['text']}
InactiveTextColor={P['muted']}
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
    meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}], "Description": "Warm graphite decoration with quiet buttons",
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
