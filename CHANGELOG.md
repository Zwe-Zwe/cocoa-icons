# Changelog

Release notes for each version. The text under a version heading becomes
the GitHub release notes when that version is tagged (`v1.0.0` → `## 1.0.0`).

## 1.1.0 (2026-11-30)

More apps get the Cocoa tile: about 570 icon names now, up from about 270.

- ~120 popular apps now use their upstream one-colour glyph on a Mocha tile: VS
  Code, Discord, OBS, Krita, Inkscape, Blender, Audacity, VLC, Chrome, Brave,
  Vivaldi, Signal, Slack, KeePassXC, Lutris, JetBrains IDEs, Kodi, the KDE apps
  and more.
- New hand-drawn glyphs: GIMP, Obsidian, WezTerm, foot, Logseq, Notion, Edge,
  Teams for Linux, Proton VPN, Proton Pass, Rnote, Tauon, Yazi, Amberol and
  Resonance.
- ~45 aliases for alternative app IDs (Flatpak and KDE names such as
  `org.kde.kate`, `com.usebottles.bottles`, `io.mpv.Mpv`, `dev.vencord.Vesktop`).
- `tools/audit.py` lists installed apps that don't have a Cocoa tile yet.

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
