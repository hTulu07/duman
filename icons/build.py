#!/usr/bin/env python3
"""Builds the Duman icon theme: Papirus-Dark with amber folders.

Only folder-* / user-* names whose Papirus icon resolves to a "-blue" folder are shipped, recolored with the
Duman accent. Everything else comes from Papirus-Dark through Inherits, so no other icon names can be hijacked."""
import os, re, shutil, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "theme"))
from palette import P

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser("~/.local/share/icons/Papirus-Dark")
OUT = os.path.join(HERE, "Duman")
RECOLOR = {"#5294e2": P["accent"], "#4877b1": P["accent_dark"], "#1d344f": P["accent_deep"]}
NAME_OK = re.compile(r"^(folder|user)-.*\.svg$|^folder\.svg$")


def recolor(svg):
    for a, b in RECOLOR.items():
        svg = re.sub(a, b, svg, flags=re.I)
    return svg


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    dirs = []
    for size in sorted(os.listdir(SRC)):
        places = os.path.join(SRC, size, "places")
        if "@" in size or not os.path.isdir(places):
            continue
        made = 0
        for name in os.listdir(places):
            path = os.path.join(places, name)
            if not NAME_OK.match(name) or not os.path.islink(path):
                continue
            target = os.path.realpath(path)
            if "-blue" not in os.path.basename(target):
                continue
            os.makedirs(os.path.join(OUT, size, "places"), exist_ok=True)
            with open(target) as f:
                svg = recolor(f.read())
            with open(os.path.join(OUT, size, "places", name), "w") as f:
                f.write(svg)
            made += 1
        if made:
            dirs.append(size)
    entries = []
    for size in dirs:
        n = int(size.split("x")[0])
        entries.append(f"[{size}/places]\nContext=Places\nSize={n}\nType=Fixed\n")
        entries.append(f"[{size}@2x/places]\nContext=Places\nSize={n}\nScale=2\nType=Fixed\n")
        os.symlink(size, os.path.join(OUT, f"{size}@2x"))
    # shadow Papirus' own symbolic folder icons: KDE strips "-symbolic" inside a theme before trying parents,
    # so without exact copies here folder-open-symbolic would resolve to our colored folder-open.
    sym = os.path.join(OUT, "symbolic")
    os.makedirs(sym)
    for root, _, files in os.walk(os.path.join(SRC, "16x16", "symbolic"), followlinks=True):
        for name in files:
            if name.endswith("-symbolic.svg") and NAME_OK.match(name) and not os.path.exists(os.path.join(sym, name)):
                os.symlink(os.path.realpath(os.path.join(root, name)), os.path.join(sym, name))
    entries.append("[symbolic]\nContext=Places\nSize=16\nMinSize=8\nMaxSize=512\nType=Scalable\n")
    names = ",".join(f"{d}/places,{d}@2x/places" for d in dirs) + ",symbolic"
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("[Icon Theme]\nName=Duman\nComment=Papirus-Dark with Duman amber folders\n"
                "Inherits=Papirus-Dark,breeze-dark,hicolor\nExample=folder\n"
                f"Directories={names}\n\n" + "\n".join(entries))
    count = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"{count} files in {OUT}")


if __name__ == "__main__":
    main()
