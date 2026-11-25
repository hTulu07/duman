#!/usr/bin/env bash
# Duman → back to the Mac desktop (the last desktop used before the Nothing/Duman experiments).
#   Plasma configs come from the pre-Nothing backup (~/.config-backup-prenothing-*, newest),
#   shell / terminal / browser files from apply.sh's own backup (path in ~/.config/duman-backup-path).
#   ./restore.sh --dry-run   only list what would be restored
# Root parts afterwards:  pkexec bash ~/Projects/mac-deneme/system/install.sh grub login
#                         pkexec bash ~/Projects/mac-deneme/plymouth/install.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DRY=0; [[ "${1:-}" == "--dry-run" ]] && DRY=1

MAC="${DUMAN_MAC_BACKUP:-$(ls -d "$HOME"/.config-backup-prenothing-* 2>/dev/null | sort | tail -1)}"
[[ -n "$MAC" && -d "$MAC/config" ]] || { echo "No Mac backup (~/.config-backup-prenothing-*) found — nothing restored."; exit 1; }
APPS="$(cat "$HOME/.config/duman-backup-path" 2>/dev/null || true)"
[[ -n "$APPS" && -d "$APPS" ]] || APPS=""

echo "Mac Plasma settings: $MAC"
echo "Shell/terminal/browser: ${APPS:-(no Duman apply backup, skipped)}"
( cd "$MAC/config" && find . -mindepth 1 -maxdepth 1 -printf '  %P\n' )
[[ -n "$APPS" ]] && ( cd "$APPS" && find . -mindepth 1 -maxdepth 3 \( -path ./config/plasma-workspace\* -o -name zshrc -o -path ./config/kitty\* -o -name starship.toml -o -path ./config/fastfetch\* -o -path ./zen\* -o -name firefox-chrome \) -printf '  %P\n' )
[[ $DRY -eq 1 ]] && exit 0

systemctl --user stop plasma-plasmashell.service

# 1. Plasma configs (whole files / dirs)
( cd "$MAC/config" && find . -mindepth 1 -maxdepth 1 -printf '%P\n' ) | while read -r rel; do
    rm -rf "$HOME/.config/$rel"
    cp -a "$MAC/config/$rel" "$HOME/.config/$rel"
done

# 2. shell, terminal, browser, login env scripts from the Duman apply backup
rm -f "$HOME/.config/plasma-workspace/env/duman-lockscreen.sh"
if [[ -n "$APPS" ]]; then
    [[ -d "$APPS/config/plasma-workspace/env" ]] && cp -a "$APPS/config/plasma-workspace/env/." "$HOME/.config/plasma-workspace/env/"
    for f in kitty/kitty.conf kitty/mac-theme.conf starship.toml fastfetch/config.jsonc; do
        [[ -e "$APPS/config/$f" || -L "$APPS/config/$f" ]] && { rm -f "$HOME/.config/$f"; cp -a "$APPS/config/$f" "$HOME/.config/$f"; }
    done
    rm -f "$HOME/.config/kitty/duman.conf"
    [[ -f "$APPS/zshrc" ]] && cp -a "$APPS/zshrc" "$HOME/.zshrc"
    for prof in "$APPS"/zen/*/; do
        [[ -d "$prof" ]] || continue
        n="$(basename "$prof")"; dst="$HOME/.var/app/app.zen_browser.zen/.zen/$n"
        [[ -d "$dst" ]] || continue
        [[ -f "$prof/user.js" ]] && cp -a "$prof/user.js" "$dst/user.js"
        [[ -d "$prof/chrome" ]] && { rm -rf "$dst/chrome"; cp -a "$prof/chrome" "$dst/chrome"; }
    done
    FF="$HOME/.config/mozilla/firefox/84v5b63s.default-release/chrome"
    [[ -d "$APPS/firefox-chrome" ]] && { rm -rf "$FF"; cp -a "$APPS/firefox-chrome" "$FF"; }
fi

# 3. lock screen: Mac shell copy if its env script is back, else none
if [[ -f "$HOME/.config/plasma-workspace/env/fedora-mac-lockscreen.sh" ]]; then
    python3 "$HOME/Projects/mac-deneme/lockscreen/build-shell.py" >/dev/null 2>&1 || true
else
    python3 "$HERE/lockscreen/build-shell.py" --remove >/dev/null 2>&1 || true
fi

gsettings set org.gnome.desktop.wm.preferences button-layout 'close,minimize,maximize:' 2>/dev/null || true
gsettings set org.gnome.desktop.interface icon-theme Fedora-Mac 2>/dev/null || true
gsettings set org.gnome.desktop.interface font-name 'Inter 10' 2>/dev/null || true

bash "$HERE/glyph/install.sh" --remove >/dev/null 2>&1 || true
bash "$HERE/notify/install.sh" --remove >/dev/null 2>&1 || true
rm -f "$HOME/.icons/Duman-Cursors" "$HOME/.local/share/kwin/tabbox/org.duman.switcher"
qdbus-qt6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
systemctl --user reset-failed plasma-plasmashell.service 2>/dev/null
systemctl --user start plasma-plasmashell.service
sleep 4
plasma-apply-colorscheme WhiteSurDark >/dev/null 2>&1 || true
plasma-apply-desktoptheme WhiteSur-dark >/dev/null 2>&1 || true
/usr/libexec/plasma-changeicons Fedora-Mac 2>/dev/null || true
plasma-apply-cursortheme WhiteSur-cursors >/dev/null 2>&1 || true
plasma-apply-wallpaperimage "$HOME/Pictures/Wallpapers/fedora-mac.png" >/dev/null 2>&1 || true
pgrep -x kitty >/dev/null && kill -SIGUSR1 $(pgrep -x kitty) 2>/dev/null || true
source "$HERE/lib/backup-path.sh"; forget_backup
echo "Mac desktop restored. Log out and back in once to finish."
echo "Boot screens:  pkexec bash ~/Projects/mac-deneme/system/install.sh grub login ; pkexec bash ~/Projects/mac-deneme/plymouth/install.sh"
