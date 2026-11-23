#!/usr/bin/env bash
# restore.sh goes back to the Mac desktop: it needs the pre-Nothing backup and must refuse without it.
set -u
R="$(cd "$(dirname "$0")/.." && pwd)/restore.sh"
fail() { echo "FAIL: $*"; exit 1; }
export HOME="$(mktemp -d)"; mkdir -p "$HOME/.config"
out="$(bash "$R" --dry-run 2>&1)"; code=$?
[[ $code -eq 1 ]] || fail "no backup: expected exit 1, got $code"
[[ "$out" == *"No Mac backup"* ]] || fail "no backup: message missing ($out)"
mkdir -p "$HOME/.config-backup-prenothing-20260101-000000/config"
echo "[General]" > "$HOME/.config-backup-prenothing-20260101-000000/config/kdeglobals"
out="$(bash "$R" --dry-run 2>&1)"; code=$?
[[ $code -eq 0 ]] || fail "with backup: expected exit 0, got $code ($out)"
[[ "$out" == *"kdeglobals"* ]] || fail "with backup: kdeglobals not listed ($out)"
[[ ! -e "$HOME/.config/kdeglobals" ]] || fail "dry run wrote files"
echo "OK"
