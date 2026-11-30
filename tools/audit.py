#!/usr/bin/env python3
"""List app icons that aren't drawn in the Cocoa style yet.

  tools/audit.py                  apps installed on this system (.desktop files)
  tools/audit.py --names FILE     icon names from FILE (one per line, # comments)
  tools/audit.py --tileable       print only names that can join src/tile_apps.txt

Reads the built themes in ./build (run ./build.py all first). Each name is:
  original    drawn on its original icon (src/apps.py)
  tile        a Cocoa accent tile (could move to src/apps.py)
  tileable    upstream has a one-colour glyph: add the name to src/tile_apps.txt
  draw        the theme has a full-colour icon but no usable glyph: needs a glyph
              in src/glyphs.py
  missing     the theme has no icon at all (falls back to Papirus/breeze)
"""
import argparse, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
import build  # noqa: E402

DESKTOP_DIRS = ["/usr/share/applications", "/usr/local/share/applications",
                "~/.local/share/applications", "/var/lib/flatpak/exports/share/applications",
                "~/.local/share/flatpak/exports/share/applications"]


def installed_icons():
    names = set()
    for d in DESKTOP_DIRS:
        for f in glob.glob(os.path.join(os.path.expanduser(d), "**", "*.desktop"), recursive=True):
            entry, icon, hidden = False, None, False
            for line in open(f, encoding="utf-8", errors="ignore"):
                line = line.strip()
                if line.startswith("["):
                    entry = line == "[Desktop Entry]"
                elif entry and line.startswith("Icon="):
                    icon = line[5:].strip()
                elif entry and line in ("NoDisplay=true", "Hidden=true"):
                    hidden = True
            if icon and not hidden and "/" not in icon:
                names.add(icon.removesuffix(".svg").removesuffix(".png"))
    return names


def is_tile(path):
    s = open(os.path.realpath(path), encoding="utf-8", errors="ignore").read()
    return build.TILE_MARK in s


def is_original(path):
    s = open(os.path.realpath(path), encoding="utf-8", errors="ignore").read(400)
    return 'id="cocoa-app"' in s


def status(name, base, accent):
    p64 = os.path.join(accent, "apps", "64", name + ".svg")
    if os.path.exists(p64) and is_original(p64):
        return "original"
    if os.path.exists(p64) and is_tile(p64):
        return "tile"
    p16 = os.path.join(base, "apps", "16", name + ".svg")
    if os.path.exists(p16):
        s = open(os.path.realpath(p16), encoding="utf-8", errors="ignore").read()
        if build.tile_glyph(s) is not None:
            return "tileable"
    if os.path.exists(p64) or os.path.exists(p16):
        return "draw"
    return "missing"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--names", help="file with icon names (default: installed apps)")
    ap.add_argument("--accent", default="mauve")
    ap.add_argument("--tileable", action="store_true", help="print only tileable names")
    a = ap.parse_args()
    base = os.path.join(build.OUT, build.BASE)
    accent = os.path.join(build.OUT, f"{build.PREFIX}-{a.accent.capitalize()}")
    if not (os.path.isdir(base) and os.path.isdir(accent)):
        sys.exit("build the themes first: ./build.py all")
    if a.names:
        names = [l.split("#")[0].strip() for l in open(a.names, encoding="utf-8")]
        names = list(dict.fromkeys(n for n in names if n))
    else:
        names = sorted(installed_icons(), key=str.lower)

    groups = {}
    for n in names:
        groups.setdefault(status(n, base, accent), []).append(n)
    if a.tileable:
        print("\n".join(groups.get("tileable", [])))
        return
    for k in ("tile", "tileable", "draw", "missing", "original"):
        if groups.get(k):
            print(f"{k} ({len(groups[k])}):")
            print("  " + "\n  ".join(groups[k]) if k != "original" else "  " + ", ".join(groups[k]))


if __name__ == "__main__":
    main()
