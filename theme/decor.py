#!/usr/bin/env python3
"""Generates the Duman Aurorae window decoration and the Duman Plasma theme from palette.py.

Frame: Gece-Classic's frame (shadow + 1 px border) recoloured, top corners rounded. Buttons: minimize and
maximize are short bars, close is a red dot."""
import json, os, re, shutil, sys
from palette import P, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
GECE = os.path.expanduser("~/Projects/gece-dotfiles/share/aurorae/themes/Gece-Classic")
AUR = os.path.join(ROOT, "share", "aurorae", "themes", "Duman")
DTH = os.path.join(ROOT, "share", "desktoptheme", "Duman")

FRAME_MAP = {"#263142": P["line2"], "#1c2430": P["line"], "#141a24": P["window"],
             "#0f141c": P["window"], "#0a0e13": P["line"]}
RADIUS = 10     # top corners; the client area below the title stays square (Aurorae cannot clip it)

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


def _shadow_stops(alpha, start):
    mid = start + 0.45 * (1 - start)
    return (f'<stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="{start:.4f}" stop-color="#000" stop-opacity="{alpha}"/>'
            f'<stop offset="{mid:.4f}" stop-color="#000" stop-opacity="{alpha * 0.35:.3f}"/><stop offset="1" stop-color="#000" stop-opacity="0"/>')


def corner(gid, x, right, border, fill, line, alpha):
    """Rounded top corner piece: 14 px shadow + RADIUS, 45 px tall (14 shadow + 31 title)."""
    P_, R, H = 14, RADIUS, 45
    W = P_ + R
    st = _shadow_stops(alpha, R / W)
    lin = (f'<stop offset="0" stop-color="#000" stop-opacity="{alpha}"/><stop offset="0.45" stop-color="#000" stop-opacity="{alpha * 0.35:.3f}"/>'
           '<stop offset="1" stop-color="#000" stop-opacity="0"/>')
    if not right:
        cx, sx1, sx2, strip = W, P_, 0, f'<rect x="0" y="{W}" width="{P_}" height="{H - W}" fill="url(#{gid}-s)"/>'
        shape = f'M{P_},{H} L{P_},{W} A{R},{R} 0 0 1 {W},{P_} L{W},{H} Z'
        edge = f'M{P_ + .5},{H} L{P_ + .5},{W} A{R - .5},{R - .5} 0 0 1 {W},{P_ + .5}'
        sep = f'<rect x="{P_ + 1}" y="{H - 1}" width="{R - 1}" height="1" fill="{line}"/>'
    else:
        cx, sx1, sx2, strip = 0, R, W, f'<rect x="{R}" y="{W}" width="{P_}" height="{H - W}" fill="url(#{gid}-s)"/>'
        shape = f'M{R},{H} L{R},{W} A{R},{R} 0 0 0 0,{P_} L0,{H} Z'
        edge = f'M{R - .5},{H} L{R - .5},{W} A{R - .5},{R - .5} 0 0 0 0,{P_ + .5}'
        sep = f'<rect x="0" y="{H - 1}" width="{R - 1}" height="1" fill="{line}"/>'
    defs = (f'<radialGradient id="{gid}-c" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{W}" r="{W}">{st}</radialGradient>'
            f'<linearGradient id="{gid}-s" gradientUnits="userSpaceOnUse" x1="{sx1}" y1="0" x2="{sx2}" y2="0">{lin}</linearGradient>')
    body = (f'<g id="{gid}" transform="translate({x},0)">'
            f'<rect x="0" y="0" width="{W}" height="{W}" fill="url(#{gid}-c)"/>{strip}'
            f'<path d="{shape}" fill="{fill}"/><path d="{edge}" stroke="{border}" stroke-width="1" fill="none"/>{sep}</g>')
    return defs, body


def round_top(svg):
    """Swap Gece's square top corners for rounded ones (active + inactive)."""
    pieces = [("decoration-topleft", False, P["line2"], .42), ("decoration-topright", True, P["line2"], .42),
              ("decoration-inactive-topleft", False, P["line"], .25), ("decoration-inactive-topright", True, P["line"], .25)]
    for gid, right, border, alpha in pieces:
        m = re.search(r'<g id="%s" transform="translate\((\d+),0\)">.*?</g>' % gid, svg)
        defs, body = corner(gid + "-r", int(m.group(1)), right, border, P["window"], P["line"], alpha)
        body = body.replace(f'<g id="{gid}-r"', f'<g id="{gid}"', 1)
        svg = svg[:m.start()] + body + svg[m.end():]
        svg = svg.replace("</defs>", defs + "</defs>", 1)
    return svg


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
    svg = round_top(svg)
    open(os.path.join(AUR, "decoration.svg"), "w").write(svg)
    for kind in GLYPHS:
        open(os.path.join(AUR, f"{kind}.svg"), "w").write(button_svg(kind))
    open(os.path.join(AUR, "Dumanrc"), "w").write(RC)
    meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}], "Description": "Near-black frame, rounded top, red close dot",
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
