# Duman

A Nothing-inspired KDE Plasma 6 desktop for Fedora: black dot-grid wallpaper with a dot-matrix ring, mixed light and
black square cards, red `#d71921` with yellow `#ffc300`, dot-matrix numbers (Doto), Space Grotesk and Space Mono.

- **Bar** at the bottom, full width: round menu button with a red dot, apps, tray, a notifications pill that opens
  the control popup (Wi-Fi, Bluetooth, Do not disturb, Night light, power mode, volume/brightness, sound output,
  notifications, lock/power) and a dot-matrix clock.
- **Desktop**: big dot clock, and Battery · Weather · System · Now Playing cards. Now Playing has a red Glyph strip
  that pulses while music plays; the pill's dot blinks when a notification arrives.
- Window decoration (square frame, red close dot), Plasma theme, colour scheme, icons (every app is a white line glyph on a dark round plate — Tabler outline icons, MIT, plus a few hand-drawn; grey Papirus folders),
  wallpaper, kitty / zsh / starship / fastfetch, Zen browser.
- Lock screen, splash, boot splash (Plymouth), boot menu (GRUB) and login screen.

Everything is generated from one palette: `theme/palette.py`.

## Use

```bash
./apply.sh                                  # back up, build, apply (user level)
python3 system/build.py && pkexec bash system/install.sh   # boot splash, boot menu, login screen
./restore.sh                                # back to the Mac desktop (./restore.sh --dry-run lists first)
```

## Tests

```bash
python3 -m unittest tests/test_generate.py tests/test_decor.py tests/test_wallpaper.py tests/test_icons.py
bash tests/test_backup_path.sh && bash tests/test_restore.sh
```

## Layout

| Path | What |
|---|---|
| `theme/` | palette, colour scheme / kitty / GTK / QML theme generator, window decoration + Plasma theme |
| `plasmoids/` | `org.duman.control`, `org.duman.menu`, `org.duman.clock` (+ generated cards) |
| `widgets/` | generator for the `org.duman.widget.*` desktop cards |
| `plasma/` | bar and card placement scripts |
| `icons/`, `wallpaper/`, `terminal/`, `zen/`, `fonts/` | the rest of the look |
| `lockscreen/`, `share/look-and-feel/` | lock screen and splash |
| `system/` | root parts (Plymouth, GRUB, Plasma Login) |
| `docs/` | design, plan and the mockups it was chosen from |
