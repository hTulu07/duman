# Duman Implementation Plan


**Goal:** A Nothing-inspired KDE Plasma 6 desktop "Duman" (near-black PCB/coil wallpaper, mixed light + black square cards, red + yellow accents, dot-matrix numbers), built by forking Ember's generator pipeline.

**Architecture:** Fork `~/Projects/ember` into `~/Projects/duman`, rename everything `ember` → `duman`, then change the single palette (`theme/palette.py`) and rewrite only the visual pieces (cards, bar, decoration, wallpaper). `apply.sh` builds + applies at user level; `system/install.sh` (pkexec) does Plymouth/GRUB/login; `restore.sh` goes back to the Mac desktop.

**Tech Stack:** Python 3 + PIL (generators, no numpy), QML plasmoids (Plasma 6), Plasma scripting JS, Aurorae SVG, bash.

**Spec:** `~/Projects/duman/docs/design.md`

## Global Constraints

- Palette (verbatim): bg `#151515`, bar `#0e0e0e`, window `#1b1b1b`, raised `#262626`, line `#2b2b2a`, text `#eeeeec`, dim `#7d7b76`, light card `#e6e6e2` (text `#111`), black card `#000`, accent red `#D71921`, helper yellow `#FFC300`.
- Fonts: Doto (dot numbers), Space Grotesk (UI), Space Mono (labels, terminal). OFL, from github.com/google/fonts.
- On-screen strings in English. No "Nothing" or "Pengu" names/logos.
- No sudo; root parts only via `pkexec bash system/install.sh`.
- Never touch `~/Projects/ember` or `~/Projects/mac-deneme` files (read/copy only).
- Plasmoid ids: `org.duman.*`. Kill plasmashell/apps by PID, never `pkill -f` with a pattern that appears in the same bash command.
- Screen: eDP-1 1920×1080 (an HDMI 180 Hz monitor is sometimes attached); wallpaper rendered at 3840×2160.

## Review Focus

1. No MPRIS player running → Now Playing card shows an idle state ("Nothing playing" is NOT allowed — use "No music"), Glyph strip off.
2. Weather fetch fails / offline → Weather card shows "--°" and keeps last value, no QML errors.
3. Zero notifications → bar pill reads "No notifications" with no dot; blink only on a count increase.
4. `restore.sh` run when the Mac backup dir is missing → prints an error and exits 1 without touching configs.
5. Fonts not yet installed (first apply before relog) → QML falls back without layout breakage; `install-fonts.sh` is idempotent.

---

### Task 1: Fork Ember into Duman

**Files:**
- Create: `~/Projects/duman/**` (copy of Ember's tracked files, minus `docs/`, `build/`, generated `icons/Ember/`, `system/grub/ember/*.png|pf2`, `system/plymouth/ember/*.png`, `system/plasmalogin/login.jpg`)
- Keep: `docs/design.md`, `docs/plan.md`, `docs/mockups/` (copy `nothing-taslak.html`, `nothing-b-koyu.html` from the scratchpad)

**Interfaces:**
- Produces: every path/id renamed: `org.duman.{menu,clock,control,widget.*}`, `Duman.colors`, `kitty-duman.conf`, `share/aurorae/themes/Duman`, `share/desktoptheme/Duman`, `share/look-and-feel/org.duman.desktop`, `lockscreen/duman-lockscreen.sh`, `terminal/duman.zsh`, `lib/backup-path.sh` with `~/.config/duman-backup-path`.

- [ ] **Step 1:** `git ls-files` in Ember → copy into `~/Projects/duman` with the exclusions above.
- [ ] **Step 2:** Rename files/dirs containing `ember`/`Ember`, then replace `ember`→`duman`, `Ember`→`Duman`, `EMBER`→`DUMAN` in all text files (skip binaries).
- [ ] **Step 3:** Verify: `grep -rIi ember . --exclude-dir=.git --exclude-dir=docs` prints nothing.
- [ ] **Step 4:** Run `python3 -m unittest tests/test_generate.py tests/test_wallpaper.py` → PASS (still Ember colours, new names).
- [ ] **Step 5:** `git init`, set `user.name "Hüseyin Tülü"`, `.gitignore` keeps `build/`; commit "Duman: start from the Ember pipeline".

### Task 2: Palette, fonts, generated theme files

**Files:**
- Modify: `theme/palette.py`, `theme/generate.py`, `fonts/install-fonts.sh`, `tests/test_generate.py`

**Interfaces:**
- Produces in `palette.py`: `P` keys `bg, bar, window, raised, line, text, dim, light, light_text, black, accent, yellow` + terminal shades `red, green, blue, magenta, cyan`; `SANS="Space Grotesk"`, `MONO="Space Mono"`, `DOT="Doto"`, `RADIUS=12`, `CARD_RADIUS=28`.
- Produces in generated `Theme.qml` singleton: `bg, bar, window, raised, line, text, dim, light, lightText, black, accent, yellow, sans, mono, dot, radius, cardRadius`.

- [ ] **Step 1: Update tests** in `tests/test_generate.py`:
  - `Duman.colors` `[Colors:Window] BackgroundNormal == "27,27,27"`, `DecorationFocus == "215,25,33"`, `[General] Name == "Duman"`
  - `[Colors:Selection] BackgroundNormal == "215,25,33"`
  - `kitty-duman.conf` contains `background #151515` and `cursor #d71921`
  - `Theme.qml` contains `pragma Singleton`, `"#ffc300"`, `"Doto"`, `"Space Mono"`
  - `gtk.css` contains `@define-color accent_color #d71921;`
- [ ] **Step 2:** Run → FAIL on colour values.
- [ ] **Step 3:** Set the palette (Global Constraints values; hex lowercase), map colour groups: Window/View → `window`, Button → `raised`, Complementary/Header → `bar`, focus/selection → `accent`, negative → `accent`, neutral → `yellow`. Add new Theme.qml properties.
- [ ] **Step 4:** `install-fonts.sh`: download Doto, Space Grotesk (variable ttf) and Space Mono (Regular/Bold) from `raw.githubusercontent.com/google/fonts/main/ofl/...` into `~/.local/share/fonts/Duman/`, skip if `fc-list | grep -c` finds them (no `grep -q` under pipefail), `fc-cache -f`.
- [ ] **Step 5:** Run tests → PASS; run `bash fonts/install-fonts.sh` twice → second run prints "already installed"; `fc-list | grep -E "Doto|Space Grotesk|Space Mono"` shows all three.
- [ ] **Step 6:** Commit "Duman palette and fonts".

### Task 3: Window decoration and Plasma theme

**Files:**
- Modify: `theme/decor.py`, `share/aurorae/themes/Duman/*`, `share/desktoptheme/Duman/*`
- Test: `tests/test_decor.py`

**Interfaces:**
- Produces: Aurorae `__aurorae__svg__Duman`, ButtonsOnRight `IAX`, title left aligned; desktoptheme `Duman` (panel bg `bar`, dialogs `window`, task focus = red pill).

- [ ] **Step 1: Write `tests/test_decor.py`:** after `decor.aurorae()`: `close.svg` contains `#d71921` and a `<circle`; `minimize.svg` and `maximize.svg` contain a `<rect` with height ≤ 2.5 and no `<circle`; `Dumanrc` has `TitleAlignment=Left` and `ButtonHeight` ≥ 16.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** `button_svg(kind)`: close = r=6 red circle (hover lighter, pressed darker); minimize/maximize = 14×2 rounded bar in `text` (inactive `dim`); `decoration.svg` 12 px top corners, 1 px `line` border, fill `window`. Desktoptheme `tasks.svg` focus/hover rounded rects in `accent`/`raised`.
- [ ] **Step 4:** Run → PASS. Apply theme manually (`kwriteconfig6` + `qdbus6 org.kde.KWin /KWin reconfigure`), screenshot a kitty + Dolphin window → buttons right, single set, red close dot.
- [ ] **Step 5:** Commit "Duman window decoration and Plasma theme".

### Task 4: Wallpaper (coil + PCB + grain)

**Files:**
- Modify: `wallpaper/make.py`, `tests/test_wallpaper.py`

**Interfaces:**
- Produces: `main(out_dir) -> (png_path, blur_path)` writing `duman.png` and `duman-blur.png` at 3840×2160.

- [ ] **Step 1: Update tests:** size `(3840,2160)`; corner `(10,10)` within ±6 of `#151515`; a coil ring pixel at `(cx + r*0.8, cy)` brighter than bg by ≥ 20 (sum) where `cx,cy,r = make.COIL`; grid line pixel (x=160) brighter than x=180; labels region not pure bg (variance > 0); blur file exists.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement: module constant `COIL = (int(W*.19), int(H*.44), int(W*.13))`; concentric rings (2 px line / 5 px gap, colours `#3a3a38`/`#222221`) with hollow centre; 160 px grid lines in `#ffffff09`; 3 screws; one 3 px "strip" line; Space Mono labels "WIRELESS CHARGING · 15W", "GLYPH-03", "DUMAN / FEDORA 44" in `dim`; monochrome noise grain (PIL `effect_noise`, blend 6%). Blur = GaussianBlur(40) + darken.
- [ ] **Step 4:** Run → PASS; open the PNG and compare with mockup B2.
- [ ] **Step 5:** Commit "Duman wallpaper".

### Task 5: Icon theme (Papirus-Dark, grey folders)

**Files:**
- Modify: `icons/build.py`

**Interfaces:**
- Produces: `icons/Duman` (inherits Papirus-Dark, breeze-dark, hicolor), folder SVGs recoloured to greys.

- [ ] **Step 1:** Change `recolor(svg)` mapping: Papirus folder blues → `#5a5a58` (body) / `#3e3e3c` (back) / `#eeeeec` (glyph); keep the symbolic-folder symlink trick from Ember.
- [ ] **Step 2:** Run `python3 icons/build.py`; verify `kiconfinder6 --theme Duman folder` → a file in `icons/Duman` containing `#5a5a58`, and `kiconfinder6 --theme Duman network-wireless-symbolic` resolves outside `icons/Duman` (no hijack).
- [ ] **Step 3:** Commit "Duman icons".

### Task 6: Desktop cards

**Files:**
- Modify: `widgets/build.py` (Card.qml + generators), delete `widgets/extra_widgets.py` parts for calendar/pomodoro
- Create (generated): `plasmoids/org.duman.widget.{bigclock,battery,weather,system,nowplaying}`; remove `org.duman.widget.{calendar,pomodoro}`

**Interfaces:**
- Consumes: `Theme.qml` properties (Task 2), `plasmoids/sync-common.py`.
- Produces: `Card.qml` with `property string variant: "light" | "black"`, `property bool glyph`, `property bool glyphActive`, `launch`, `action` (kept from Ember).

- [ ] **Step 1:** Card.qml: radius `Theme.cardRadius`, fill `Theme.light`/`Theme.black`, 1 px border (`#ffffff14` on black, none on light), soft shadow; labels Space Mono 10 px uppercase `#777`; Glyph strip = 46×3 red bar at top-left inside the card, `glyphActive` → opacity pulse 0.35↔1 over 1.6 s, else hidden.
- [ ] **Step 2:** Widgets (English strings):
  - `bigclock` (no card): Doto 118 px `HH:mm` in `text`, below Space Mono "MONDAY · 23 NOVEMBER" letter-spaced in `dim`; click → `systemsettings kcm_clock`.
  - `battery` (black, 150×150): "BATTERY", Doto 52 px percent, 5 yellow segments (off = `#333`); battery source from `org.kde.plasma.private.batterymonitor` like Ember control.
  - `weather` (light, 150×150): "ISTANBUL", Doto 52 px temp, condition text; wttr.in/ j1 every 15 min, keep last value, "--°" before first success; click → `gtk-launch org.kde.kweather`.
  - `system` (light, wide 312×150): "CPU · N CORES", 2 rows × 20 dots (red = CPU %), footer "CPU 38%  RAM 9.4 GB  61°C"; click → `plasma-systemmonitor`.
  - `nowplaying` (black, wide 312×150, `glyph: true`, `glyphActive: playing`): vinyl circle with red centre, title/artist, prev/play/next (play in yellow); idle text "No music"; click → raise player else `gtk-launch com.spotify.Client`.
- [ ] **Step 3:** `python3 widgets/build.py && python3 plasmoids/sync-common.py`; for each widget run `plasmawindowed org.duman.widget.<name>` (kill by `$!`), screenshot → matches mockup B2, no QML warnings in stderr.
- [ ] **Step 4:** Review Focus checks: stop all players → "No music" + no strip; `nmcli networking off` is NOT allowed (user's network) — instead point weather URL at an invalid host via a temp env var `DUMAN_WEATHER_URL` read at build time → "--°" shows; restore URL.
- [ ] **Step 5:** Commit "Duman desktop cards".

### Task 7: Bar, control popup, layout

**Files:**
- Modify: `plasmoids/org.duman.menu/contents/ui/main.qml`, `plasmoids/org.duman.clock/contents/ui/main.qml`, `plasmoids/org.duman.control/contents/ui/main.qml`, `plasma/layout.js`, `plasma/widgets.js`

**Interfaces:**
- Consumes: Task 6 widget ids, Theme.qml.
- Produces: bar = bottom, full width, height 52, not floating, hiding none: `org.duman.menu` · `icontasks` · spacer · `systemtray` (notifications hidden, as Ember) · `org.duman.control` (compact pill) · `org.duman.clock`.

- [ ] **Step 1:** Menu: compact = 36 px black circle with 10 px red dot; popup = Ember menu restyled.
- [ ] **Step 2:** Control: switch `preferredRepresentation` to compact; `compactRepresentation` = pill (`raised` bg, `text`, Space Mono 12) "● N notifications" / "No notifications"; when count increases the dot blinks red 3× (≈2 s); click toggles `expanded`; `fullRepresentation` = existing card restyled with Theme colours.
- [ ] **Step 3:** Clock: Doto 18 px `HH:mm`.
- [ ] **Step 4:** `layout.js` panel per Interfaces (keep Ember launchers list; remove widgets matching `/^org\.(fedora|mac|gece|ember|duman)\./`). `widgets.js` on screen 0: bigclock at (W*0.40, 110), tiles top-right: x0 = W−22−312, battery (x0,22,150,150), weather (x0+162,22,150,150), system (x0,184,312,150), nowplaying (x0,346,312,150).
- [ ] **Step 5:** Run layout, restart plasmashell (`systemctl --user restart plasma-plasmashell`, `reset-failed` first), run widgets.js; screenshot → matches B2; click pill → control popup opens; send `notify-send test` → count goes 0→1 and dot blinks.
- [ ] **Step 6:** Commit "Duman bar and layout".

### Task 8: Lock screen and splash

**Files:**
- Modify: `lockscreen/build-shell.py`, `lockscreen/duman-lockscreen.sh`, `share/look-and-feel/org.duman.desktop/contents/splash/Splash.qml`

- [ ] **Step 1:** Lock screen patch: Doto clock (~140 px), Space Mono date, blurred wallpaper, red focus ring on password field.
- [ ] **Step 2:** Splash: `#151515` bg, Doto "DUMAN" with a red dot loading bar.
- [ ] **Step 3:** Verify: `kscreenlocker_greet --testing` (kill by PID) and `ksplashqml org.duman.desktop --test --window` screenshots.
- [ ] **Step 4:** Commit "Duman lock screen and splash".

### Task 9: Terminal, browser, GTK cleanup

**Files:**
- Modify: `terminal/{build.py,kitty-extra.conf,starship.toml,fastfetch.jsonc,duman.zsh}`, `zen/chrome/*.css`

- [ ] **Step 1:** kitty: Space Mono 11, palette from Task 2; starship: red `❯`, dim path; fastfetch: logo replaced by a 5-row dot-matrix "FEDORA" text block, keys in red.
- [ ] **Step 2:** Zen userChrome: Theme colours, red accent, 12 px radii.
- [ ] **Step 3:** In `apply.sh`: gtk-3.0/4.0 `gtk.css` = `@import 'colors.css';` only, delete `mac-titlebuttons.css` / `mac-windowcontrols.css` imports, gsettings button layout `icon:minimize,maximize,close`, icon theme `Duman`, font `Space Grotesk 10`.
- [ ] **Step 4:** Verify: open kitty + `fastfetch`, Zen, Brave PWA (relaunch with `--app-id`, never `flatpak kill`) → screenshot, no traffic lights.
- [ ] **Step 5:** Commit "Duman terminal and browser".

### Task 10: apply.sh / restore.sh

**Files:**
- Modify: `apply.sh`, `restore.sh`, `tests/test_backup_path.sh`, `README.md`

- [ ] **Step 1:** Test in `tests/test_backup_path.sh`: with `HOME` = temp dir and no Mac backup, `restore.sh --dry-run` exits 1 and prints "No Mac backup"; with a fake `~/.config-backup-prenothing-*/config/kdeglobals`, `--dry-run` exits 0 and lists that file.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** `restore.sh`: target = newest `~/.config-backup-prenothing-*` (Mac state); copy configs back, remove `duman-lockscreen.sh`, rebuild Mac lock screen (`mac-deneme/lockscreen/build-shell.py`), re-apply WhiteSurDark / WhiteSur-dark / Fedora-Mac / WhiteSur-cursors / `fedora-mac.png`, restore Mac zshrc/kitty from the Ember-era backup logic; print the pkexec line for Mac boot parts. `--dry-run` only lists. `apply.sh`: own backup still taken (`~/.config-backup-preduman-*`) for safety.
- [ ] **Step 4:** Run tests → PASS. README in English (what/use/undo/tests).
- [ ] **Step 5:** Commit "Duman apply and restore".

### Task 11: Apply for real + system parts

- [ ] **Step 1:** `./apply.sh`; screenshot full desktop; compare with B2; fix deltas.
- [ ] **Step 2:** `python3 system/build.py` (Plymouth: `#151515` + dot "DUMAN"; GRUB: bg + Space Mono pf2 + red selection; login: blurred wallpaper); ask the user before `pkexec bash system/install.sh` (password prompt).
- [ ] **Step 3:** Full test suite PASS; commit "Duman system parts".
- [ ] **Step 4:** Obsidian: update `Nothing Teması` note → rename/link to new `Duman` project note, session log, `pano.py`; memory `nothing-rice.md` → Duman.
