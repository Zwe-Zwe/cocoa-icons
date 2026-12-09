# Changelog

Release notes for each version. The text under a version heading becomes
the GitHub release notes when that version is tagged (`v1.0.0` → `## 1.0.0`).

## 1.1.0 (2026-12-09)

Cocoa grows from an icon theme into a full Plasma look: 156 apps drawn on
their own originals, three more flavours, System Settings icons in Cocoa's own
style, tray glyphs that follow the panel, and a matching colour scheme,
cursor theme, window decoration, Plasma Style, Global Theme, GTK theme and
splash screen for every flavour and accent.

- ~120 popular apps now use their upstream one-colour glyph on a Mocha tile: VS
  Code, Discord, OBS, Krita, Inkscape, Blender, Audacity, VLC, Chrome, Brave,
  Vivaldi, Signal, Slack, KeePassXC, Lutris, JetBrains IDEs, Kodi, the KDE apps
  and more.
- New hand-drawn glyphs: GIMP, Obsidian, WezTerm, foot, Logseq, Notion, Edge,
  Teams for Linux, Proton VPN, Proton Pass, Rnote, Tauon, Yazi, Amberol and
  Resonance, Strata, the Storyteller Craft apps (ArtCraft, Craft Anything,
  DeckCraft, GridCraft, PdfCraft, WordCraft) and Mailcraft.
- ~45 aliases for alternative app IDs (Flatpak and KDE names such as
  `org.kde.kate`, `com.usebottles.bottles`, `io.mpv.Mpv`, `dev.vencord.Vesktop`).
- Toolbar icons: ~20 new action glyphs and ~30 aliases for names KDE apps ask
  for that fell back to Papirus (password eye, pin, overflow menu, Git
  commit/diff, Okular page layouts, collapse/expand all, sleep block, ...).
- `tools/audit.py` lists installed apps that don't have a Cocoa tile yet;
  `tools/sheet.py` renders review sheets, attached to every CI run.
- Every tile glyph is measured and scaled to the same visual size, so small
  glyphs (Obsidian, foot, KRDC, Deluge) no longer look shrunken.
- Plasma: tricolour app icons (Chrome, Slack, OnlyOffice, CMake, Viber, Waydroid)
  no longer show on a black square, and keep all their colours; the compiz, Qt,
  scanner, Mumble, CrossOver and Vim glyphs no longer draw blank or oversized.
  `tools/qtcheck.py` draws every icon with Qt and librsvg and flags any
  difference; CI runs it on every push.
- The Craft apps are redrawn on their own artwork in Catppuccin colours: the
  ArtCraft "A", Craft Anything's raven, PdfCraft's engraved lion, DeckCraft,
  GridCraft, WordCraft and MailCraft. PdfCraft's lion, too large for Plasma to
  draw in one piece, is split so Plasma shows it in full.
- More apps on their originals: Exodus, calibre's E-book editor and viewer,
  Camera, Emoji Selector, nvtop, the Qt V4L2 tools and Kingdom Come:
  Deliverance; Android Studio installed by JetBrains Toolbox uses the Android
  Studio drawing.
- System Settings icons have their own Cocoa look: each settings group gets a
  Catppuccin colour, drawn as a line glyph on a soft tinted square (Appearance
  mauve, Input peach, Devices teal, Network sapphire, Windows blue, Search
  lavender, Security green, Power yellow, System sky, Region flamingo, Help
  pink). 71 glyphs cover 120 icon names: every sidebar category and page, plus
  KRunner, About this System, Day-Night Cycle and Legacy X11 (`src/sysicons.py`).
  App icons stay on their originals, and other icons that only linked to a
  settings icon keep the drawing they had.
- Panel and tray glyphs take the panel's text colour (light on a dark panel,
  dark on a light one) instead of the accent, so they no longer sit
  purple-on-purple; the accent stays for app toolbars and symbolic icons. New
  tray drawings for the Notifications bell (idle, unread with a peach dot, do
  not disturb), Cachy-Update (the CachyOS C with a green check or a red update
  badge, yellow in colour-blind mode), Easy Effects, Klipper and Show Desktop
  (`src/tray.py`).
- `tools/cocoa-tray` (optional): Claude, Mullvad VPN and XDM load their tray
  picture from their own files, so no icon theme reaches them. The tool
  renders Cocoa versions (Mullvad keeps red to green for disconnected to
  connected), swaps them in with `sudo`, keeps the originals and adds a pacman
  hook so updates get them again; `sudo cocoa-tray uninstall` puts everything
  back.
- Antigravity (its flared arch, warm to cool, on a paper square) and WeChat (two
  chat bubbles on a green square) are drawn on their originals.
- The Claude desktop app is drawn on its original icon: the cream mark (Simple
  Icons) on a terracotta square, in each flavour's peach.
- CachyOS: the Hello and Cachy-Update app icons are now CachyOS's original
  artwork, unchanged, and the one-colour CachyOS glyphs (menus, tray, symbolic)
  use the logo's exact outline instead of a redrawn C.
- Folder colours: Dolphin's "Assign folder colour" gives the Cocoa folder with a
  Catppuccin-coloured tab (Brown uses Maroon) instead of loud full-colour folders.
- File types: file icons are dark pages with a Catppuccin category colour on the
  fold and glyph, at 16–24px too (Dolphin's details view), for ~1,100 MIME names.
- Devices and Trash: the 94 device icons (drives, discs, phones, input devices,
  printers, ...) and Trash are Cocoa tiles; Bookmarks uses the accent folder.
- Macchiato, Frappé and the light Latte flavour, each with all 14 accents
  (`--flavours`). Latte has light tiles and a darker folder body.
- A matching KDE colour scheme for every flavour and accent (56), generated by
  `tools/color-schemes.py`; `CocoaMauve` replaces `CatppuccinMochaMauveDeep`
  (same colours).
- Cursors: a cursor theme for every flavour and accent (`Cocoa-Mauve-Cursors`,
  …), the Catppuccin cursors (Volantes-based, GPL-2.0) recoloured by the build:
  46 cursors and 74 alternative names, SVG cursors plus Xcursor files at
  24–96 px. Built with the icons, bundled in each archive, installed to `~/.icons`.
- App icons drawn on their originals: 156 apps (the popular ones and nearly
  every app installed on the author's system) keep their
  own icon (shape, logo, brand hue in Catppuccin colours, no tile unless the
  original has one), generated per flavour by `src/apps.py`; Simple Icons marks
  (CC0) vendored in `upstream/simple-icons/`. The same drawings serve 16 px and
  22 px, so apps look alike in menus, sidebars and launchers. `tools/audit.py`
  reports which installed apps are drawn on their originals.
- Window decoration: an Aurorae theme per flavour (`Cocoa-Decoration`, …) with
  glyph-only buttons and a hover plate, generated by `src/decoration.py`,
  installed to `~/.local/share/aurorae/themes` and packed as
  `Cocoa-Decorations-<version>.tar.xz` (`--no-decoration` skips it).
- Plasma Style ("Plate") per flavour and accent (`Cocoa-Mauve-Plasma`, …):
  Mantle panel with a hairline, Base popups with Mantle headers, Surface0
  selection plates, task buttons with an accent bar for the active window and
  solid round slider handles, all with 3 px corners. Generated by
  `src/plasmastyle.py`, installed to `~/.local/share/plasma/desktoptheme` and
  packed as `Cocoa-Plasma-Styles-<version>.tar.xz` (`--no-plasma` skips it).
- Global Theme per flavour and accent (`Cocoa-Mauve-Global`, …): sets the
  colour scheme, Plasma Style, decoration, icons, cursors and splash in one click, with
  an optional Cocoa panel layout. Generated by `src/globaltheme.py`, installed
  to `~/.local/share/plasma/look-and-feel` with its colour scheme, packed as
  `Cocoa-Global-Themes-<version>.tar.xz` (`--no-global` skips it).
- Places: Desktop is now a Cocoa folder with a monitor glyph, and Dolphin no longer
  shows a page for Home or the old blue monitor for Desktop (stray copies of those
  names in the file-type and app folders won the lookup).
- Panels: apps with a Cocoa tile now show the full tile at 22 px too (the size
  panels ask for at common scales) instead of a bare glyph; every other icon,
  such as the System Settings sidebar, keeps its 22 px Cocoa glyph.
- Fixed upstream links that let GTK show a plain folder for Dolphin's app icon.
- GTK theme per flavour and accent (`Cocoa-Mauve-GTK`, …): GTK 3 apps get Mantle
  header bars, flat buttons, 3 px corners, accent controls and the scheme's
  selection colour; `install.sh --gtk4` gives GTK 4 / libadwaita apps the Cocoa
  colours.
- Splash screen, part of each Global Theme: the operating system's own logo
  (from `LOGO=` in `/etc/os-release`, copied by `install.sh`) over a thin
  accent line that fills smoothly in one clean 0–100% cycle as Plasma starts
  (staggered logo/track entrance, stall-free drift between stages, leading-tip
  glow and a single completion sheen before fading out); the Plasma logo when
  there is none.
- Panel task buttons follow Breeze's layout, made quieter: every running app
  sits on a faint plate with a 2 px line on the edge away from the screen (grey
  when running, the accent on a Surface0 plate when focused, dimmer and
  plate-less when minimised, peach for attention). Apps with several windows
  get a small accent dot with a "+" cut in under the icon (Plasma's
  group-expander overlay), which never reads as a window count. Open tray
  popups get a translucent plate with the same accent line.
- Colour schemes aligned with the decoration and Plasma Style: the selection
  colour now keeps at least 4.5:1 with the text (was 4:1), secondary text is
  Subtext1 (Latte's Subtext0 fell below 4.5:1), and the window-manager title
  colour is Mantle, as the decoration. The Plasma Style takes its selected-item
  colour from the scheme, and its tooltips are Base with a hairline, as in apps.
- `install.sh` accepts flavour themes (`./install.sh frappe-mauve`) and installs
  the bases they need.

## 1.0.0 (2026-11-30)

First release.

- 14 accents from the Catppuccin Mocha palette (Pink, Mauve, Peach and Blue are
  built by default), sharing one hidden Base theme.
- One app icon style: dark Mocha tiles with an accent glyph, for ~50 hand-drawn
  apps and ~110 more using their one-colour upstream glyph.
- Battery icons that show the real level in 10% steps, with charging versions,
  a yellow 20% and a red 10% and below.
- Accent-coloured tray and OSD icons (volume, brightness, network, Bluetooth,
  Easy Effects, Cachy-Update) and plain glyphs for Kickoff's power buttons.
- Even icon sizes in the panel and no grey fallbacks at fractional scaling.
- ~30 missing freedesktop symbolic icons and 200+ aliases for KDE apps, System
  Settings pages and Plasma widgets.
- `CatppuccinMochaMauveDeep` colour scheme so selected rows keep their icons
  visible.
