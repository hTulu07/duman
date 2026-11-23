#!/usr/bin/env bash
# The first apply's backup (the pre-Duman desktop) must survive later applies; restore clears it.
set -u
source "$(dirname "$0")/../lib/backup-path.sh"
export HOME="$(mktemp -d)"; mkdir -p "$HOME/.config" "$HOME/b1" "$HOME/b2"
fail() { echo "FAIL: $*"; exit 1; }
record_backup "$HOME/b1"; [[ "$(cat "$HOME/.config/duman-backup-path")" == "$HOME/b1" ]] || fail "first apply not recorded"
record_backup "$HOME/b2"; [[ "$(cat "$HOME/.config/duman-backup-path")" == "$HOME/b1" ]] || fail "second apply overwrote the first backup"
rm -rf "$HOME/b1"; record_backup "$HOME/b2"; [[ "$(cat "$HOME/.config/duman-backup-path")" == "$HOME/b2" ]] || fail "stale path not replaced"
forget_backup; [[ ! -e "$HOME/.config/duman-backup-path" ]] || fail "restore did not clear the path"
echo "OK"
