"""Duman palette: the single source of truth for every generated file."""

P = {
    # design tokens (docs/design.md)
    "bg": "#151515",          # desktop / terminal background
    "bar": "#0e0e0e",         # bottom bar, tooltips
    "window": "#1b1b1b",      # windows, dialogs
    "raised": "#262626",      # buttons, pills
    "line": "#2b2b2a",
    "text": "#eeeeec",
    "dim": "#7d7b76",
    "light": "#e6e6e2",       # light cards
    "light_text": "#111111",
    "black": "#000000",       # black cards
    "accent": "#d71921",      # red
    "yellow": "#ffc300",
    # supporting shades
    "surface": "#1b1b1b",
    "rail": "#0e0e0e",
    "view": "#171717",
    "line2": "#333331",
    "muted": "#55534f",
    "accent_dark": "#a8121a",
    "accent_deep": "#4a0a0d",
    "red": "#ff5a5f",
    "green": "#8bd17c",
    "blue": "#6b9bff",
    "magenta": "#c78bd6",
    "cyan": "#6fd0c8",
}

SANS = "Space Grotesk"
MONO = "Space Mono"
DOT = "Doto"
RADIUS = 12
CARD_RADIUS = 28


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb(name):
    return ",".join(str(c) for c in hex2rgb(P[name]))
