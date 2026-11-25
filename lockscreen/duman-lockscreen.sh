# Duman: rebuild the Plasma shell copy with the Duman lock screen before plasmashell starts
[ -f "$HOME/Projects/duman/lockscreen/build-shell.py" ] && python3 "$HOME/Projects/duman/lockscreen/build-shell.py" >/dev/null 2>&1
# Duman: our OsdItem.qml (dotted volume/brightness OSD) overrides Plasma's through the QML import path
export QML_IMPORT_PATH="$HOME/Projects/duman/qml${QML_IMPORT_PATH:+:$QML_IMPORT_PATH}"
