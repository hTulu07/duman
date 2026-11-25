# Duman

A Nothing-inspired KDE Plasma 6 desktop for Fedora: black dot-grid wallpaper with a dot-matrix ring, mixed light and
black square cards, red `#d71921` with yellow `#ffc300`, dot-matrix numbers (Doto), Space Grotesk and Space Mono.

- **Bar**: three floating black islands at the bottom — left: a red dot that opens the app drawer (search + every app as a
  round line-icon plate), the open apps only, an island that shows the timer / a new notification / the current
  song, tray, a notifications pill that opens
  the control popup (Wi-Fi, Bluetooth, Do not disturb, Night light, power mode, volume/brightness, sound output,
  notifications, lock/power) and a dot-matrix clock.
- **Desktop**: big dot clock, and Battery · Weather · System · Now Playing cards. Now Playing has a red Glyph strip
  that pulses while music plays; the pill's dot blinks when a notification arrives.
- Task bar: a dot under each open app, red under the focused one (`widgets/tasks.svg`).
- Window decoration (square frame, red close dot, red underline on the active title; inactive windows dimmed), Plasma theme, colour scheme, icons (every app is a white line glyph on a dark round plate — Tabler outline icons, MIT, plus a few hand-drawn; grey Papirus folders),
  wallpaper, kitty / zsh / starship / fastfetch, Zen browser.
- **Notification cards**: light grey Duman cards in the top-right corner replace Plasma's popups (a KWin rule,
  `notify/install.sh`, hides the normal ones; critical ones keep Plasma's popup; `--remove` undoes it).
- Lock screen (with battery / notifications / song chips), logout screen (dot clock, round buttons), dotted volume/brightness OSD, Alt+Tab switcher, splash,
  boot splash (Plymouth: TULU lights up dot by dot), boot menu (GRUB) and login screen.
- **Glyph Matrix** card: a 25×25 dot display that shows the clock, a music wave, charging or a 25-minute timer
  (click to switch).
- **Glyph edge light** (`glyph/`): a thin strip above the bar flashes yellow when the charger is plugged in and white
  when a long task finishes (any script can call `org.duman.Glyph.Flash done`).
- **Duman-Cursors**: black cursors with a white outline, a red tip and red busy dots (`cursors/build.py`, installed to `~/.icons`).

![Duman desktop](docs/screenshots/desktop.png)

Everything is generated from one palette: `theme/palette.py`.

## Requirements

Fedora with KDE Plasma 6 (Wayland), Python 3 with Pillow, `curl`, Papirus-Dark icons in `~/.local/share/icons`.
Fonts (Doto, Space Grotesk, Space Mono) are downloaded by `fonts/install-fonts.sh`.
The window frame and the boot assets were first derived from my earlier rices (`gece-dotfiles`, a macOS-style
setup); the built files are committed, so applying works without them — only rebuilding `theme/decor.py` and
`system/build.py` needs those folders.

## Weather city

The Weather card reads `city=` from `~/.config/duman.conf` (for example `city=Ankara`). Without it, wttr.in
guesses the city from your IP.

## Use

```bash
./apply.sh                                  # back up, build, apply (user level)
python3 system/build.py && pkexec bash system/install.sh   # boot splash, boot menu, login screen
./restore.sh                                # back to the Mac desktop (./restore.sh --dry-run lists first)
```

## Tests

```bash
python3 -m unittest tests/test_generate.py tests/test_decor.py tests/test_wallpaper.py tests/test_icons.py tests/test_cursors.py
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
| `docs/` | design notes (Turkish), plan, the mockups it was chosen from, screenshot |

## Credits

- App icons: [Tabler Icons](https://github.com/tabler/tabler-icons) outline set (MIT), see `icons/vendor/tabler/`.
- Fonts: [Doto](https://fonts.google.com/specimen/Doto), [Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk),
  [Space Mono](https://fonts.google.com/specimen/Space+Mono) (SIL OFL), downloaded at install time.
- Folder icons: [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) (GPL-3.0), recoloured at build time.

## License

MIT © Hüseyin Tülü
