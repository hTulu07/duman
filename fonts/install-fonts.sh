#!/usr/bin/env bash
# Installs Doto, Space Grotesk and Space Mono (all OFL, from google/fonts) into ~/.local/share/fonts/Duman.
set -euo pipefail
DEST="$HOME/.local/share/fonts/Duman"
FAMS="$(fc-list : family)"
if [[ "$FAMS" == *"Doto"* && "$FAMS" == *"Space Grotesk"* && "$FAMS" == *"Space Mono"* ]]; then
    echo "Duman fonts already installed"; exit 0
fi
BASE="https://raw.githubusercontent.com/google/fonts/main/ofl"
mkdir -p "$DEST"
for path in "doto/Doto%5BROND,wght%5D.ttf:Doto.ttf" \
            "spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf:SpaceGrotesk.ttf" \
            "spacemono/SpaceMono-Regular.ttf:SpaceMono-Regular.ttf" \
            "spacemono/SpaceMono-Bold.ttf:SpaceMono-Bold.ttf"; do
    curl -fsSL -o "$DEST/${path#*:}" "$BASE/${path%%:*}"
done
fc-cache -f "$DEST" >/dev/null
fc-list : family | grep -c -E "Doto|Space Grotesk|Space Mono"
