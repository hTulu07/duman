#!/usr/bin/env bash
# Duman — installs and applies the Duman desktop for the current user (no root needed).
#   ./apply.sh          back up current settings, build everything, apply the look and the layout
#   ./apply.sh --no-layout   same, but keep the current panels and desktop widgets
# Root parts (boot splash, boot menu, login screen):  pkexec bash system/install.sh
# Undo:  ./restore.sh
set -euo pipefail
cd "$(dirname "$0")"
REPO="$PWD"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$HOME/.config-backup-preduman-$STAMP"
ZEN_GLOB="$HOME/.var/app/app.zen_browser.zen/.zen"
FF_CHROME="$HOME/.config/mozilla/firefox/84v5b63s.default-release/chrome"
evalscript() { qdbus-qt6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat "$1")"; }

# ── 1. backup ────────────────────────────────────────────────────────────────
echo "Backup → $BACKUP"
mkdir -p "$BACKUP"
for f in kdeglobals kwinrc plasma-org.kde.plasma.desktop-appletsrc plasmashellrc plasmarc kscreenlockerrc ksplashrc \
         gtk-3.0 gtk-4.0 kitty/kitty.conf kitty/mac-theme.conf starship.toml fastfetch/config.jsonc \
         plasma-workspace/env; do
    [[ -e "$HOME/.config/$f" || -L "$HOME/.config/$f" ]] || continue
    mkdir -p "$BACKUP/config/$(dirname "$f")"
    cp -a "$HOME/.config/$f" "$BACKUP/config/$f"
done
cp -a "$HOME/.zshrc" "$BACKUP/zshrc"
for prof in "$ZEN_GLOB"/*.Default*/; do
    [[ -d "$prof" ]] || continue
    n="$(basename "$prof")"; mkdir -p "$BACKUP/zen/$n"
    cp -a "$prof/user.js" "$BACKUP/zen/$n/" 2>/dev/null || true
    [[ -d "$prof/chrome" ]] && cp -a "$prof/chrome" "$BACKUP/zen/$n/"
done
[[ -d "$FF_CHROME" ]] && cp -a "$FF_CHROME" "$BACKUP/firefox-chrome"
source lib/backup-path.sh
record_backup "$BACKUP"   # keeps the first (pre-Duman) backup if one exists

# ── 2. build ─────────────────────────────────────────────────────────────────
echo "Building theme files"
python3 theme/generate.py
[[ -f "$HOME/Pictures/Wallpapers/duman.png" ]] || python3 wallpaper/make.py
python3 icons/build.py
QT_QPA_PLATFORM=offscreen python3 cursors/build.py >/dev/null
python3 theme/decor.py
python3 terminal/build.py
python3 widgets/build.py
python3 plasmoids/sync-common.py >/dev/null
bash fonts/install-fonts.sh

# ── 3. links ─────────────────────────────────────────────────────────────────
mkdir -p ~/.local/share/{color-schemes,aurorae/themes,plasma/desktoptheme,plasma/plasmoids,icons}
cp build/Duman.colors ~/.local/share/color-schemes/Duman.colors
ln -sfn "$REPO/share/aurorae/themes/Duman" ~/.local/share/aurorae/themes/Duman
ln -sfn "$REPO/share/desktoptheme/Duman" ~/.local/share/plasma/desktoptheme/Duman
ln -sfn "$REPO/icons/Duman" ~/.local/share/icons/Duman
for p in "$REPO"/plasmoids/org.duman.*; do ln -sfn "$p" ~/.local/share/plasma/plasmoids/"$(basename "$p")"; done

# ── 4. look ──────────────────────────────────────────────────────────────────
echo "Applying the look"
plasma-apply-colorscheme Duman >/dev/null || true
plasma-apply-desktoptheme Duman >/dev/null || true
/usr/libexec/plasma-changeicons Duman 2>/dev/null || true
# cursors: KDE only lists cursor themes from ~/.icons and /usr/share/icons
mkdir -p ~/.icons && ln -sfn "$REPO/cursors/Duman-Cursors" ~/.icons/Duman-Cursors
plasma-apply-cursortheme Duman-Cursors >/dev/null 2>&1 || true
kw() { kwriteconfig6 --file "$1" --group "$2" --key "$3" "$4"; }
kw kwinrc org.kde.kdecoration2 library org.kde.kwin.aurorae
kw kwinrc org.kde.kdecoration2 theme __aurorae__svg__Duman
kw kwinrc org.kde.kdecoration2 ButtonsOnLeft ""
kw kwinrc org.kde.kdecoration2 ButtonsOnRight "IAX"
# Alt+Tab: Duman window switcher
mkdir -p ~/.local/share/kwin/tabbox
ln -sfn "$REPO/share/kwin/tabbox/org.duman.switcher" ~/.local/share/kwin/tabbox/org.duman.switcher
kw kwinrc TabBox LayoutName org.duman.switcher
# inactive windows slightly dimmed (the active one has the red title underline)
kw kwinrc Plugins diminactiveEnabled true
kw kwinrc Effect-diminactive Strength 18
kw kdeglobals General font "Space Grotesk,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw kdeglobals General menuFont "Space Grotesk,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw kdeglobals General toolBarFont "Space Grotesk,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw kdeglobals General smallestReadableFont "Space Grotesk,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw kdeglobals General fixed "Space Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw kdeglobals WM activeFont "Space Grotesk,10,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
# GTK: buttons on the right, Duman icons/font, no Mac title buttons
for v in 3.0 4.0; do
    s="$HOME/.config/gtk-$v/settings.ini"
    [[ -f "$s" ]] || continue
    sed -i -e 's/^gtk-icon-theme-name=.*/gtk-icon-theme-name=Duman/' -e 's/^gtk-font-name=.*/gtk-font-name=Space Grotesk,  10/' \
           -e 's/^gtk-decoration-layout=.*/gtk-decoration-layout=icon:minimize,maximize,close/' "$s"
    grep -q '^gtk-decoration-layout=' "$s" || echo 'gtk-decoration-layout=icon:minimize,maximize,close' >> "$s"
done
printf "@import 'colors.css';\n" > ~/.config/gtk-3.0/gtk.css
printf "@import 'colors.css';\n@import 'window_decorations.css';\n" > ~/.config/gtk-4.0/gtk.css
gsettings set org.gnome.desktop.wm.preferences button-layout 'icon:minimize,maximize,close' 2>/dev/null || true
gsettings set org.gnome.desktop.interface icon-theme Duman 2>/dev/null || true
gsettings set org.gnome.desktop.interface font-name 'Space Grotesk 10' 2>/dev/null || true
# wallpaper: desktop + lock screen
plasma-apply-wallpaperimage "$HOME/Pictures/Wallpapers/duman.png" >/dev/null || true
kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "file://$HOME/Pictures/Wallpapers/duman.png"
# lock screen (user copy of the Plasma shell, rebuilt at every login) + splash
mkdir -p ~/.config/plasma-workspace/env ~/.local/share/plasma/look-and-feel
rm -f ~/.config/plasma-workspace/env/fedora-mac-lockscreen.sh
cp lockscreen/duman-lockscreen.sh ~/.config/plasma-workspace/env/duman-lockscreen.sh
python3 lockscreen/build-shell.py
ln -sfn "$REPO/share/look-and-feel/org.duman.desktop" ~/.local/share/plasma/look-and-feel/org.duman.desktop
kw ksplashrc KSplash Theme org.duman.desktop
kw ksplashrc KSplash Engine KSplashQML

# ── 5. apps ──────────────────────────────────────────────────────────────────
cat build/kitty-duman.conf terminal/kitty-extra.conf > ~/.config/kitty/duman.conf
cp terminal/kitty.conf ~/.config/kitty/kitty.conf
rm -f ~/.config/kitty/mac-theme.conf
pgrep -x kitty >/dev/null && kill -SIGUSR1 $(pgrep -x kitty) 2>/dev/null || true   # live reload
cat > ~/.zshrc <<EOF
# Duman: the Gece shell from the dotfiles repo, then Duman colours on top.  Undo: ~/Projects/duman/restore.sh
source ~/Projects/gece-dotfiles/home/.zshrc
[[ -r $REPO/terminal/duman.zsh ]] && source $REPO/terminal/duman.zsh

# Added by Antigravity CLI installer
export PATH="\$HOME/.local/bin:\$PATH"
EOF
ln -sfn "$REPO/terminal/starship.toml" ~/.config/starship.toml
ln -sfn "$REPO/terminal/fastfetch.jsonc" ~/.config/fastfetch/config.jsonc
for prof in "$ZEN_GLOB"/*.Default*/; do
    [[ -d "$prof" ]] || continue
    mkdir -p "$prof/chrome"
    cp zen/user.js "$prof/user.js"
    cp zen/chrome/userChrome.css zen/chrome/userContent.css "$prof/chrome/"
done
rm -f "$FF_CHROME/userChrome.css"   # Mac traffic lights in Firefox

qdbus-qt6 org.kde.KWin /KWin reconfigure >/dev/null || true

# Glyph edge light (charging / long task finished); scripts call it over D-Bus
bash glyph/install.sh
# notification cards: hide Plasma's normal popups (the bar's control applet draws Duman cards instead)
bash notify/install.sh

# ── 6. layout ────────────────────────────────────────────────────────────────
if [[ "${1:-}" != "--no-layout" ]]; then
    echo "Arranging the strip"
    evalscript plasma/layout.js
    sleep 2
    systemctl --user reset-failed plasma-plasmashell.service 2>/dev/null || true
    systemctl --user restart plasma-plasmashell.service
    sleep 6
    echo "Placing desktop widgets"
    evalscript plasma/widgets.js
fi
echo "Duman applied. Log out and back in once for fonts and GTK apps."
echo "Boot splash, boot menu and login screen:  pkexec bash $REPO/system/install.sh"
