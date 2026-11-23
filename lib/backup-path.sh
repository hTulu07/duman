# Where apply.sh's backup of the pre-Duman desktop is recorded. Only the FIRST apply is kept, so re-running
# apply.sh never replaces the way back with a backup of Duman itself. restore.sh forgets it when done.
DUMAN_BACKUP_FILE="$HOME/.config/duman-backup-path"
record_backup() {
    local f="$HOME/.config/duman-backup-path" old
    old="$(cat "$f" 2>/dev/null || true)"
    [[ -n "$old" && -d "$old" ]] && return 0
    echo "$1" > "$f"
}
forget_backup() { rm -f "$HOME/.config/duman-backup-path"; }
