# Cocoa

An icon theme for KDE Plasma in the [Catppuccin](https://catppuccin.com) Mocha
palette. Every app icon is a dark Mocha tile with an accent glyph, the tray
follows the accent, and the battery icon shows the real level. Pick one of the
four default accents, or build any of the 14 Mocha accents.

![preview](docs/preview.png)

> Not an official Catppuccin project. It is built on an oomox recolour of
> Suru++ (GPL-3.0); see [CREDITS.md](CREDITS.md).

## Install

Requirements: Python 3.10+, Pillow, `rsvg-convert` (librsvg).

```bash
./build.py all          # builds Base + Pink, Mauve, Peach, Blue into ./build
./install.sh            # copies them into ~/.local/share/icons
./install.sh mauve      # or: Base + one accent only
```

Then pick it in System Settings > Colors & Themes > Icons.

| Folder | Shows up as | Accent |
|---|---|---|
| `Cocoa-Pink` | Cocoa Pink | `#f5c2e7` |
| `Cocoa-Mauve` | Cocoa Mauve | `#cba6f7` |
| `Cocoa-Peach` | Cocoa Peach | `#fab387` |
| `Cocoa-Blue` | Cocoa Blue | `#89b4fa` |
| `Cocoa-Base` | hidden | shared icons; every accent links into it |

Other accents (rosewater, flamingo, red, maroon, yellow, green, teal, sky,
sapphire, lavender):

```bash
./build.py variants --accents lavender,teal
./build.py variants --accents all
```

## Features

- **One app icon style.** 64px app icons (launcher, dock, Alt+Tab) are a Mocha
  surface tile with an accent glyph. There are about 50 glyphs drawn for this
  theme (Claude, Cider, Zen, Helium, Zed, Ghostty, CachyOS tools, LocalSend, ...).
  The apps listed in `src/tile_apps.txt` get their upstream one-colour glyph
  placed on the same tile.
- **Accent everywhere.** Folders, 16/22px glyphs, panel and tray icons, actions and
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
- **Missing names filled in.** About 30 standard freedesktop symbolic icons were
  missing and are added. 200+ aliases let apps, System Settings pages and
  Plasma widgets find an icon under the name they ask for (`org.kde.dolphin`,
  `brightness-high`, `preferences-desktop-touchpad`, ...).
- **Fallbacks.** Missing icons come from Papirus-Dark, then breeze-dark, then
  hicolor.

## Selected rows

Icons use fixed accent colours. If the colour scheme's selection colour is the
same as the accent (Catppuccin's own KDE schemes do this), a selected icon
vanishes into the highlight. `extras/color-schemes/CatppuccinMochaMauveDeep.colors`
is the Catppuccin Mauve scheme with a deep mauve selection (`#6c5b88`) and light
text:

```bash
cp extras/color-schemes/*.colors ~/.local/share/color-schemes/
plasma-apply-colorscheme CatppuccinMochaMauveDeep
```

`FOLLOW_SCHEME` in build.py is an experiment that lets one-colour glyphs follow
the colour scheme instead. Classic Qt lists honour it but Kirigami lists (System
Settings, Plasma pop-ups) don't, so it is off.

## Project layout

```
build.py                 builder: upstream snapshot -> build/<theme>-{Base,Pink,...}
install.sh               copy built themes into ~/.local/share/icons
src/glyphs.py            hand-drawn glyphs (apps, symbolic, device tiles)
src/aliases.tsv          name -> existing icon aliases
src/tile_apps.txt        apps whose upstream glyph gets the tile treatment
src/squircle-template.svg  the 64px tile
upstream/                vendored upstream theme snapshot (see upstream/README.md)
extras/color-schemes/    matching KDE colour scheme
tools/preview.py         renders docs/preview.png from ./build
build/                   output (git-ignored)
```

`./build.py` refuses an upstream copy whose symlinks were flattened into text
files. It only ever deletes folders that carry its `.icon-theme-build` marker.

## Limits

- An icon theme can't restyle tray icons that apps send as raw images (Mullvad
  VPN, XDM, AmneziaVPN, Claude, Cider). Steam ships its own tray images.
- New app glyphs are simplified geometric versions in the theme's style, not
  exact brand logos.

## License

GPL-3.0, inherited from Suru++ and the themes it builds on; see
[LICENSE](LICENSE) and [CREDITS.md](CREDITS.md). Catppuccin colours are from
the MIT-licensed [Catppuccin palette](https://github.com/catppuccin/palette).
