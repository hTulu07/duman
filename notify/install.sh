#!/usr/bin/env bash
# Duman notification cards: a KWin rule pushes Plasma's own (normal) notification popups off-screen and makes
# them transparent, so only the Duman cards (org.duman.control/NotificationCards.qml) show. Critical ones stay.
#   bash notify/install.sh            add the rule
#   bash notify/install.sh --remove   back to Plasma's popups
set -euo pipefail
python3 - "$HOME/.config/kwinrulesrc" "${1:-add}" <<'PY'
import configparser, os, sys
path, op, g = sys.argv[1], sys.argv[2], "duman-hide-notifications"
cp = configparser.RawConfigParser(strict=False, interpolation=None)
cp.optionxform = str
if os.path.exists(path):
    cp.read(path)
if not cp.has_section("General"):
    cp.add_section("General")
ids = [i for i in (cp["General"].get("Order") or cp["General"].get("rules") or "").split(",") if i and i != g]
if cp.has_section(g):
    cp.remove_section(g)
if op != "--remove":
    cp.add_section(g)
    for k, v in {"Description": "Duman: hide Plasma notification popups (Duman cards replace them)",
                 "wmclass": "plasmashell", "wmclassmatch": "2", "wmclasscomplete": "false",
                 "types": "8192",                                   # NET::NotificationMask only
                 "position": "-4000,-4000", "positionrule": "2",
                 "opacityactive": "0", "opacityactiverule": "2", "opacityinactive": "0", "opacityinactiverule": "2",
                 "acceptfocus": "false", "acceptfocusrule": "2"}.items():
        cp[g][k] = v
    ids.append(g)
cp["General"]["Order"] = ",".join(ids)
cp["General"]["rules"] = ",".join(ids)
cp["General"]["count"] = str(len(ids))
with open(path, "w") as f:
    cp.write(f, space_around_delimiters=False)
PY
qdbus-qt6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
[[ "${1:-}" == "--remove" ]] && echo "Plasma notification popups back" || echo "Duman notification cards on"
