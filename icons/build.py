#!/usr/bin/env python3
"""Builds the Duman icon theme: Papirus-Dark with grey folders, white line glyphs on dark round plates for the
apps in the bar and every other installed app (Tabler outline icons, MIT, in icons/vendor/tabler).

Only folder-* / user-* names whose Papirus icon resolves to a "-blue" folder are shipped, recolored with the
Duman accent. Everything else comes from Papirus-Dark through Inherits, so no other icon names can be hijacked."""
import configparser, glob, os, re, shutil, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "theme"))
from palette import P

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser("~/.local/share/icons/Papirus-Dark")
OUT = os.path.join(HERE, "Duman")
RECOLOR = {"#5294e2": "#5a5a58", "#4877b1": "#3e3e3c", "#1d344f": "#262626"}
NAME_OK = re.compile(r"^(folder|user)-.*\.svg$|^folder\.svg$")


PLATE = "#1d1d1d"
INK = P["text"]
# 24x24 line glyphs (stroke only) for the bar apps, keyed by icon name
# hand-drawn 24x24 line glyphs for apps Tabler has no icon for
GLYPHS = {
    "claude-desktop": '<path d="M12 3.5v17M3.5 12h17M6 6l12 12M18 6L6 18"/>',
    "graphite-gemini": '<path d="M12 3c.6 4.6 4.4 8.4 9 9-4.6.6-8.4 4.4-9 9-.6-4.6-4.4-8.4-9-9 4.6-.6 8.4-4.4 9-9z"/>',
    "md.obsidian.Obsidian": '<path d="M9.5 3l6.5 3 3 8-5.5 7-6-3.5L6 10z"/><path d="M9.5 3L11 12l2.5 9"/>',
    "io.github.htulu07.Penguchat": '<path d="M20 12a8 8 0 0 1-11.6 7.1L4 20l1-4.4A8 8 0 1 1 20 12z"/><path d="M9 11h.01M15 11h.01"/>',
    "app.zen_browser.zen": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.3"/>',
}
# every other app: a Tabler outline icon (MIT, icons/vendor/tabler); unknown apps get FALLBACK
TABLER = os.path.join(HERE, "vendor", "tabler")
FALLBACK = "app-window"
APP_ICONS = {
    "org.kde.dolphin": "folder", "kitty": "terminal-2", "vscode": "brand-vscode", "org.telegram.desktop": "brand-telegram",
    "com.spotify.Client": "brand-spotify", "steam": "brand-steam",
    "accessories-calculator": "calculator", "accessories-character-map": "alphabet-latin", "akregator": "rss",
    "antigravity": "rocket", "ark": "archive", "btop": "activity", "chatgpt": "brand-openai",
    "com.brave.Browser": "world-www", "com.github.unrud.VideoDownloader": "download",
    "com.heroicgameslauncher.hgl": "device-gamepad-2", "com.stremio.Stremio": "movie", "debug-run": "bug",
    "dragonplayer": "player-play", "elisa": "music", "filelight": "chart-pie", "firefox": "brand-firefox",
    "firewall-config": "shield-lock", "gimp": "brush", "gwenview": "photo", "help-browser": "help-circle",
    "hwinfo": "cpu", "im-chooser": "keyboard", "io.github.htulu07.Pengufy": "headphones",
    "io.github.htulu07.Pengulink": "link", "io.github.htulu07.Pengunot": "notebook",
    "io.github.htulu07.Pengutune": "vinyl", "kaddressbook": "address-book", "kamoso": "camera-selfie",
    "kdeconnect": "device-mobile", "kfind": "file-search", "kleopatra": "key", "kmahjongg": "puzzle",
    "kmail": "mail", "kmenuedit": "menu-2", "kmines": "bomb", "kmouth": "speakerphone", "kolourpaint": "palette",
    "kontact": "inbox", "kontact-import-wizard": "package-import", "korganizer": "calendar-event", "kpat": "cards",
    "krdc": "screen-share", "krfb": "screen-share", "ktnef": "mail-opened", "kwalletmanager": "wallet",
    "kwrite": "pencil", "libreoffice-calc": "table", "libreoffice-draw": "vector",
    "libreoffice-impress": "presentation", "libreoffice-math": "math-function", "libreoffice-writer": "file-text",
    "nuvio": "device-tv", "nvidia-settings": "adjustments", "okular": "book-2",
    "org.fedoraproject.MediaWriter": "usb", "org.freedesktop.GnomeAbrt": "alert-triangle",
    "org.kde.kjournaldbrowser": "list-details", "org.kde.kwatchgnupg": "eye", "org.kde.kweather": "cloud",
    "org.kde.neochat": "message-2", "org.kde.qrca": "qrcode", "partitionmanager": "database", "pengucast": "cast",
    "plasmadiscover": "building-store", "preferences-desktop-emoticons": "mood-happy",
    "preferences-system": "settings", "setroubleshoot_icon": "shield-check", "sieveeditor": "filter",
    "skanpage": "scan", "spectacle": "camera", "start-here-kde-plasma": "apps",
    "steam_icon_1030300": "sword", "steam_icon_367520": "sword", "steam_icon_2379780": "cards",
    "supertuxkart": "steering-wheel", "syncthing": "arrows-exchange-2", "tools-report-bug": "bug",
    "utilities-system-monitor": "heart-rate-monitor", "utilities-terminal": "terminal",
    "zero-trust-orange": "cloud-lock",
}
DESKTOP_DIRS = ["/usr/share/applications", os.path.expanduser("~/.local/share/applications"),
                "/var/lib/flatpak/exports/share/applications",
                os.path.expanduser("~/.local/share/flatpak/exports/share/applications")]


def glyph_svg(inner):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<circle cx="32" cy="32" r="30" fill="{PLATE}"/>'
            f'<g transform="translate(14 14) scale(1.5)" fill="none" stroke="{INK}" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g></svg>')


def tabler_for(name):
    return APP_ICONS.get(name, FALLBACK)


def tabler_inner(icon):
    """Inner elements of a Tabler outline SVG; filled bits (fill="currentColor") get the glyph colour."""
    with open(os.path.join(TABLER, icon + ".svg")) as f:
        svg = f.read()
    inner = svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")]
    inner = re.sub(r'<path stroke="none" d="M0 0h24v24H0z" fill="none"\s*/>', "", inner)
    return inner.replace('fill="currentColor"', f'fill="{INK}"').strip()


def desktop_icon_names():
    names = set()
    for d in DESKTOP_DIRS:
        for f in glob.glob(os.path.join(d, "*.desktop")):
            try:
                txt = open(f, errors="ignore").read()
            except OSError:
                continue
            if re.search(r"^NoDisplay=true", txt, re.M):
                continue
            m = re.search(r"^Icon=(.+)$", txt, re.M)
            if m and "/" not in m.group(1):
                names.add(m.group(1).strip())
    return names


def build_apps():
    """One plate+glyph SVG per installed app icon name (and per bar glyph), all in scalable/apps."""
    apps = os.path.join(OUT, "scalable", "apps")
    os.makedirs(apps, exist_ok=True)
    names = desktop_icon_names() | set(GLYPHS) | set(APP_ICONS)
    for name in names:
        inner = GLYPHS[name] if name in GLYPHS else tabler_inner(tabler_for(name))
        with open(os.path.join(apps, name + ".svg"), "w") as f:
            f.write(glyph_svg(inner))
    return sorted(names)


def shadow_inherited(shipped):
    """KDE strips "-suffix" inside a theme before asking parents, so a name we ship (e.g. "steam") would hijack
    "steam-tray". Link every Papirus-Dark icon whose name extends one of ours into Duman/inherited."""
    idx = configparser.ConfigParser(interpolation=None, strict=False)
    idx.optionxform = str
    idx.read(os.path.join(SRC, "index.theme"))
    prefixes = tuple(n + "-" for n in shipped)
    dirs = {}
    for root, _, files in os.walk(SRC, followlinks=True):
        rel = os.path.relpath(root, SRC)
        if rel not in idx:
            continue
        for fn in files:
            base = os.path.splitext(fn)[0]
            if base.startswith(prefixes) and base not in shipped:
                dst = os.path.join(OUT, "inherited", rel)
                os.makedirs(dst, exist_ok=True)
                if not os.path.lexists(os.path.join(dst, fn)):
                    os.symlink(os.path.realpath(os.path.join(root, fn)), os.path.join(dst, fn))
                dirs[os.path.join("inherited", rel)] = dict(idx[rel])
    return dirs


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
    shipped = build_apps()
    entries.append("[scalable/apps]\nContext=Applications\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\n")
    inherited = shadow_inherited(set(shipped))
    for d, kv in sorted(inherited.items()):
        entries.append(f"[{d}]\n" + "".join(f"{k}={v}\n" for k, v in kv.items()))
    names = ",".join(f"{d}/places,{d}@2x/places" for d in dirs) + ",symbolic,scalable/apps"
    names += "".join("," + d for d in sorted(inherited))
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("[Icon Theme]\nName=Duman\nComment=Papirus-Dark with grey folders and line-glyph app icons on round plates\n"
                "Inherits=Papirus-Dark,breeze-dark,hicolor\nExample=folder\n"
                f"Directories={names}\n\n" + "\n".join(entries))
    count = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"{count} files in {OUT}")


if __name__ == "__main__":
    main()
