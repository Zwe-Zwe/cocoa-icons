# Upstream source snapshot

`Catppuccin-Mocha.tar.xz` is the icon theme this project is built from: an
[oomox](https://github.com/themix-project/oomox)-generated recolour of the
**Suru++** icon theme in Catppuccin Mocha colours (internal name
`oomox-Catppuccin-Mocha`, accent `#cba6f7`).

It is vendored so the build never depends on a copy installed on one machine.
`./build.py` unpacks it into `build/.upstream/` automatically.

- sha256: `19945adf4fc5427d8e675fb71330837e74f3017e899ffd8e6da9a1ac3324e43f`
- 13,448 files and 18,814 symlinks; real symlinks are preserved in the archive
  (a copy that flattened them into text files is rejected by the build).
- Licence: GPL-3.0 (Suru++ and the works it builds on; see `../CREDITS.md`).

To replace it with a newer upstream copy:

```bash
tar -C ~/.local/share/icons --sort=name --owner=0 --group=0 --numeric-owner \
    --mtime=2026-01-01 -cf - Catppuccin-Mocha | xz -9e -T0 > upstream/Catppuccin-Mocha.tar.xz
```

## `cachyos/`

CachyOS's own icons, copied unchanged from the installed packages and embedded
as they are by `src/apps.py`: `org.cachyos.hello.svg` (cachyos-hello) and
`cachy-update-blue.svg` (cachy-update), both GPL-3.0-or-later. See `../CREDITS.md`.

## `storyteller/`

The Craft apps' own icons (ArtCraft, Craft Anything, DeckCraft, GridCraft,
PdfCraft, WordCraft and MailCraft), copied unchanged from the installed packages.
`src/apps.py` draws them on their own shapes with the colours swapped for
Catppuccin ones. All MIT OR Apache-2.0. See `../CREDITS.md`.

## `adwaita-gtk3/`

The Adwaita stylesheet built into GTK 3.24.52 (`gtk-contained.css`,
`gtk-contained-dark.css`), extracted unchanged with
`gresource extract /usr/lib/libgtk-3.so.0 /org/gtk/libgtk/theme/Adwaita/<file>`.
`src/gtk.py` recolours it and points its `assets/` images back at GTK's own
resources. LGPL-2.1-or-later. See `../CREDITS.md`.
