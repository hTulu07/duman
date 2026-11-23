# Duman

A calm KDE Plasma 6 desktop for Fedora: warm graphite, one amber accent, IBM Plex type.

- **Strip** at the bottom centre: compact app menu, pinned/open apps, app tray icons, clock. Always visible, hidden only in fullscreen.
- **Control card** on the desktop: clock, status, Wi-Fi / Bluetooth / Do not disturb / Night light / Power mode / Stay awake, volume and brightness, sound output switching with per-app volume, notifications, lock and power.
- **Desktop widgets**: calendar, weather, system, now playing, pomodoro.
- Window decoration, Plasma theme, colour scheme, Papirus-Dark with amber folders, wallpaper, kitty / zsh / starship / fastfetch, Zen browser.
- Lock screen, splash, boot splash (Plymouth), boot menu (GRUB) and login screen.

Everything is generated from one palette: `theme/palette.py`.

## Use

```bash
./apply.sh                                  # back up, build, apply (user level)
python3 system/build.py && pkexec bash system/install.sh   # boot splash, boot menu, login screen
./restore.sh                                # back to the desktop you had before the first apply
```

`apply.sh` stores its first backup in `~/.config-backup-preduman-*` (path in `~/.config/duman-backup-path`).

## Tests

```bash
python3 -m unittest tests/test_generate.py tests/test_wallpaper.py
bash tests/test_backup_path.sh
```

## Layout

| Path | What |
|---|---|
| `theme/` | palette, colour scheme / kitty / GTK / QML theme generator, window decoration + Plasma theme |
| `plasmoids/` | `org.duman.control`, `org.duman.menu`, `org.duman.clock` (+ generated widgets) |
| `widgets/` | generator for the `org.duman.widget.*` desktop widgets |
| `plasma/` | panel and widget placement scripts |
| `icons/`, `wallpaper/`, `terminal/`, `zen/`, `fonts/` | the rest of the look |
| `lockscreen/`, `share/look-and-feel/` | lock screen and splash |
| `system/` | root parts (Plymouth, GRUB, Plasma Login) |
