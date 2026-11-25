#!/usr/bin/env bash
# Duman Glyph edge light: KWin rule (place above the bar, keep above, never focused) + systemd user service.
#   bash glyph/install.sh            install / refresh
#   bash glyph/install.sh --remove   remove both
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
UNIT="$HOME/.config/systemd/user/duman-glyph.service"
G=duman-glyph
RULES="$HOME/.config/kwinrulesrc"

# rules file: add/replace or drop the [duman-glyph] group and keep General's lists (Order, rules, count) in sync
rules() {   # rules add W Y | rules remove
python3 - "$RULES" "$G" "$@" <<'PY'
import configparser, os, sys
path, g, op = sys.argv[1], sys.argv[2], sys.argv[3]
cp = configparser.RawConfigParser(strict=False, interpolation=None)
cp.optionxform = str
if os.path.exists(path):
    cp.read(path)
if not cp.has_section("General"):
    cp.add_section("General")
ids = [i for i in (cp["General"].get("Order") or cp["General"].get("rules") or "").split(",") if i and i != g]
if cp.has_section(g):
    cp.remove_section(g)
if op == "add":
    w, y = sys.argv[4], sys.argv[5]
    cp.add_section(g)
    for k, v in {"Description": "Duman Glyph edge light", "wmclass": g, "wmclassmatch": "1", "wmclasscomplete": "false",
                 "position": f"0,{y}", "positionrule": "2", "size": f"{w},18", "sizerule": "2",
                 "above": "true", "aboverule": "2", "acceptfocus": "false", "acceptfocusrule": "2",
                 "skiptaskbar": "true", "skiptaskbarrule": "2", "skippager": "true", "skippagerrule": "2",
                 "skipswitcher": "true", "skipswitcherrule": "2", "noborder": "true", "noborderrule": "2"}.items():
        cp[g][k] = v
    ids.append(g)
cp["General"]["Order"] = ",".join(ids)
cp["General"]["rules"] = ",".join(ids)
cp["General"]["count"] = str(len(ids))
with open(path, "w") as f:
    cp.write(f, space_around_delimiters=False)
PY
qdbus-qt6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
}

if [[ "${1:-}" == "--remove" ]]; then
    systemctl --user disable --now duman-glyph.service 2>/dev/null || true
    rm -f "$UNIT"; systemctl --user daemon-reload
    rules remove
    echo "Glyph edge light removed"; exit 0
fi

# primary output size in logical pixels
read -r W H < <(kscreen-doctor -j 2>/dev/null | python3 -c 'import json,sys
o=[x for x in json.load(sys.stdin)["outputs"] if x.get("enabled")]
o.sort(key=lambda x:(x["pos"]["x"],x["pos"]["y"]))
s=o[0]["size"]; sc=o[0].get("scale",1) or 1
print(int(s["width"]/sc), int(s["height"]/sc))' || echo "1920 1080")
Y=$((H - 52 - 18))
rules add "$W" "$Y"

mkdir -p "$(dirname "$UNIT")"
cat > "$UNIT" <<UNIT
[Unit]
Description=Duman Glyph edge light
PartOf=graphical-session.target
After=graphical-session.target

[Service]
ExecStart=/usr/bin/python3 $REPO/glyph/glyphd.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=graphical-session.target
UNIT
systemctl --user daemon-reload
systemctl --user enable duman-glyph.service >/dev/null 2>&1
systemctl --user restart duman-glyph.service
echo "Glyph edge light installed (${W}x${H}, strip at y=$Y)"
