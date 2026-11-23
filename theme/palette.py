"""Duman palette: the single source of truth for every generated file."""

P = {
    "bg": "#1c1a17",
    "surface": "#211e1a",
    "rail": "#14120f",
    "line": "#2e2a24",
    "line2": "#33302a",
    "text": "#e8e2d6",
    "dim": "#9a9282",
    "muted": "#5a5246",
    "accent": "#e0a04a",
    # supporting shades (derived, not part of the spec table)
    "view": "#171512",
    "raised": "#2a2620",
    "accent_dark": "#b37a32",
    "accent_deep": "#4a3418",
    "red": "#d0654a",
    "green": "#9bb57a",
    "yellow": "#e3c06b",
    "blue": "#7f9fb8",
    "magenta": "#b98a9e",
    "cyan": "#86b0a5",
}

SANS = "IBM Plex Sans"
MONO = "IBM Plex Mono"
RADIUS = 6


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb(name):
    return ",".join(str(c) for c in hex2rgb(P[name]))
