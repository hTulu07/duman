#!/usr/bin/env python3
"""Builds the Duman-Cursors Xcursor theme (option B): black shapes with a thin white outline, a red dot on the
arrow tip, red animated dots for busy.

Each shape is a 32x32 SVG rendered with QtSvg at 24/32/48/64 px and written straight to the Xcursor format
(no xcursorgen needed). Names not covered here fall back to breeze_cursors through Inherits."""
import math, os, shutil, struct, sys

from PyQt6.QtCore import QByteArray, QRectF, Qt
from PyQt6.QtGui import QGuiApplication, QImage, QPainter
from PyQt6.QtSvg import QSvgRenderer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Duman-Cursors")
SIZES = (24, 32, 48, 64)
RED = "#d71921"
O = 'stroke="#fff" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"'
INK = "#111"
ARROW = (f'<path d="M6 3 L6 25 L12 19 L16 28 L19 26.5 L15 17.9 L23.5 17.5 Z" fill="{INK}" {O}/>'
         f'<circle cx="6.4" cy="3.6" r="1.7" fill="{RED}"/>')


def lines(d):           # white line with a black outline underneath
    return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>')


def spinner(cx, cy, r, dot, frame, frames=12):
    out = []
    for i in range(8):
        a = 2 * math.pi * i / 8 - math.pi / 2
        alpha = ((i - frame * 8 / frames) % 8) / 8
        out.append(f'<circle cx="{cx + r * math.cos(a):.2f}" cy="{cy + r * math.sin(a):.2f}" r="{dot}" '
                   f'fill="{RED}" opacity="{0.2 + 0.8 * alpha:.2f}"/>')
    return "".join(out)


SHAPES = {   # name: (svg body or callable(frame), hotspot in 32-px units, frames)
    "default": (ARROW, (6, 3), 1),
    "pointer": ('<path d="M12 14V6a2 2 0 0 1 4 0v7l1-1a2 2 0 0 1 3 1l1-.5a2 2 0 0 1 3 1.5v6a7 7 0 0 1-7 7h-1'
                f'a7 7 0 0 1-5.5-2.7L7 18a2 2 0 0 1 3-2.5z" fill="{INK}" {O}/>', (14, 4), 1),
    "text": (lines("M12 6h8M12 26h8M16 6v20"), (16, 16), 1),
    "ew": (lines("M5 16h22M5 16l4-4M5 16l4 4M27 16l-4-4M27 16l-4 4"), (16, 16), 1),
    "ns": (lines("M16 5v22M16 5l-4 4M16 5l4 4M16 27l-4-4M16 27l4-4"), (16, 16), 1),
    "nwse": (lines("M8 8l16 16M8 8v6M8 8h6M24 24v-6M24 24h-6"), (16, 16), 1),
    "nesw": (lines("M24 8L8 24M24 8v6M24 8h-6M8 24v-6M8 24h6"), (16, 16), 1),
    "move": (lines("M16 4v24M4 16h24M16 4l-3 3M16 4l3 3M16 28l-3-3M16 28l3-3M4 16l3-3M4 16l3 3M28 16l-3-3M28 16l-3 3"),
             (16, 16), 1),
    "crosshair": (lines("M16 4v9M16 19v9M4 16h9M19 16h9") + f'<circle cx="16" cy="16" r="1.6" fill="{RED}"/>', (16, 16), 1),
    "not-allowed": (f'<circle cx="16" cy="16" r="10" fill="none" stroke="#fff" stroke-width="5"/>'
                    f'<circle cx="16" cy="16" r="10" fill="none" stroke="{RED}" stroke-width="2.6"/>'
                    f'<path d="M9 9l14 14" stroke="#fff" stroke-width="5"/><path d="M9 9l14 14" stroke="{RED}" stroke-width="2.6"/>',
                    (16, 16), 1),
    "help": (ARROW + f'<circle cx="25" cy="25" r="5.5" fill="{INK}" {O}/>'
             '<path d="M23.3 23.6a1.8 1.8 0 1 1 2.4 1.7c-.5.2-.7.5-.7 1" fill="none" stroke="#fff" stroke-width="1.2" '
             'stroke-linecap="round"/><circle cx="25" cy="28" r=".7" fill="#fff"/>', (6, 3), 1),
    "wait": (lambda f: spinner(16, 16, 9, 2.4, f), (16, 16), 12),
    "progress": (lambda f: ARROW + spinner(25, 25, 4.6, 1.5, f), (6, 3), 12),
}

ALIASES = {
    "default": ["left_ptr", "arrow", "top_left_arrow", "context-menu", "copy", "alias", "dnd-none", "dnd-copy", "dnd-link"],
    "pointer": ["hand1", "hand2", "pointing_hand", "grab", "grabbing", "openhand", "closedhand", "dnd-move", "e29285e634086352946a0e7090d73106"],
    "text": ["xterm", "ibeam", "vertical-text"],
    "ew": ["ew-resize", "col-resize", "sb_h_double_arrow", "size_hor", "e-resize", "w-resize", "h_double_arrow", "split_h", "left_side", "right_side"],
    "ns": ["ns-resize", "row-resize", "sb_v_double_arrow", "size_ver", "n-resize", "s-resize", "v_double_arrow", "split_v", "top_side", "bottom_side"],
    "nwse": ["nwse-resize", "size_fdiag", "nw-resize", "se-resize", "bd_double_arrow", "top_left_corner", "bottom_right_corner"],
    "nesw": ["nesw-resize", "size_bdiag", "ne-resize", "sw-resize", "fd_double_arrow", "top_right_corner", "bottom_left_corner"],
    "move": ["all-scroll", "fleur", "size_all"],
    "crosshair": ["cross", "tcross", "cell", "plus"],
    "not-allowed": ["forbidden", "no-drop", "circle", "crossed_circle"],
    "help": ["question_arrow", "whats_this", "left_ptr_help"],
    "wait": ["watch"],
    "progress": ["left_ptr_watch", "half-busy"],
}


def render(body, px):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{body}</svg>'
    img = QImage(px, px, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, px, px))
    p.end()
    return img


def xcursor(images):
    """images: list of (nominal_size, QImage, xhot, yhot, delay_ms) -> Xcursor file bytes."""
    head = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(images))
    toc, chunks, pos = b"", b"", 16 + 12 * len(images)
    for size, img, xh, yh, delay in images:
        w, h = img.width(), img.height()
        ptr = img.constBits()
        ptr.setsize(img.sizeInBytes())
        pixels = bytes(ptr)                         # ARGB32 premultiplied, little-endian = what Xcursor wants
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, size, 1, w, h, xh, yh, delay) + pixels
        toc += struct.pack("<III", 0xFFFD0002, size, pos)
        chunks += chunk
        pos += len(chunk)
    return head + toc + chunks


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, "cursors"))
    for name, (body, (hx, hy), frames) in SHAPES.items():
        imgs = []
        for px in SIZES:
            s = px / 32
            for f in range(frames):
                b = body(f) if callable(body) else body
                imgs.append((px, render(b, px), round(hx * s), round(hy * s), 70 if frames > 1 else 0))
        with open(os.path.join(OUT, "cursors", name), "wb") as fh:
            fh.write(xcursor(imgs))
        for alias in ALIASES.get(name, []):
            if alias != name:
                os.symlink(name, os.path.join(OUT, "cursors", alias))
    with open(os.path.join(OUT, "index.theme"), "w") as fh:
        fh.write("[Icon Theme]\nName=Duman-Cursors\nComment=Duman: black cursors with a white outline and a red tip\n"
                 "Inherits=breeze_cursors\n")
    return OUT


if __name__ == "__main__":
    app = QGuiApplication(sys.argv[:1] + ["-platform", "offscreen"])
    print(build(), len(os.listdir(os.path.join(OUT, "cursors"))), "cursor files")
