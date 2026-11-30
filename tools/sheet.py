#!/usr/bin/env python3
"""Render a review sheet: every icon of one kind from a built theme on one image.

  tools/sheet.py apps                     all Cocoa app tiles (apps/64)
  tools/sheet.py devices places folders   several groups, one sheet each
  tools/sheet.py files --size 16          file-type icons at 16px
  tools/sheet.py tray                     panel/tray icons
  tools/sheet.py actions                  common toolbar icons (actions/22, drawn at 44px)
  tools/sheet.py cursors                  the Cocoa cursors (from src/cursors.py, in the theme's accent)
  tools/sheet.py --names list.txt         icon names from a file (searched in all groups)
  tools/sheet.py all                      every group

Options: --theme Cocoa-Frappe-Blue (default Cocoa-Mauve), --size N, --out DIR
(default docs/sheets, git-ignored). Sheets are written as <group>.png.
"""
import argparse, glob, io, os, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "src"))
import build  # noqa: E402

# group -> (folder in the theme, default size, filter on the resolved file)
GROUPS = {
    "apps":    ("apps/64", 64, "tile"),
    "devices": ("devices/64", 64, None),
    "places":  ("places/64", 64, "places"),
    "folders": ("places/64", 64, "folders"),
    "files":   ("mimetypes/64", 64, "pages"),
    "tray":    ("panel/24", 32, None),
    "actions": ("actions/22", 44, "toolbar"),
}
FOLDER_KINDS = ["folder"] + [f"folder-{c}" for c in build.FOLDER_COLOURS]
PLACES = ["user-home", "user-desktop", "folder-documents", "folder-download", "folder-music",
          "folder-pictures", "folder-videos", "folder-templates", "folder-publicshare", "folder-remote",
          "folder-cloud", "network-workgroup", "user-trash", "user-trash-full", "bookmarks"]
# icons KDE apps (Dolphin, Kate, Okular, Gwenview, ...) put in toolbars and menus
TOOLBAR = """go-previous go-next go-up go-down go-home go-first go-last go-jump view-refresh process-stop
view-list-icons view-list-details view-list-tree view-split-left-right view-split-top-bottom view-preview
view-sidetree view-sidebar view-filter view-sort view-fullscreen view-restore view-hidden
edit-find edit-find-replace edit-copy edit-cut edit-paste edit-undo edit-redo edit-delete edit-clear
edit-select-all edit-rename document-new document-open document-open-recent document-save document-save-as
document-close document-print document-print-preview document-properties document-edit document-export
document-import document-share document-revert folder-new tab-new tab-close window-new window-close
list-add list-remove application-menu configure settings-configure help-contents help-about
zoom-in zoom-out zoom-original zoom-fit-best zoom-fit-width object-rotate-left object-rotate-right
object-flip-horizontal object-flip-vertical format-text-bold format-text-italic format-text-underline
format-justify-left format-justify-center format-justify-right format-indent-more format-list-unordered
bookmark-new bookmarks-organize media-playback-start media-playback-pause media-skip-forward
media-skip-backward mail-send mail-reply-sender mail-forward im-user system-search utilities-terminal
dialog-ok dialog-cancel dialog-close password-show-on password-show-off draw-freehand draw-text
insert-image insert-link insert-table crop transform-move selection-mode-symbolic""".split()


def font(size):
    for f in ("/usr/share/fonts/inter/Inter.ttc", "/usr/share/fonts/TTF/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def render(path, size):
    png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), os.path.realpath(path)],
                         capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA") if png else None


def names_for(theme, group):
    folder, _, kind = GROUPS[group]
    d = os.path.join(theme, folder)
    if kind == "folders":
        return [n for n in FOLDER_KINDS if os.path.exists(os.path.join(d, n + ".svg"))]
    if kind == "places":
        return [n for n in PLACES if os.path.exists(os.path.join(d, n + ".svg"))]
    if kind == "toolbar":
        return [n for n in TOOLBAR if os.path.exists(os.path.join(d, n + ".svg"))]
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(d, "*.svg")))
    if kind == "tile":
        def tile(n):
            s = open(os.path.realpath(os.path.join(d, n + ".svg")), encoding="utf-8", errors="ignore").read()
            return build.TILE_MARK in s
        # one entry per distinct image: aliases of the same file are listed once
        seen, out = set(), []
        for n in names:
            r = os.path.realpath(os.path.join(d, n + ".svg"))
            if r not in seen and tile(n):
                seen.add(r); out.append(n)
        return out
    if kind == "pages":
        return sorted(n for n in names if n.startswith("x-cocoa-page-"))
    seen, out = set(), []
    for n in names:
        r = os.path.realpath(os.path.join(d, n + ".svg"))
        if r not in seen and os.path.exists(r):
            seen.add(r); out.append(n)
    return out


def sheet(theme, title, items, size, out):
    cols = max(1, min(12, 1200 // (size + 56)))
    cell_w, cell_h = size + 56, size + 40
    rows = (len(items) + cols - 1) // cols
    bg = "#1e1e2e"
    for fl, fd in build.FLAVOUR_DIRS.items():
        if fd and f"-{fd}-" in os.path.basename(theme):
            bg = build.PALETTES[fl]["base"]
    img = Image.new("RGB", (cols * cell_w, rows * cell_h + 44), bg)
    d = ImageDraw.Draw(img)
    fg, sub = "#cdd6f4", "#a6adc8"
    for fl, fd in build.FLAVOUR_DIRS.items():
        if fd and f"-{fd}-" in os.path.basename(theme):
            fg, sub = build.PALETTES[fl]["text"], build.PALETTES[fl]["subtext0"]
    d.text((10, 10), f"{os.path.basename(theme)}: {title} ({len(items)})", fill=fg, font=font(18))
    small = font(10)
    for i, (path, label) in enumerate(items):
        x, y = (i % cols) * cell_w, (i // cols) * cell_h + 44
        im = render(path, size) if path and os.path.exists(path) else None
        if im:
            img.paste(im, (x + (cell_w - size) // 2, y + 4), im)
        else:
            d.text((x + 10, y + size // 2), "missing", fill="#f38ba8", font=small)
        d.text((x + 4, y + size + 10), label[:(cell_w // 6)], fill=sub, font=small)
    img.save(out)
    print("wrote", os.path.relpath(out, ROOT), f"({len(items)} icons)")


def cursor_sheet(theme, size, out):
    """every cursor file, first frame, rendered straight from src/cursors.py."""
    import tempfile
    import cursors
    name = os.path.basename(theme)
    fl = next((f for f, d in build.FLAVOUR_DIRS.items() if d and f"-{d}-" in name), "mocha")
    acc = next((a for a in build.MOCHA if name.endswith("-" + a.capitalize())), "mauve")
    pal = build.PALETTES[fl]
    table = cursors.cursors(pal[acc], pal["red"], pal["crust"])
    items = []
    tmp = tempfile.mkdtemp()
    for n, (_, frames) in table.items():
        p = os.path.join(tmp, n + ".svg")
        open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
                           f'<defs>{cursors.SHADOW}</defs><g filter="url(#sh)">{frames[0]}</g></svg>')
        items.append((p, n))
    sheet(theme, "cursors", items, size, out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("groups", nargs="*", help=f"{', '.join(GROUPS)}, cursors or all")
    ap.add_argument("--names", help="file with icon names, one per line")
    ap.add_argument("--theme", default=f"{build.PREFIX}-Mauve")
    ap.add_argument("--size", type=int)
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "sheets"))
    a = ap.parse_args()
    theme = os.path.join(build.OUT, a.theme)
    if not os.path.isdir(theme):
        sys.exit(f"not built: {a.theme} (see ./build.py --help)")
    os.makedirs(a.out, exist_ok=True)
    groups = list(GROUPS) + ["cursors"] if "all" in a.groups else a.groups
    if not groups and not a.names:
        ap.error("give a group or --names")
    if "cursors" in groups:
        groups = [g for g in groups if g != "cursors"]
        cursor_sheet(theme, a.size or 48, os.path.join(a.out, "cursors.png"))
    for g in groups:
        if g not in GROUPS:
            ap.error(f"unknown group {g}")
        folder, size, _ = GROUPS[g]
        size = a.size or size
        if g == "files" and size <= 24:
            folder = "mimetypes/16"
        items = [(os.path.join(theme, folder, n + ".svg"), n.removeprefix("x-cocoa-page-"))
                 for n in names_for(theme, g)]
        sheet(theme, g, items, size, os.path.join(a.out, f"{g}.png"))
    if a.names:
        names = [l.split("#")[0].strip() for l in open(a.names, encoding="utf-8")]
        items = []
        for n in filter(None, names):
            hit = next((os.path.join(theme, GROUPS[g][0], n + ".svg") for g in GROUPS
                        if os.path.exists(os.path.join(theme, GROUPS[g][0], n + ".svg"))), None)
            items.append((hit, n))
        sheet(theme, os.path.basename(a.names), items, a.size or 64,
              os.path.join(a.out, os.path.splitext(os.path.basename(a.names))[0] + ".png"))


if __name__ == "__main__":
    main()
