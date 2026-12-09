# Cocoa

An icon theme for KDE Plasma in the [Catppuccin](https://catppuccin.com)
palette. Popular apps keep their own icon, redrawn flat in Catppuccin colours;
every other app icon is a dark tile with an accent glyph. Folders and file
types share the same style, tray glyphs follow the panel's text colour, and the battery icon
shows the real level. Comes in Mocha, Macchiato, Frappé and the light Latte,
each with all 14 accents, plus a matching KDE colour scheme and cursor theme
for every one, a minimal window decoration per flavour and a Plasma Style
(panel, popups, task buttons) per flavour and accent, all tied together by a
Global Theme that sets them in one click, and a GTK theme so GTK apps match.

![preview](docs/preview.png)

> Not an official Catppuccin project. It is built on an oomox recolour of
> Suru++ (GPL-3.0); see [CREDITS.md](CREDITS.md).

## Install

Download an archive from the
[latest release](https://github.com/Zwe-Zwe/cocoa-icons/releases/latest):
`Cocoa-<Accent>-<version>.tar.xz` for a Mocha accent,
`Cocoa-Macchiato-<Accent>-…`, `Cocoa-Frappe-<Accent>-…` or `Cocoa-Latte-<Accent>-…`
for the other flavours,
or `Cocoa-All-…` for everything.

```bash
tar -xf Cocoa-Mauve-*.tar.xz -C ~/.local/share/icons
```

Then pick it in System Settings > Colors & Themes > Icons. The archive also
holds the matching cursor theme: move `Cocoa-*-Cursors` into `~/.icons` (Plasma's
cursor list reads that folder) and pick it under Pointers. The window
decorations come as a separate `Cocoa-Decorations` archive: extract it into
`~/.local/share/aurorae/themes` and pick Cocoa under Window Decorations. The
Plasma Styles come as `Cocoa-Plasma-Styles`: extract it into
`~/.local/share/plasma/desktoptheme` and pick one under Plasma Style.
`Cocoa-Global-Themes` goes into `~/.local/share/plasma/look-and-feel`; it needs
the other parts installed, plus the matching scheme from `extras/color-schemes`
in `~/.local/share/color-schemes` (`./install.sh` does all of this).
`Cocoa-GTK-Themes` goes into `~/.local/share/themes`; pick one under Application
Style > Configure GNOME/GTK Application Style.

| Folder | Shows up as | Accent |
|---|---|---|
| `Cocoa-Pink` | Cocoa Pink | `#f5c2e7` |
| `Cocoa-Mauve` | Cocoa Mauve | `#cba6f7` |
| `Cocoa-Peach` | Cocoa Peach | `#fab387` |
| `Cocoa-Blue` | Cocoa Blue | `#89b4fa` |
| `Cocoa-Frappe-Mauve`, `Cocoa-Latte-Mauve`, … | Cocoa Frappé Mauve, … | that flavour's colour |
| `Cocoa-Base` | hidden | shared icons; every theme links into it |
| `Cocoa-Macchiato-Base`, `Cocoa-Frappe-Base`, `Cocoa-Latte-Base` | hidden | flavour colours; that flavour's themes link into it |

Every flavour has all 14 accents: Rosewater, Flamingo, Pink, Mauve, Red, Maroon,
Peach, Yellow, Green, Teal, Sky, Sapphire, Blue and Lavender. The archives
already contain the hidden folders a theme needs.

### Build from source

Requirements: Python 3.12+, Pillow, `rsvg-convert` (librsvg).

```bash
./build.py all                          # Mocha Base + Pink, Mauve, Peach, Blue into ./build
./build.py variants --accents teal,sky  # more accents ('all' for all 14)
./build.py variants --flavours latte,frappe --accents mauve      # other flavours ('all')
./install.sh                            # copy every built theme into ~/.local/share/icons
./install.sh mauve frappe-blue          # or: just these, with their bases, cursors, decoration, Plasma Style, Global Theme and GTK theme
./install.sh --gtk4 mauve               # also give GTK 4 / libadwaita apps the Cocoa colours
```

## Features

- **Apps drawn on their originals.** About 140 apps (kitty, Firefox, Chrome,
  Brave, VS Code, Discord, Slack, Telegram, Signal, Spotify, Steam, OBS, GIMP,
  Krita, Blender, VLC, Obsidian, LibreOffice, Zed, Bitwarden, ChatGPT, the KDE
  core apps, the CachyOS tools, ...) keep their
  original icon: its shape (a circle, a square, a shield, or no plate when the
  original has none), its logo and its brand hue mapped to the nearest
  Catppuccin colour, drawn flat on one 64-unit grid (`src/apps.py`). Logos come
  from [Simple Icons](https://simpleicons.org) where it has the exact mark. They
  keep their brand colours in every accent, follow each flavour, and look the
  same at every size (16 px menus and sidebars as well as 64 px launchers).
- **One tile style for the rest.** Other 64px app icons (launcher, dock, Alt+Tab) are a
  Catppuccin surface tile with an accent glyph: about 580 icon names in all, covering
  popular apps like VS Code, Discord, OBS, GIMP, Krita, Blender, VLC, Chrome,
  Obsidian, Signal, Steam and the KDE apps. About 85 glyphs are drawn for this
  theme (Claude, Cider, Zen, Helium, Zed, Ghostty, WezTerm, GIMP, Obsidian,
  Strata, the Craft apps, CachyOS tools, ...); the apps in `src/tile_apps.txt` get their upstream
  one-colour glyph on the same tile. Every glyph is measured and scaled to the
  same visual size. Run `tools/audit.py` to see which of your apps are still on a
  tile.
- **Places and devices.** Drives, discs, phones, cameras, keyboards, printers
  and the other device icons, plus Trash, are the same tile with an accent
  glyph. Bookmarks uses the accent folder with a star.
- **Folder colours.** Dolphin's "Assign folder colour" (Red, Yellow, Orange,
  Green, Cyan, Blue, Violet, Brown, Grey) gives the Cocoa folder with a
  Catppuccin-coloured tab, including the music, downloads, git, … versions.
  Catppuccin has no brown, so Brown uses Maroon.
- **File types.** Documents, spreadsheets, images, audio, video, archives,
  code, fonts and the rest are a dark page whose folded corner and glyph use a
  fixed Catppuccin colour per category (PDF red, spreadsheets green, images
  mauve, ...). 16–24px file icons use the same colours on a small page.
- **Accent everywhere.** Folders, 16/22px glyphs, actions and
  symbolic icons are recoloured per accent (about 9,500 files per variant). The
  oomox highlight blue `#5294e2` becomes Catppuccin Blue, or Sapphire in the
  Blue variant.
- **Battery.** Icons for 0–100% in 10% steps, each with a charging version.
  10% and below is red and 20% is yellow. Power profiles use the same
  icon.
- **Tray and OSD.** Brightness, volume, network, Bluetooth, Easy Effects and
  Cachy-Update use the accent. Kickoff's power and session buttons are plain
  glyphs. The 24px panel icons cover 24–47px requests, so fractional scaling
  never falls back to grey full-colour icons.
- **Toolbars.** About 20 toolbar and menu icons that KDE apps ask for but the
  upstream theme lacked are drawn in the accent glyph style (show/hide
  password, pin, overflow menu, Git commit/diff, Okular's page layouts and
  colour inversion, collapse/expand all, the sleep-block toggle, ...), and
  about 30 more names point at existing icons, so Dolphin, Kate and Okular no
  longer mix in grey Papirus icons.
- **Missing names filled in.** About 30 standard freedesktop symbolic icons were
  missing and are added. 200+ aliases let apps, System Settings pages and
  Plasma widgets find an icon under the name they ask for (`org.kde.dolphin`,
  `brightness-high`, `preferences-desktop-touchpad`, ...).
- **Latte.** The light flavour uses light tiles lit from the top, the deep
  Latte accents and a slightly darker folder body so folders stand out on a
  light desktop.
- **Cursors.** Each accent gets a cursor theme (`Cocoa-Mauve-Cursors`, …):
  the [Catppuccin cursors](https://github.com/catppuccin/cursors) (based on
  Volantes Cursors, GPL-2.0) recoloured to that accent and flavour. 46
  cursors and 74 alternative names, as SVG cursors (sharp at any scale in
  Plasma 6) and Xcursor files at 24–96 px, including 37 px for 1.55 scaling.
- **Window decoration.** An Aurorae theme per flavour (`Cocoa-Decoration`,
  `Cocoa-Latte-Decoration`, …): a 36 px Mantle title bar with tight 3 px top
  corners and a 1 px edge, the title left-aligned after the app icon, and
  buttons drawn as thin glyphs with no shapes. A small plate shows on hover
  (Red for close). Inactive windows step down to Crust and Overlay0.
- **Plasma Style.** One per flavour and accent (`Cocoa-Mauve-Plasma`,
  `Cocoa-Latte-Mauve-Plasma`, …): a solid Mantle panel with a Surface0
  hairline, popups and widgets on Base with Mantle headers and a soft shadow,
  Surface0 plates for selection, and an accent tint on the current list item.
  Task buttons follow Breeze's layout, made quieter: running apps on a faint
  plate with a thin line on the edge away from the screen, the focused one on
  a Surface0 plate with an accent line, and a small accent "+" dot for apps
  with several windows (open tray popups get the same plate and line).
  Sliders have a solid round accent handle. 3 px corners throughout, as the
  decoration. Parts it doesn't draw fall back to Breeze in
  the matching colour scheme, which it bundles.
- **Global Theme.** One per flavour and accent (`Cocoa-Mauve-Global`, …),
  listed as Cocoa Mauve under Global Theme. *Appearance settings* sets the
  colour scheme, Plasma Style, window decoration, icons, cursors and splash
  screen (the application style stays Breeze in the Cocoa colours; wallpaper,
  fonts, the GTK theme, lock screen and login are left alone). *Desktop
  and window layout* adds the Cocoa panel: one 44 px panel at the bottom with
  the launcher, an icons-only task manager (Dolphin, your browser, Konsole,
  Discover, System Settings), the tray and a clock with the date below.
- **Splash screen.** Your operating system's own logo, centred on Base, with
  a thin accent line under it that fills as Plasma starts. The logo is not
  drawn by Cocoa: `install.sh` copies the icon named by `LOGO=` in
  `/etc/os-release` (on CachyOS, the CachyOS logo). Without one, the Plasma
  logo is shown.
- **GTK theme.** One per flavour and accent (`Cocoa-Mauve-GTK`, …). GTK 3 apps
  get the full look: Mantle header bars, flat Surface0 buttons, 3 px corners,
  an accent ring on focused entries, accent suggested buttons, switches,
  checks, sliders and progress bars, and the colour scheme's selection colour
  on selected rows. It is GTK's own Adwaita stylesheet with every colour moved
  onto the Catppuccin palette, plus the Cocoa layer on top. GTK 4 / libadwaita
  apps ignore GTK themes, so they get colours only: `./install.sh --gtk4`
  copies `cocoa.css` into `~/.config/gtk-4.0` and imports it from `gtk.css`
  (it backs up an existing `gtk.css` as `gtk.css.before-cocoa`). Their shapes
  stay libadwaita's. Remove the `@import 'cocoa.css';` line to undo.
- **Lock screen and login.** Not themed by Cocoa. Plasma's own lock screen
  already has the centred layout and picks up the Cocoa colours and Plasma
  Style. For the login screen, use System Settings > Login Screen to copy your
  Plasma settings to it.
- **Fallbacks.** Missing icons come from Papirus-Dark, then breeze-dark, then
  hicolor.

## Colour schemes and selected rows

Icons use fixed accent colours. If the colour scheme's selection colour is the
same as the accent (Catppuccin's own KDE schemes do this), a selected icon
vanishes into the highlight. `extras/color-schemes/` has a scheme for every
flavour and accent (`CocoaMauve`, `CocoaFrappeBlue`, …): the Catppuccin KDE
scheme with a deep version of the accent as selection colour, at least 4.5:1
contrast with the text. Regenerate them with `tools/color-schemes.py`.

```bash
cp extras/color-schemes/*.colors ~/.local/share/color-schemes/
plasma-apply-colorscheme CocoaMauve
```

`FOLLOW_SCHEME` in build.py is an experiment that lets one-colour glyphs follow
the colour scheme instead. Classic Qt lists honour it but Kirigami lists (System
Settings, Plasma pop-ups) don't, so it is off.

## Project layout

```
build.py                 builder: upstream snapshot -> build/Cocoa-{Base,Pink,...,Latte-Base,...}
install.sh               copy built themes into ~/.local/share/icons
src/glyphs.py            hand-drawn glyphs (apps, symbolic, device tiles)
src/apps.py              app icons drawn on their originals
src/sysicons.py          System Settings icons in Cocoa's own style
src/tray.py              tray drawings (Notifications, Cachy-Update) and the pictures for tools/cocoa-tray
src/aliases.tsv          name -> existing icon aliases
src/mime_icons.txt       file-type icon names that get the Cocoa page
src/tile_apps.txt        apps whose upstream glyph gets the tile treatment
src/squircle-template.svg  the 64px tile
src/color-scheme-template.colors  KDE colour scheme template (Mocha)
upstream/                vendored upstream theme snapshot (see upstream/README.md)
upstream/simple-icons/   vendored Simple Icons brand marks (CC0)
upstream/catppuccin-cursors/  vendored Catppuccin cursors (GPL-2.0), recoloured per accent
src/decoration.py        the Aurorae window decoration generator
src/plasmastyle.py       the Plasma Style generator
src/globaltheme.py       the Global Theme generator
src/gtk.py               the GTK theme generator (GTK 3 theme, libadwaita colours)
upstream/adwaita-gtk3/   vendored GTK 3 Adwaita stylesheet (LGPL-2.1-or-later), recoloured by src/gtk.py
extras/color-schemes/    matching KDE colour schemes (56)
tools/audit.py           lists installed apps by style (original, tile, missing)
tools/sheet.py           renders review sheets (apps, devices, folders, ...) into docs/sheets
tools/qtcheck.py         draws every icon with Qt (Plasma) and librsvg (GTK) and flags differences
tools/color-schemes.py   writes extras/color-schemes
tools/preview.py         renders docs/preview.png from ./build
tools/package.sh         packs ./build into release archives in ./dist
tools/cocoa-tray         optional: swaps Cocoa tray pictures into Claude, Mullvad VPN and XDM (sudo)
.github/workflows/       CI build; a pushed v* tag publishes a release
build/, dist/, docs/sheets/  output (git-ignored)
```

`./build.py` refuses an upstream copy whose symlinks were flattened into text
files. It only ever deletes folders that carry its `.icon-theme-build` marker.

## Releasing

1. Add a `## X.Y.Z (date)` section at the top of [CHANGELOG.md](CHANGELOG.md).
2. Commit, then tag and push: `git tag vX.Y.Z && git push origin main vX.Y.Z`.
3. GitHub Actions builds all 14 accents in all four flavours and publishes the
   release with the archives and that changelog section.

## Limits

- An icon theme can't restyle tray icons that apps send as raw images (Mullvad
  VPN, XDM, AmneziaVPN, Claude, Cider, Telegram, Viber). Steam ships its own tray
  images. `tools/cocoa-tray` covers Claude, Mullvad VPN and XDM; Telegram uses
  the theme's icon with Settings > Advanced > Monochrome icon turned on.
- New app glyphs are simplified geometric versions in the theme's style, not
  exact brand logos.
- Plasma paints icons requested with a `-symbolic` name in the text colour, so
  Kickoff's category list (Development, Games, …) is white rather than accent.
  The names come from the system menu files, not the icon theme.

## License

GPL-3.0, inherited from Suru++ and the themes it builds on; see
[LICENSE](LICENSE) and [CREDITS.md](CREDITS.md). The cursor themes are the
Catppuccin cursors and stay under their own GPL-2.0 licence
(`upstream/catppuccin-cursors/LICENSE`, copied into every cursor theme). Catppuccin colours are from
the MIT-licensed [Catppuccin palette](https://github.com/catppuccin/palette).
