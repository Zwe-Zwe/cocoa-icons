#!/usr/bin/env python3
"""Check built icon themes the way Plasma and GTK will draw them.

  tools/qtcheck.py                    every icon theme in ./build
  tools/qtcheck.py build/Cocoa-Mauve  only these themes
  tools/qtcheck.py --sheet out.png    also save a Qt | librsvg sheet of problems

Each unique SVG is drawn through QIcon (Qt, what Plasma uses) and librsvg (what
GTK uses). A file is reported when Qt can't load it, Qt draws nothing where
librsvg draws something (or the reverse), or the two pictures differ a lot.
Also reported: broken symlinks, and index.theme directories that don't exist.
Exits 1 when anything is found. Needs PyQt6 and python-gobject with Rsvg.
"""
import argparse, glob, os, re, sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 48
LIMIT = 12          # mean channel difference (0..255) that counts as "differs"
# looked at and fine: small, harmless differences between the two renderers
KNOWN = {"alchemy.svg"}   # its 25% liquid fill draws a shade darker in Qt


def themes(args):
    if args:
        return args
    return sorted(d for d in glob.glob(os.path.join(ROOT, "build", "*"))
                  if os.path.isfile(os.path.join(d, "index.theme"))
                  and os.path.isdir(os.path.join(d, "apps")))


def structure(theme):
    bad = []
    for root, dirs, files in os.walk(theme):
        for n in dirs + files:
            p = os.path.join(root, n)
            if os.path.islink(p) and not os.path.exists(p):
                bad.append(("broken-link", p))
    txt = open(os.path.join(theme, "index.theme"), encoding="utf-8").read()
    m = re.search(r"^Directories=(.*)$", txt, re.M)
    for d in (m.group(1).split(",") if m else []):
        d = d.strip()
        if d and not os.path.isdir(os.path.join(theme, d)):
            bad.append(("missing-dir", os.path.join(theme, d)))
    if not m:
        bad.append(("no-directories", theme))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("themes", nargs="*")
    ap.add_argument("--sheet")
    a = ap.parse_args()

    import numpy as np
    import gi
    gi.require_version("Rsvg", "2.0")
    from gi.repository import Rsvg
    import cairo
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QIcon, QImage, QPainter, QColor, QFont
    from PyQt6.QtSvg import QSvgRenderer
    from PyQt6.QtCore import QRectF, qInstallMessageHandler
    qInstallMessageHandler(lambda *x: None)
    app = QApplication(sys.argv[:1])

    def qt(path):
        if not QSvgRenderer(path).isValid():
            return None
        img = QIcon(path).pixmap(S, S).toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
        canvas = QImage(S, S, QImage.Format.Format_ARGB32_Premultiplied)
        canvas.fill(0)
        p = QPainter(canvas)
        p.drawImage((S - img.width()) // 2, (S - img.height()) // 2, img)
        p.end()
        return np.frombuffer(canvas.constBits().asstring(S * S * 4), np.uint8).reshape(S, S, 4).astype(np.float32)

    def rs(path):
        h = Rsvg.Handle.new_from_file(path)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
        vp = Rsvg.Rectangle()
        vp.x, vp.y, vp.width, vp.height = 0, 0, S, S
        h.render_document(cairo.Context(surf), vp)
        surf.flush()
        return np.frombuffer(surf.get_data(), np.uint8).reshape(S, S, 4).astype(np.float32)

    problems, seen = [], set()
    for t in themes(a.themes):
        problems += structure(t)
        for root, _, files in os.walk(t, followlinks=True):
            for n in files:
                if not n.endswith(".svg"):
                    continue
                p = os.path.realpath(os.path.join(root, n))
                if p in seen or not os.path.isfile(p):
                    continue
                seen.add(p)
                try:
                    q = qt(p)
                    if q is None:
                        problems.append(("qt-invalid", p)); continue
                    r = rs(p)
                except Exception as e:
                    problems.append(("error " + str(e)[:50], p)); continue
                qa, ra = q[..., 3].sum(), r[..., 3].sum()
                if qa == 0 and ra == 0:
                    continue        # deliberately blank (e.g. empty tray states)
                if qa == 0:
                    problems.append(("blank-in-qt", p))
                elif ra == 0:
                    problems.append(("blank-in-gtk", p))
                elif np.abs(q - r).mean() > LIMIT and os.path.basename(p) not in KNOWN:
                    problems.append((f"differs {np.abs(q - r).mean():.0f}", p))

    for kind, p in problems:
        print(f"{kind:16} {os.path.relpath(p, ROOT)}")
    print(f"{len(seen)} SVG files checked, {len(problems)} problems")

    if a.sheet and problems:
        files = [p for k, p in problems if p.endswith(".svg") and os.path.isfile(p)][:80]
        img = QImage(560, len(files) * (S + 8) + 8, QImage.Format.Format_ARGB32)
        img.fill(QColor("#313244"))
        pa = QPainter(img); pa.setPen(QColor("#cdd6f4")); pa.setFont(QFont("sans", 8))
        for i, f in enumerate(files):
            y = 8 + i * (S + 8)
            pa.drawPixmap(8, y, QIcon(f).pixmap(S, S))
            arr = rs(f).astype(np.uint8).tobytes()
            pa.drawImage(16 + S, y, QImage(arr, S, S, QImage.Format.Format_ARGB32_Premultiplied))
            pa.drawText(32 + 2 * S, y, 400, S, 0x81, os.path.relpath(f, ROOT))
        pa.end()
        os.makedirs(os.path.dirname(os.path.abspath(a.sheet)), exist_ok=True)
        img.save(a.sheet)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
