#!/usr/bin/env bash
# Duman boot splash (Plymouth), boot menu (GRUB) and login screen (Plasma Login Manager).
# Build the assets first as your user:  python3 system/build.py
# Then:  pkexec bash ~/Projects/duman/system/install.sh [plymouth] [grub] [login]   (no arguments = all)
# Back to the Mac look:  pkexec bash ~/Projects/mac-deneme/system/install.sh grub login
#                        pkexec bash ~/Projects/mac-deneme/plymouth/install.sh
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID -eq 0 ]] || { echo "Run with pkexec or sudo."; exit 1; }
U="${SUDO_USER:-}"; [[ -z "$U" && -n "${PKEXEC_UID:-}" ]] && U="$(id -nu "$PKEXEC_UID")"
USER_HOME="$(getent passwd "$U" | cut -d: -f6)"
B="/root/duman-backup-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$B"
PARTS="${*:-plymouth grub login}"
want() { [[ " $PARTS " == *" $1 "* ]]; }
set_grub() {
    if grep -q "^$1=" /etc/default/grub; then sed -i "s|^$1=.*|$1=$2|" /etc/default/grub
    else echo "$1=$2" >> /etc/default/grub; fi
}
[[ -f grub/duman/theme.txt && -f plymouth/duman/duman.plymouth && -f plasmalogin/kdeglobals ]] \
    || { echo "Assets missing: run  python3 system/build.py  as your user first."; exit 1; }

# fonts for the greeter and Plymouth
install -d /usr/local/share/fonts/IBMPlex
install -m644 "$USER_HOME"/.local/share/fonts/IBMPlex/IBMPlex{Sans,Mono}-{Regular,Medium}.otf /usr/local/share/fonts/IBMPlex/
fc-cache -f /usr/local/share/fonts >/dev/null

if want plymouth; then
    plymouth-set-default-theme > "$B/plymouth-theme"
    rm -rf /usr/share/plymouth/themes/duman
    cp -r plymouth/duman /usr/share/plymouth/themes/duman
    plymouth-set-default-theme -R duman
    echo "Boot splash: $(plymouth-set-default-theme)"
fi

if want grub; then
    GRUB_DIR=/boot/grub2
    cp -a /etc/default/grub "$B/default-grub"
    rm -rf "$GRUB_DIR/themes/duman"
    install -d "$GRUB_DIR/themes/duman/icons"
    install -m644 grub/duman/*.* "$GRUB_DIR/themes/duman/"
    install -m644 grub/duman/icons/* "$GRUB_DIR/themes/duman/icons/"
    set_grub GRUB_THEME "\"$GRUB_DIR/themes/duman/theme.txt\""
    grub2-mkconfig -o "$GRUB_DIR/grub.cfg" 2>&1 | grep -i -E "found|theme|error" || true
    restorecon -R "$GRUB_DIR/themes" 2>/dev/null || true
    echo "Boot menu: Duman theme"
fi

if want login; then
    H=/var/lib/plasmalogin
    cp -a /etc/plasmalogin.conf "$B/"
    cp -a "$H/.config" "$B/plasmalogin-config" 2>/dev/null || true
    install -d -o plasmalogin -g plasmalogin "$H/wallpapers" "$H/.config" "$H/.local/share/plasma/desktoptheme"
    install -m644 -o plasmalogin -g plasmalogin plasmalogin/login.jpg "$H/wallpapers/duman.jpg"
    for f in kdeglobals plasmarc kcminputrc; do install -m644 -o plasmalogin -g plasmalogin "plasmalogin/$f" "$H/.config/$f"; done
    rm -rf "$H/.local/share/plasma/desktoptheme/Duman"
    cp -rL "$USER_HOME/Projects/duman/share/desktoptheme/Duman" "$H/.local/share/plasma/desktoptheme/"
    chown -R plasmalogin:plasmalogin "$H/.local"
    sed -i 's|^Image=.*|Image=file:///var/lib/plasmalogin/wallpapers/duman.jpg|' /etc/plasmalogin.conf
    restorecon -R "$H" 2>/dev/null || true
    echo "Login screen: Duman look"
fi
echo "Backup of old settings: $B"
