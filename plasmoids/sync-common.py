#!/usr/bin/env python3
"""Copies the generated Theme.qml singleton into every org.duman.* plasmoid and writes its qmldir
(an implicit directory import only exposes the types listed in qmldir once one exists)."""
import glob, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
theme = os.path.join(ROOT, "build", "Theme.qml")
if not os.path.exists(theme):
    subprocess.run([sys.executable, os.path.join(ROOT, "theme", "generate.py")], check=True)
for ui in glob.glob(os.path.join(HERE, "org.duman.*", "contents", "ui")):
    shutil.copy(theme, os.path.join(ui, "Theme.qml"))
    lines = ["singleton Theme 1.0 Theme.qml"]
    for f in sorted(os.listdir(ui)):
        if f.endswith(".qml") and f not in ("Theme.qml", "main.qml"):
            lines.append(f"{f[:-4]} 1.0 {f}")
    open(os.path.join(ui, "qmldir"), "w").write("\n".join(lines) + "\n")
    print(ui)
