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


TASK_W = 60          # measured width of one task cell in the 52 px bar; corners fill all but the 6 px dot slot
TASK_DOTS = {        # state: (colour, dot radius) — a dot under the icon instead of Breeze's highlight box
    "normal": (P["dim"], 2), "hover": (P["text"], 2), "focus": (P["accent"], 3),
    "attention": (P["yellow"], 2.5), "minimized": (P["muted"], 2),
}


def tasks_svg():
    """widgets/tasks.svg: a transparent 9-slice per state whose stretched bottom middle holds one dot.
    Corners are (TASK_W - 6) / 2 wide so the 6 px middle is not stretched in a normal cell; the hint-*-margin
    elements keep the icon area large. Progress is a thin yellow line along the bottom."""
    side, mid, h_top, h_bot, n = (TASK_W - 6) // 2, 6, 2, 16, 4
    parts, x = [], 0

    def piece(gid, w, h, body=""):
        nonlocal x
        parts.append(f'<g id="{gid}" transform="translate({x},0)"><rect width="{w}" height="{h}" fill="none"/>{body}</g>')
        x += w + 4

    def frame(prefix, bottom_body):
        piece(f"{prefix}-topleft", side, h_top); piece(f"{prefix}-top", mid, h_top); piece(f"{prefix}-topright", side, h_top)
        piece(f"{prefix}-left", side, n); piece(f"{prefix}-center", mid, n); piece(f"{prefix}-right", side, n)
        piece(f"{prefix}-bottomleft", side, h_bot); piece(f"{prefix}-bottom", mid, h_bot, bottom_body)
        piece(f"{prefix}-bottomright", side, h_bot)
        for k, (w, h) in {"left": (2, 1), "right": (2, 1), "top": (1, 2), "bottom": (1, 8)}.items():
            piece(f"{prefix}-hint-{k}-margin", w, h)
        piece(f"{prefix}-hint-stretch-borders", 1, 1)

    for loc in ("", "south-"):          # the task manager asks for "south-<state>" on a bottom panel
        for state, (colour, r) in TASK_DOTS.items():
            frame(loc + state, f'<circle cx="3" cy="5" r="{r}" fill="{colour}"/>')   # ~11 px above the screen edge
        frame(loc + "progress", f'<rect x="0" y="9" width="{mid}" height="2" fill="{P["yellow"]}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x}" height="12">' + "".join(parts) + "</svg>")


def panel_svg():
    """widgets/panel-background.svg: the floating bar is one black pill (radius = half the 52 px height)
    with a 1 px light edge; hint margins keep the applets inside the rounded ends."""
    r, n = 26, 4
    fill, edge = P["black"], "#2a2a2a"
    parts, x = [], 0

    def g(gid, w, h, body):
        nonlocal x
        parts.append(f'<g id="{gid}" transform="translate({x},0)"><rect width="{w}" height="{h}" fill="none"/>{body}</g>')
        x += w + 4
    # corners: a filled quarter disc plus the edge as an open arc (no straight lines inside the pill)
    q = r - .5
    corners = {
        "topleft": (f"M{r},0 A{r},{r} 0 0 0 0,{r} L{r},{r} Z", f"M{r},.5 A{q},{q} 0 0 0 .5,{r}"),
        "topright": (f"M0,0 A{r},{r} 0 0 1 {r},{r} L0,{r} Z", f"M0,.5 A{q},{q} 0 0 1 {q},{r}"),
        "bottomleft": (f"M0,0 A{r},{r} 0 0 0 {r},{r} L{r},0 Z", f"M.5,0 A{q},{q} 0 0 0 {r},{q}"),
        "bottomright": (f"M{r},0 A{r},{r} 0 0 1 0,{r} L0,0 Z", f"M{q},0 A{q},{q} 0 0 1 0,{q}"),
    }
    for k, (fill_d, edge_d) in corners.items():
        g(k, r, r, f'<path d="{fill_d}" fill="{fill}"/><path d="{edge_d}" fill="none" stroke="{edge}" stroke-width="1"/>')
    g("top", n, r, f'<rect width="{n}" height="{r}" fill="{fill}"/><rect width="{n}" height="1" fill="{edge}"/>')
    g("bottom", n, r, f'<rect width="{n}" height="{r}" fill="{fill}"/><rect y="{r - 1}" width="{n}" height="1" fill="{edge}"/>')
    g("left", r, n, f'<rect width="{r}" height="{n}" fill="{fill}"/><rect width="1" height="{n}" fill="{edge}"/>')
    g("right", r, n, f'<rect width="{r}" height="{n}" fill="{fill}"/><rect x="{r - 1}" width="1" height="{n}" fill="{edge}"/>')
    g("center", n, n, f'<rect width="{n}" height="{n}" fill="{fill}"/>')
    for k, (w, h) in {"left": (8, 1), "right": (8, 1), "top": (1, 4), "bottom": (1, 4)}.items():
        g(f"hint-{k}-margin", w, h, "")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{x}" height="{r}">' + "".join(parts) + "</svg>"


def desktoptheme():
    """Breeze SVGs (inherited from 'default') painted with the Duman colors."""
    shutil.rmtree(DTH, ignore_errors=True)
    os.makedirs(DTH)
    meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}], "Description": "Breeze shapes in Duman colors",
                        "Id": "Duman", "License": "MIT", "Name": "Duman", "Version": "1.0"},
            "X-Plasma-API-Minimum-Version": "6.0", "X-Plasma-Theme": {"FallbackTheme": "default"}}
    json.dump(meta, open(os.path.join(DTH, "metadata.json"), "w"), indent=4, ensure_ascii=False)
    shutil.copy(os.path.join(ROOT, "build", "Duman.colors"), os.path.join(DTH, "colors"))
    os.makedirs(os.path.join(DTH, "widgets"), exist_ok=True)
    with open(os.path.join(DTH, "widgets", "tasks.svg"), "w") as f:
        f.write(tasks_svg())
    with open(os.path.join(DTH, "widgets", "panel-background.svg"), "w") as f:
        f.write(panel_svg())
    open(os.path.join(DTH, "plasmarc"), "w").write("[ContrastEffect]\nenabled=true\ncontrast=0.3\nintensity=1.4\nsaturation=1.2\n\n"
                                                   "[AdaptiveTransparency]\nenabled=true\n")


if __name__ == "__main__":
    aurorae()
    desktoptheme()
    print(AUR, DTH)
