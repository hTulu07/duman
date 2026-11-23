# Duman: rebuild the Plasma shell copy with the Duman lock screen before plasmashell starts
[ -f "$HOME/Projects/duman/lockscreen/build-shell.py" ] && python3 "$HOME/Projects/duman/lockscreen/build-shell.py" >/dev/null 2>&1
