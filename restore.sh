#!/usr/bin/env bash
# Duman → back to the look that was there before apply.sh (the "Fedora Mac" desktop).
# Uses the backup written by apply.sh (path stored in ~/.config/duman-backup-path).
# Root parts:  pkexec bash ~/Projects/mac-deneme/system/install.sh grub login
#              pkexec bash ~/Projects/mac-deneme/plymouth/install.sh
set -uo pipefail
B="$(cat "$HOME/.config/duman-backup-path" 2>/dev/null)"
[[ -n "$B" && -d "$B" ]] || { echo "No Duman backup found (~/.config/duman-backup-path)."; exit 1; }
echo "Restoring from $B"

systemctl --user stop plasma-plasmashell.service

# config files (same list apply.sh backs up)
rm -f "$HOME/.config/plasma-workspace/env/duman-lockscreen.sh"
( cd "$B/config" && find . -mindepth 1 -maxdepth 2 \( -type f -o -type l \) -print ) | while read -r rel; do
    rel="${rel#./}"
    mkdir -p "$HOME/.config/$(dirname "$rel")"
    rm -rf "$HOME/.config/$rel"
    cp -a "$B/config/$rel" "$HOME/.config/$rel"
done
for d in gtk-3.0 gtk-4.0 plasma-workspace/env; do
    [[ -d "$B/config/$d" ]] && { rm -rf "$HOME/.config/$d"; cp -a "$B/config/$d" "$HOME/.config/$d"; }
done
cp -a "$B/zshrc" "$HOME/.zshrc"

# Zen and Firefox chrome
for prof in "$B"/zen/*/; do
    n="$(basename "$prof")"; dst="$HOME/.var/app/app.zen_browser.zen/.zen/$n"
    [[ -d "$dst" ]] || continue
    [[ -f "$prof/user.js" ]] && cp -a "$prof/user.js" "$dst/user.js"
    [[ -d "$prof/chrome" ]] && { rm -rf "$dst/chrome"; cp -a "$prof/chrome" "$dst/chrome"; }
done
FF="$HOME/.config/mozilla/firefox/84v5b63s.default-release/chrome"
[[ -d "$B/firefox-chrome" ]] && { rm -rf "$FF"; cp -a "$B/firefox-chrome" "$FF"; }

# Duman lock screen copy of the Plasma shell: rebuild the Mac one if its env script came back, else remove
if [[ -f "$HOME/.config/plasma-workspace/env/fedora-mac-lockscreen.sh" ]]; then
    python3 ~/Projects/mac-deneme/lockscreen/build-shell.py >/dev/null 2>&1 || true
else
    python3 "$(dirname "$0")/lockscreen/build-shell.py" --remove >/dev/null 2>&1 || true
fi

gsettings set org.gnome.desktop.wm.preferences button-layout 'close,minimize,maximize:' 2>/dev/null || true
gsettings set org.gnome.desktop.interface icon-theme Fedora-Mac 2>/dev/null || true
gsettings set org.gnome.desktop.interface font-name 'Inter 10' 2>/dev/null || true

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
source "$(dirname "$0")/lib/backup-path.sh"; forget_backup
echo "Previous desktop restored. Log out and back in once to finish."
echo "Boot screens:  pkexec bash ~/Projects/mac-deneme/system/install.sh grub login ; pkexec bash ~/Projects/mac-deneme/plymouth/install.sh"
