#!/usr/bin/env bash
# Installs IBM Plex Sans + Mono (OFL) into ~/.local/share/fonts/IBMPlex (no root needed).
set -euo pipefail
DEST="$HOME/.local/share/fonts/IBMPlex"
FAMS="$(fc-list : family)"
if [[ "$FAMS" == *"IBM Plex Mono"* && "$FAMS" == *"IBM Plex Sans"* ]]; then echo "IBM Plex already installed"; exit 0; fi
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DEST"
for fam in sans mono; do
    url=$(curl -fsSL "https://api.github.com/repos/IBM/plex/releases?per_page=100" \
        | python3 -c "import json,sys
fam=sys.argv[1]
for r in json.load(sys.stdin):
    for a in r.get('assets',[]):
        if a['name']==f'ibm-plex-{fam}.zip': print(a['browser_download_url']); sys.exit()" "$fam")
    [[ -n "$url" ]] || { echo "release for $fam not found"; exit 1; }
    mkdir -p "$TMP/$fam"
    curl -fsSL -o "$TMP/$fam.zip" "$url"
    python3 -m zipfile -e "$TMP/$fam.zip" "$TMP/$fam"
    find "$TMP/$fam" -path '*fonts/complete/otf/*.otf' -exec cp {} "$DEST/" \;
done
fc-cache -f "$DEST" >/dev/null
fc-list | grep -c "IBM Plex"
