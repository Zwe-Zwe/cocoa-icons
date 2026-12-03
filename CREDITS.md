# Credits

This theme is a derivative work and is distributed under the **GNU GPL v3**
(see `LICENSE`), like the icon set it is built from.

## Upstream icon theme (`upstream/Catppuccin-Mocha.tar.xz`)

An [oomox](https://github.com/themix-project/oomox) recolour of **Suru++**,
whose own credits (from its `index.theme`) are:

- FreeDesktop Suru icon set: Sam Hewitt, GPL-3.0
- Original Suru icon set and concept: Matthieu James and the Canonical Design Team
- Suru++ core developers: Andrea Bonanni (original author), Gustavo Costa
- Device icons inspired by La Capitaine (Keefer Rourke), GPL-3.0 / MIT
- Emoji icons derived from Twemoji (Twitter), MIT
- Mimetype icons based on Numix (Numix Team), GPL-3.0
- Device, place and several app icons inspired by Papirus (Alexey Varfolomeev), GPL-3.0
- Numberless icons from Gravit Designer, GPL-3.0 / MIT

## Colours

- Palette: [Catppuccin](https://github.com/catppuccin/palette) Mocha,
  Macchiato and Frappé, MIT.
- `src/color-scheme-template.colors` and the schemes generated from it in
  `extras/color-schemes/` are modified copies of the Catppuccin KDE colour
  schemes ([catppuccin/kde](https://github.com/catppuccin/kde), MIT); the
  selection colours differ.

## Cursors (`upstream/catppuccin-cursors/`)

The cursor themes are the [Catppuccin cursors](https://github.com/catppuccin/cursors),
recoloured per accent and flavour by `build.py`. They are based on
**Volantes Cursors** by Alexey Varfolomeev and licensed **GPL-2.0**; they stay
a separate component under that licence (`upstream/catppuccin-cursors/LICENSE`,
copied into every built cursor theme). Authors: see
`upstream/catppuccin-cursors/AUTHORS`.

## Brand marks (`upstream/simple-icons/`)

Many app icons (Steam, Zed, Firefox, Chrome, Discord, Slack, Signal, GIMP, Krita,
Blender, VLC, Obsidian, LibreOffice, OBS Studio and others; see
`upstream/simple-icons/`)
are drawn on the one-colour marks from [Simple Icons](https://simpleicons.org),
released under **CC0 1.0**. The logos remain trademarks of their owners and are
used only to show which app an icon opens.

## Craft app artwork (`upstream/storyteller/`)

The ArtCraft, Craft Anything, DeckCraft, GridCraft, PdfCraft, WordCraft
(getartcraft.com) and MailCraft icons are drawn on the apps' own artwork,
recoloured to the Catppuccin palette. Released under **MIT OR Apache-2.0**.

## CachyOS artwork (`upstream/cachyos/`)

The CachyOS Hello and Cachy-Update icons are CachyOS's own artwork, used
unchanged: `org.cachyos.hello.svg` from
[CachyOS Welcome](https://github.com/cachyos/cachyos-welcome) and
`cachy-update-blue.svg` from [cachy-update](https://github.com/CachyOS/cachy-update),
both **GPL-3.0-or-later**. The one-colour CachyOS glyphs (16 px, tray, symbolic)
use the exact outline and circles of that logo. The CachyOS name and logo belong
to the CachyOS project.

## GTK 3 Adwaita stylesheet (`upstream/adwaita-gtk3/`)

The GTK themes are built on the Adwaita stylesheet shipped inside GTK 3.24
(`gtk-contained.css` and `gtk-contained-dark.css`, extracted unchanged from
libgtk-3), **LGPL-2.1-or-later**, by the GTK and GNOME teams. `src/gtk.py`
recolours it to Catppuccin and adds the Cocoa layer; the built `gtk.css` files
stay under that licence.

This project is not affiliated with or endorsed by the Catppuccin organisation.

## New in this project

App, device, battery and status glyphs in `src/glyphs.py`, the alias table,
the build and install scripts. App glyphs are simplified geometric marks drawn
to evoke each app's own logo; app names and logos belong to their owners.
