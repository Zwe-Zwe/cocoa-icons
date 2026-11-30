"""Glyph library for Cocoa extra icons.

Every glyph is drawn on a 16x16 grid using FILLED shapes only (no strokes), so
it survives GTK's symbolic recoloring (which forces `fill`) and Qt's SVG Tiny
renderer. A glyph is a list of (path_d, evenodd) tuples; each tuple becomes one
<path>. Holes are made with evenodd inside a single path.
"""
from math import cos, sin, radians, atan2, hypot, pi
import re


def f(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def si_path(name):
    """Path of upstream/simple-icons/<name>.svg scaled from 24 to the 16 grid
    (Simple Icons paths use no arcs, so every number scales the same)."""
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    svg = open(os.path.join(here, "..", "upstream", "simple-icons", name + ".svg")).read()
    d = re.search(r'\sd="([^"]+)"', svg).group(1)
    num = r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?"
    return re.sub(num, lambda m: " " + f(float(m.group()) * 16 / 24), d)


# ---------------------------------------------------------------- primitives
def circle(cx, cy, r):
    return (f"M{f(cx - r)},{f(cy)}a{f(r)},{f(r)} 0 1,0 {f(2 * r)},0"
            f"a{f(r)},{f(r)} 0 1,0 {f(-2 * r)},0Z")


def rect(x, y, w, h, r=0):
    if r <= 0:
        return f"M{f(x)},{f(y)}h{f(w)}v{f(h)}h{f(-w)}Z"
    r = min(r, w / 2, h / 2)
    return (f"M{f(x + r)},{f(y)}h{f(w - 2 * r)}a{f(r)},{f(r)} 0 0 1 {f(r)},{f(r)}"
            f"v{f(h - 2 * r)}a{f(r)},{f(r)} 0 0 1 {f(-r)},{f(r)}h{f(-(w - 2 * r))}"
            f"a{f(r)},{f(r)} 0 0 1 {f(-r)},{f(-r)}v{f(-(h - 2 * r))}"
            f"a{f(r)},{f(r)} 0 0 1 {f(r)},{f(-r)}Z")


def poly(*pts):
    return "M" + "L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"


def cap(x1, y1, x2, y2, w):
    """Capsule (thick line with round ends)."""
    r = w / 2
    a = atan2(y2 - y1, x2 - x1)
    nx, ny = -sin(a) * r, cos(a) * r
    if hypot(x2 - x1, y2 - y1) < 1e-6:
        return circle(x1, y1, r)
    return (f"M{f(x1 + nx)},{f(y1 + ny)}L{f(x2 + nx)},{f(y2 + ny)}"
            f"A{f(r)},{f(r)} 0 0 0 {f(x2 - nx)},{f(y2 - ny)}"
            f"L{f(x1 - nx)},{f(y1 - ny)}A{f(r)},{f(r)} 0 0 0 {f(x1 + nx)},{f(y1 + ny)}Z")


def pt(cx, cy, r, a):
    return cx + r * cos(radians(a)), cy + r * sin(radians(a))


def arcband(cx, cy, R, r, a0, a1, round_ends=False):
    """Thick arc between radii r..R from angle a0 to a1 (deg, clockwise, 0=east)."""
    large = 1 if (a1 - a0) % 360 > 180 else 0
    if (a1 - a0) >= 360:
        return circle(cx, cy, R) + circle(cx, cy, r)
    x0, y0 = pt(cx, cy, R, a0); x1, y1 = pt(cx, cy, R, a1)
    x2, y2 = pt(cx, cy, r, a1); x3, y3 = pt(cx, cy, r, a0)
    w = R - r; e = w / 2
    end1 = f"A{f(e)},{f(e)} 0 0 1 {f(x2)},{f(y2)}" if round_ends else f"L{f(x2)},{f(y2)}"
    end0 = f"A{f(e)},{f(e)} 0 0 1 {f(x0)},{f(y0)}" if round_ends else "Z"
    d = (f"M{f(x0)},{f(y0)}A{f(R)},{f(R)} 0 {large},1 {f(x1)},{f(y1)}{end1}"
         f"A{f(r)},{f(r)} 0 {large},0 {f(x3)},{f(y3)}{end0}")
    return d if d.endswith("Z") else d + "Z"


def ring(cx, cy, R, r):
    return circle(cx, cy, R) + circle(cx, cy, r)


def rring(x, y, w, h, rad, t):
    """Rounded-rect outline (use evenodd)."""
    return rect(x, y, w, h, rad) + rect(x + t, y + t, w - 2 * t, h - 2 * t, max(rad - t, 0.3))


def arrowhead(cx, cy, rm, a, size=2.3, sweep=1):
    """Triangle at angle a on radius rm pointing along the clockwise tangent."""
    tip = pt(cx, cy, rm, a + sweep * 22)
    b1 = pt(cx, cy, rm - size, a)
    b2 = pt(cx, cy, rm + size, a)
    return poly(b1, b2, tip)


def polyline(points, w):
    return [(cap(*points[i], *points[i + 1], w), False) for i in range(len(points) - 1)]


def wave(x0, x1, yc, amp, periods, w, n=24, phase=0):
    pts = [(x0 + (x1 - x0) * i / n,
            yc + amp * sin(phase + 2 * pi * periods * i / n)) for i in range(n + 1)]
    return polyline(pts, w)


def cross_x(cx, cy, L, t):
    """An X (rotated plus) as a single 12-point polygon."""
    h, a = t / 2, L / 2
    base = [(-h, -a), (h, -a), (h, -h), (a, -h), (a, h), (h, h),
            (h, a), (-h, a), (-h, h), (-a, h), (-a, -h), (-h, -h)]
    c = cos(radians(45)); s = sin(radians(45))
    return poly(*[(cx + x * c - y * s, cy + x * s + y * c) for x, y in base])


def check(cx, cy, s=1.0):
    pts = [(-2.6, 0.1), (-1.6, -0.9), (-0.6, 0.1), (1.9, -2.4), (2.9, -1.4), (-0.6, 2.1)]
    return poly(*[(cx + x * s, cy + y * s) for x, y in pts])


def down_arrow(cx, cy, s=1.0):
    pts = [(-0.7, -2.6), (0.7, -2.6), (0.7, 0.2), (2.1, 0.2), (0, 2.6), (-2.1, 0.2), (-0.7, 0.2)]
    return poly(*[(cx + x * s, cy + y * s) for x, y in pts])


# --------------------------------------------------------- composite shapes
# CachyOS logo: the exact geometry of the original, taken point for point from
# CachyOS Hello's own icon (upstream/cachyos/org.cachyos.hello.svg, its 17.921-unit
# viewBox): the outline of the C and its three circles. One colour here because
# these are the 16 px, tray and symbolic glyphs; the app icons use the full-colour
# original itself (src/apps.py).
CACHY_C = [(4.3286, 1.9244), (12.6744, 1.9244), (10.5617, 5.5772), (6.0357, 5.5772), (4.1498, 8.8377),
           (6.0619, 12.1437), (14.8905, 12.1437), (12.7241, 15.8893), (4.1494, 15.8893), (0.0125, 8.7368),
           (3.973, 1.8893)]
CACHY_DOTS = [(14.9783, 3.585, 0.5563), (13.4898, 7.3266, 1.0803), (16.4899, 10.6425, 1.4229)]
CACHY_LEFT, CACHY_MID = 0.0125, 8.8893


def cachy_logo(x0, width, cy=8, dots=True):
    """Place the logo so its left edge is x0 and it is `width` wide on the 16 grid."""
    right = 17.9128 if dots else 14.8905
    s = width / (right - CACHY_LEFT)
    T = lambda x, y: (x0 + (x - CACHY_LEFT) * s, cy + (y - CACHY_MID) * s)
    g = [(poly(*[T(x, y) for x, y in CACHY_C]), False)]
    if dots:
        g += [(circle(*T(x, y), r * s), False) for x, y, r in CACHY_DOTS]
    return g


def cachy_c(cx=7, cy=8, R=6, r=3.6, dots=True):
    if dots:
        return cachy_logo(0.6, 14.8, 8)
    return cachy_logo(0.4, 9.2, 6.4, dots=False)


def sync_arrows(cx=8, cy=8, R=6.2, r=4.6):
    rm = (R + r) / 2
    return [(arcband(cx, cy, R, r, 200, 320), False),
            (arrowhead(cx, cy, rm, 318), False),
            (arcband(cx, cy, R, r, 20, 140), False),
            (arrowhead(cx, cy, rm, 138), False)]


def shield(cx=8):
    return (f"M{f(cx)},1.3L13.6,3.4V8C13.6,11.6 11.1,13.7 {f(cx)},14.9"
            f"C4.9,13.7 2.4,11.6 2.4,8V3.4Z")


def page(x=3, y=1.5, w=10, h=13, fold=3.4):
    return poly((x, y), (x + w - fold, y), (x + w, y + fold), (x + w, y + h), (x, y + h))


def chip(x=3.5, y=3.5, s=9, t=1.2, pins=3):
    g = [(rring(x, y, s, s, 1.2, t), True)]
    step = s / (pins + 1)
    for i in range(1, pins + 1):
        p = x + step * i
        g += [(rect(p - 0.5, y - 1.8, 1, 1.6), False), (rect(p - 0.5, y + s + 0.2, 1, 1.6), False),
              (rect(x - 1.8, p - 0.5, 1.6, 1), False), (rect(x + s + 0.2, p - 0.5, 1.6, 1), False)]
    return g


def cog(cx=8, cy=8, R=6.6, r=4.9, hole=2.1, teeth=8):
    pts = []
    for i in range(teeth):
        a = 360 / teeth * i
        for da, rad in ((-13, R), (13, R), (360 / teeth / 2 - 9, r), (360 / teeth / 2 + 9, r)):
            pts.append(pt(cx, cy, rad, a + da))
    return [(poly(*pts) + circle(cx, cy, hole), True)]


def package_box():
    return [(rect(1.5, 2, 13, 3.2, 0.7), False),
            (rect(2.5, 5.8, 11, 8.7, 0.7) + rect(6, 7.6, 4, 1.3, 0.5), True)]


def note_single():
    return [(circle(5.4, 12.1, 2.5), False), (rect(6.5, 2, 1.5, 10.2), False),
            (poly((8, 2), (12.6, 3.6), (12.6, 6.3), (8, 4.7)), False)]


def envelope():
    return [(rring(1.5, 3.5, 13, 9, 1.2, 1.2), True),
            (poly((2.2, 4.4), (3.1, 4.0), (8, 7.9), (12.9, 4.0), (13.8, 4.4), (8, 9.4)), False)]


def badge_check(cx, cy, r):
    return [(circle(cx, cy, r) + check(cx, cy, r / 3.6), True)]


def badge_down(cx, cy, r):
    return [(circle(cx, cy, r) + down_arrow(cx, cy, r / 3.8), True)]


def badge_bang(cx, cy, r):
    return [(circle(cx, cy, r) + rect(cx - 0.55, cy - 2.1, 1.1, 2.5, 0.4)
             + circle(cx, cy + 1.6, 0.65), True)]


def frame():
    return [(rring(1.5, 2.5, 13, 11, 1.6, 1.25), True)]


def window_glyph(x=1.5, y=1.5, w=13, h=12):
    return [(rring(x, y, w, h, 1.4, 1.2), True), (rect(x, y, w, 2.8, 1.2), False)]


# ------------------------------------------------------------- app glyphs
APP = {}


def app(name, bg1, bg2, fg="#ffffff", tray=None, symbolic=True, override=False, replace64=False):
    """override=True replaces upstream *alias links* of the same name (e.g. kitty
    pointed at the generic terminal icon). replace64=True also replaces a real
    upstream apps/64 file (deliberate restyle); 16px/symbolic files are kept."""
    def deco(fn):
        APP[name] = dict(glyph=fn(), bg=(bg1, bg2), fg=fg, tray=tray or [], symbolic=symbolic,
                         override=override, replace64=replace64)
        return fn
    return deco


@app("AmneziaVPN", "#fbb26a", "#e07a1f")
def _():
    return [(ring(8, 8, 7, 5.6), True), (cap(8, 3.9, 5.1, 12, 1.6), False),
            (cap(8, 3.9, 10.9, 12, 1.6), False), (cap(6.2, 9.4, 9.8, 9.4, 1.3), False)]


@app("app.eduroam.geteduroam", "#2a8fd8", "#0b4f93")
def _():
    return [(circle(8, 12.6, 1.4), False), (arcband(8, 13.4, 4.4, 3.0, 228, 312, True), False),
            (arcband(8, 13.4, 7.4, 6.0, 228, 312, True), False),
            (arcband(8, 13.4, 10.4, 9.0, 232, 308, True), False)]


@app("org.cachyos.hello", "#2b3346", "#11151f", fg="#29d3c0")
def _():
    return cachy_c()


@app("cachy-update-blue", "#30c6b6", "#108578",
     tray=["cachy-update-blue", "cachy-update"])
def _():
    return cachy_c(6.8, 7.4, 5.6, 3.4, dots=False) + badge_check(11.6, 11.6, 3.6)


@app("cachy-update_updates-available-blue", "#30c6b6", "#108578",
     tray=["cachy-update_updates-available-blue", "cachy-update_updates-available"])
def _():
    return cachy_c(6.8, 7.4, 5.6, 3.4, dots=False) + badge_down(11.6, 11.6, 3.6)


@app("cachyos-pi", "#2fc1b4", "#0e7e72")
def _():
    return package_box()


@app("org.cachyos.KernelManager", "#2b3346", "#11151f", fg="#29d3c0")
def _():
    return chip() + [(rect(6.4, 6.4, 3.2, 3.2, 0.5), False)]


@app("org.cachyos.scx-manager", "#2b3346", "#11151f", fg="#29d3c0")
def _():
    return cog()


@app("btop", "#45475a", "#1e1e2e", fg="#a6e3a1")
def _():
    return [(rring(1.5, 2.5, 13, 11, 1.6, 1.2), True)] + polyline(
        [(4, 10.4), (6.2, 7.2), (8.6, 9.2), (12, 5.4)], 1.4)


@app("btrfs-assistant", "#3584e4", "#1a5fb4")
def _():
    return [(circle(8, 3.2, 2), False), (circle(3.8, 12.6, 2), False), (circle(12.2, 12.6, 2), False),
            (cap(8, 4, 8, 8, 1.3), False), (cap(3.8, 8, 12.2, 8, 1.3), False),
            (cap(3.8, 8, 3.8, 11, 1.3), False), (cap(12.2, 8, 12.2, 11, 1.3), False)]


@app("chatgpt", "#19c39a", "#0b7a5f")
def _():
    g = []
    for a in (0, 60, 120):
        c, s = cos(radians(a)), sin(radians(a))
        # rounded capsule outline 5.6 x 11.6 rotated around centre
        def tr(x, y):
            return 8 + x * c - y * s, 8 + x * s + y * c
        outer = [tr(x, y) for x, y in ((-2.7, -5.9), (2.7, -5.9), (2.7, 5.9), (-2.7, 5.9))]
        inner = [tr(x, y) for x, y in ((-1.5, -4.7), (1.5, -4.7), (1.5, 4.7), (-1.5, 4.7))]
        g.append((poly(*outer) + poly(*inner), True))
    return g


@app("cider", "#fb5c74", "#d61e47")
def _():
    # ring around a solid disc with a play triangle cut out (Cider's tray mark)
    play = poly((6.7, 5.6), (10.9, 8), (6.7, 10.4))
    return [(ring(8, 8, 7, 5.7), True), (circle(8, 8, 4.4) + play, True)]


@app("claude-desktop", "#e08a68", "#c15f3c")
def _():
    # the official Claude mark (Simple Icons, CC0), scaled from its 24 grid
    return [(si_path("claude"), False)]


@app("com.github.johnfactotum.Foliate", "#5fb07a", "#2f7a4c")
def _():
    return [(poly((1.3, 3.4), (7.4, 4.6), (7.4, 13.9), (1.3, 12.6)), False),
            (poly((14.7, 3.4), (8.6, 4.6), (8.6, 13.9), (14.7, 12.6)), False)]


@app("com.github.wwmm.easyeffects", "#9d4fc0", "#5e2a80",
     tray=["com.github.wwmm.easyeffects-symbolic"])
def _():
    g = []
    for x, k in ((4, 10.2), (8, 5.2), (12, 8.4)):
        g += [(cap(x, 2.4, x, 13.6, 1.2), False), (rect(x - 1.8, k - 1.15, 3.6, 2.3, 1), False)]
    return g


@app("com.heroicgameslauncher.hgl", "#1aa6e6", "#0a5c9e")
def _():
    return [(shield() + poly((5, 5.8), (8, 8.8), (11, 5.8), (11, 8.1), (8, 11.1), (5, 8.1)), True)]


@app("shelly", "#f59ab8", "#d2557a", tray=["shelly-tray"])
def _():
    fan = "M8,13.4L1.6,7.2A6.6,6.6 0 0 1 14.4,7.2Z"
    ribs = "".join(poly(pt(8, 13.4, 0.8, a - 2), pt(8, 13.4, 0.8, a + 2),
                        pt(8, 13.4, 7.6, a + 1.2), pt(8, 13.4, 7.6, a - 1.2))
                   for a in (238, 270, 302))
    return [(fan + ribs, True), (rect(6.2, 13.2, 3.6, 1.6, 0.6), False)]


@app("zed", "#1b6cf2", "#0a3a9a")
def _():
    return [(rring(1.5, 1.5, 13, 13, 2.4, 1.4), True), (cap(5, 5, 11, 5, 1.5), False),
            (cap(11, 5, 5, 11, 1.5), False), (cap(5, 11, 11, 11, 1.5), False)]


@app("enteauth", "#9a46e0", "#5e1fa0")
def _():
    return [(shield() + circle(8, 6.9, 1.6) + rect(7.3, 7.6, 1.4, 3.3, 0.3), True)]


@app("helium-browser", "#6a9cf0", "#2f5fbf")
def _():
    # Helium's logo: six-armed asterisk, arms 60 degrees apart (one vertical);
    # each arm tapers slightly toward the centre and ends in a pointed tip.
    # Proportions measured from the shipped 256px icon.
    import math
    L, tip, shoulder, base = 7.5, 1.05, 1.4, 0.95
    arms = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ux, uy = math.cos(a), -math.sin(a)      # along the arm (screen y down)
        nx, ny = -uy, ux                        # across the arm
        def p(along, across):
            return (8 + ux * along + nx * across, 8 + uy * along + ny * across)
        arms.append((poly(p(0, -base), p(L - tip, -shoulder), p(L, 0),
                          p(L - tip, shoulder), p(0, base)), False))
    return arms


@app("helix", "#7a58b8", "#3e2a73")
def _():
    a = wave(1.8, 14.2, 8, 3.6, 1.0, 1.35, n=28, phase=0)
    b = wave(1.8, 14.2, 8, 3.6, 1.0, 1.35, n=28, phase=pi)
    rungs = [(cap(x, 8 - 3.6 * abs(sin(2 * pi * (x - 1.8) / 12.4)) + 0.9, x,
                  8 + 3.6 * abs(sin(2 * pi * (x - 1.8) / 12.4)) - 0.9, 0.8), False)
             for x in (4.9, 11.1)]
    return a + b + rungs


@app("io.github.kolunmi.Bazaar", "#ff8a3d", "#c64600")
def _():
    return [(poly((2.8, 5.6), (13.2, 5.6), (12.4, 14.6), (3.6, 14.6)), False),
            (arcband(8, 5.8, 3.4, 2.1, 180, 360), False)]


@app("io.missioncenter.MissionCenter", "#3fcf8e", "#1f8f5f")
def _():
    return [(arcband(8, 9.6, 6.6, 5.1, 150, 390, True), False),
            (cap(8, 9.6, 11.2, 6, 1.4), False), (circle(8, 9.6, 1.6), False)]


@app("librewolf", "#1fb2ff", "#0071c5")
def _():
    head = poly((2.4, 1.6), (6, 5), (10, 5), (13.6, 1.6), (13.6, 8.2), (8, 14.6), (2.4, 8.2))
    eyes = poly((4.6, 7.6), (7, 8.4), (5.1, 9.3)) + poly((11.4, 7.6), (9, 8.4), (10.9, 9.3))
    nose = poly((6.9, 11.3), (9.1, 11.3), (8, 12.6))
    return [(head + eyes + nose, True)]


@app("localsend", "#3fd0b1", "#13917a")
def _():
    return [(poly((1.4, 7.3), (14.6, 1.6), (10.5, 14.4), (7.7, 9.1)) +
             poly((7.7, 9.1), (13.2, 3.3), (8.5, 8.4)), True)]


@app("hwloc", "#6b6872", "#3d3846")
def _():
    return [(rring(1.5, 1.5, 13, 13, 1.6, 1.2), True)] + [
        (rect(x, y, 3.4, 3.4, 0.6), False) for x in (4, 8.6) for y in (4, 8.6)]


@app("librepods", "#f6f5f4", "#c9c8c6", fg="#313244")
def _():
    return [(circle(5.2, 4.8, 2.7), False), (cap(6.1, 6.2, 6.1, 13.4, 1.9), False),
            (circle(10.8, 4.8, 2.7), False), (cap(9.9, 6.2, 9.9, 13.4, 1.9), False)]


@app("micro", "#3b4252", "#1d2128", fg="#88c0d0")
def _():
    return [(cap(4.6, 3.6, 4.6, 14.4, 1.7), False), (cap(11, 3.6, 11, 10.6, 1.7), False),
            (arcband(7.8, 8.4, 4.05, 2.35, 0, 180), False)]


@app("nvtop", "#86c618", "#4e8a00")
def _():
    return chip() + [
        (rect(5.3, 8.6, 1.3, 2), False), (rect(7.35, 6.6, 1.3, 4), False), (rect(9.4, 7.6, 1.3, 3), False)]


@app("onlyoffice-desktopeditors", "#ff7a47", "#d9480f")
def _():
    band = lambda y: poly((1.6, y), (8, y + 3.1), (14.4, y), (14.4, y + 1.6), (8, y + 4.7), (1.6, y + 1.6))
    return [(poly((8, 1.6), (14.4, 4.8), (8, 8), (1.6, 4.8)), False), (band(7.6), False), (band(10.6), False)]


@app("org.fooyin.fooyin", "#b45ccb", "#6a2b7c")
def _():
    return [(circle(4.6, 12.4, 2.2), False), (circle(11.6, 11, 2.2), False),
            (rect(5.6, 3.4, 1.3, 9), False), (rect(12.6, 2, 1.3, 9), False),
            (poly((5.6, 3.4), (13.9, 1.6), (13.9, 3.8), (5.6, 5.6)), False)]


@app("haruna", "#4a86e0", "#1d4ea0")
def _():
    return [(rring(1.5, 2.5, 13, 11, 2, 1.3), True), (poly((6.4, 5.4), (11.2, 8), (6.4, 10.6)), False)]


@app("strawberry", "#ec3b4a", "#a51d2d")
def _():
    body = ("M8,4.6C12.4,4.6 14,6.6 13.5,9.1C13,12.1 10,14.6 8,14.6"
            "C6,14.6 3,12.1 2.5,9.1C2,6.6 3.6,4.6 8,4.6Z")
    seeds = "".join(circle(x, y, 0.55) for x, y in
                    ((5.3, 7.2), (8, 7), (10.7, 7.2), (4.6, 9.7), (7, 9.7), (9.4, 9.7), (11.4, 9.7),
                     (6.2, 12), (8.6, 12.2), (10.4, 11.8)))
    leaves = poly((8, 1.2), (9.1, 3.5), (12.3, 3.1), (10.3, 5.2), (5.7, 5.2), (3.7, 3.1), (6.9, 3.5))
    return [(body + seeds, True), (leaves, False)]


@app("@outlineserver_manager", "#1bbfa8", "#007b6e")
def _():
    return [(ring(5.4, 8, 3.6, 1.7), True), (cap(8.6, 8, 14.2, 8, 1.7), False),
            (rect(11.2, 8, 1.4, 2.8, 0.3), False), (rect(13, 8, 1.3, 2.2, 0.3), False)]


@app("qwertea", "#6fbf73", "#2f7a3c")
def _():
    return [("M2.4,6H11.6V9C11.6,11.8 9.6,13.4 7,13.4C4.4,13.4 2.4,11.8 2.4,9Z", False),
            (arcband(11.4, 8.4, 2.7, 1.4, 270, 450), False), (cap(1.6, 14.6, 12.4, 14.6, 1.1), False),
            (cap(5, 1.6, 5, 4, 1), False), (cap(8.2, 1.6, 8.2, 4, 1), False)]


@app("rocks.koreader.KOReader", "#5a5a5a", "#1f1f1f")
def _():
    return [(rring(3, 1.5, 10, 13, 1.6, 1.3), True), (cap(5.6, 5, 10.4, 5, 1), False),
            (cap(5.6, 7.5, 10.4, 7.5, 1), False), (cap(5.6, 10, 9, 10, 1), False)]


@app("spek", "#2f7fe0", "#1a5fb4")
def _():
    return [(rect(1.4 + i * 2.3, 14.6 - h, 1.7, h, 0.5), False)
            for i, h in enumerate((5, 9, 12.6, 8, 11, 6))]


@app("waydroid", "#4fe08e", "#24a95f")
def _():
    head = "M2,11A6,6 0 0 1 14,11Z" + circle(5.7, 8.6, 0.95) + circle(10.3, 8.6, 0.95)
    return [(head, True), (cap(4.3, 3.6, 5.4, 5.4, 0.95), False), (cap(11.7, 3.6, 10.6, 5.4, 0.95), False),
            (rect(2, 11.8, 12, 2.8, 0.8), False)]


@app("webapp-manager", "#3d8fe8", "#1a5fb4")
def _():
    return window_glyph() + [(ring(8, 9.1, 3.5, 2.4), True), (cap(4.8, 9.1, 11.2, 9.1, 0.8), False),
                             (cap(8, 5.9, 8, 12.3, 0.8), False)]


@app("winboat", "#1a8ae0", "#005a9e")
def _():
    panes = [(rect(x, y, 4.3, 4.3, 0.4), False) for x in (3.5, 8.2) for y in (1.4, 6.1)]
    return panes + [(poly((1.4, 11.4), (14.6, 11.4), (12.6, 14.6), (3.4, 14.6)), False)]


@app("zen-browser", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # concentric rings, like Zen's logo
    return [(ring(8, 8, 7, 5.9), True), (ring(8, 8, 4.8, 3.7), True), (ring(8, 8, 2.6, 1.5), True)]


# KDE favourites: upstream used loud full-colour tiles (blue gear, red "A");
# restyled as Catppuccin surface tiles with an accent glyph (recoloured per accent).
@app("preferences-system", "#45475a", "#1e1e2e", fg="#cba6f7", override=True)
def _():
    return cog(8, 8, 7.0, 5.2, 2.3, 8)


@app("preferences-desktop-theme", "#45475a", "#1e1e2e", fg="#cba6f7", replace64=True)
def _():
    # paintbrush at 45 degrees, matching the theme's 16px/symbolic 'paint' glyph
    import math
    d = (-math.sqrt(.5), math.sqrt(.5)); n = (math.sqrt(.5), math.sqrt(.5))
    o = (12.6, 3.4)   # centred: axis midpoint (t=6.5) lands on (8,8)
    def p(t, w):
        return (o[0] + d[0] * t + n[0] * w, o[1] + d[1] * t + n[1] * w)
    head = poly(p(0.3, -3.2), p(0.3, 3.2), p(5.4, 3.2), p(5.4, -3.2))
    ferrule = poly(p(6.0, -2.1), p(6.0, 2.1), p(7.6, 2.1), p(7.6, -2.1))
    hx, hy = p(8.0, 0); ex, ey = p(12.6, 0)
    return [(head, False), (ferrule, False), (cap(hx, hy, ex, ey, 2.5), False),
            (circle(ex, ey, 2.0), False)]


# 'lighttable' is the Theme / Dark Mode row in Plasma's Brightness pop-up;
# upstream was a loud blue tile. Light/dark half disc on a surface tile.
@app("lighttable", "#45475a", "#1e1e2e", fg="#cba6f7", replace64=True)
def _():
    return [(ring(8, 8, 6.6, 5.1), True), (arcband(8, 8, 5.1, 0.01, 90, 270), False)]


# upstream gvim 16px glyph renders blank (clip path, odd colour)
@app("gvim", "#45475a", "#1e1e2e", fg="#cba6f7", replace64=True, override=True)
def _():
    diamond = poly((8, 0.6), (15.4, 8), (8, 15.4), (0.6, 8))
    v = poly((4.2, 4.4), (6.7, 4.4), (8, 8.6), (9.3, 4.4), (11.8, 4.4), (9.1, 11.8), (6.9, 11.8))
    return [(diamond + v, True)]


@app("plasmadiscover", "#45475a", "#1e1e2e", fg="#cba6f7", override=True)
def _():
    # tapered shopping bag, thin handle, smile cut into the body
    body = poly((3.3, 5.6), (12.7, 5.6), (14.0, 14.8), (2.0, 14.8))
    smile = arcband(8, 7.6, 3.2, 2.1, 25, 155, round_ends=True)
    return [(body + smile, True),
            (arcband(8, 5.9, 3.1, 2.1, 180, 360, round_ends=True), False)]


@app("Z-Library", "#3d74c0", "#1e4b85")
def _():
    z = poly((5.5, 4.5), (10.5, 4.5), (10.5, 5.9), (7.4, 10.1), (10.5, 10.1), (10.5, 11.5),
             (5.5, 11.5), (5.5, 10.1), (8.6, 5.9), (5.5, 5.9))
    return [(rect(3, 1.5, 10, 13, 1.2) + z, True)]


@app("io.github.nokse22.high-tide", "#3fd0ff", "#0087c2")
def _():
    return wave(1.8, 14.2, 5.6, 1.5, 1.5, 1.6) + wave(1.8, 14.2, 10.6, 1.5, 1.5, 1.6)


# ---------------------------------------------------------- terminals
@app("kitty", "#f2a65e", "#c4652a", override=True)
def _():
    # cat head with a ">_" prompt cut into the face
    face = rect(1.5, 4.6, 13, 10, 3)
    prompt = poly((4.3, 7.6), (7.4, 9.6), (4.3, 11.6), (4.3, 10.2), (5.6, 9.6), (4.3, 9.0))
    under = rect(8.2, 10.5, 3.6, 1.2, 0.4)
    return [(face + prompt + under, True),
            (poly((1.9, 6.4), (2.5, 1.2), (6.9, 4.8)), False),
            (poly((14.1, 6.4), (13.5, 1.2), (9.1, 4.8)), False)]


@app("com.mitchellh.ghostty", "#5b97f8", "#2253c4")
def _():
    ghost = ("M8,1.4C11.9,1.4 14,4.2 14,8V14.4L12.2,12.9L10.6,14.5L8,12.7L5.4,14.5"
             "L3.8,12.9L2,14.4V8C2,4.2 4.1,1.4 8,1.4Z")
    eyes = rect(5.1, 5.8, 1.7, 3, 0.85) + rect(9.2, 5.8, 1.7, 3, 0.85)
    return [(ghost + eyes, True)]


@app("Alacritty", "#3a3a3a", "#141414", fg="#f9b04d")
def _():
    # angular "A": two slanted legs and a small triangle between them
    return [(poly((6.8, 1.5), (9.2, 1.5), (4.3, 14.5), (1.6, 14.5)), False),
            (poly((6.8, 1.5), (9.2, 1.5), (14.4, 14.5), (11.7, 14.5)), False),
            (poly((8, 8.4), (9.9, 13), (6.1, 13)), False)]


@app("wezterm", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("org.wezfurlong.wezterm", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # terminal window with a W
    w = polyline([(4.2, 6.2), (5.6, 11.2), (8, 7.6), (10.4, 11.2), (11.8, 6.2)], 1.5)
    return [(rring(1.2, 2.2, 13.6, 11.6, 2.2, 1.3), True)] + w


@app("foot", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # footprint: sole and five toes
    return [(rect(4.4, 6.4, 6.6, 8.8, 3.3), False), (circle(4.9, 4.4, 1.25), False),
            (circle(7.3, 3.0, 1.1), False), (circle(9.5, 3.1, 0.95), False),
            (circle(11.3, 4.1, 0.85), False), (circle(12.5, 5.7, 0.75), False)]


# ---------------------------------------------- popular apps, own glyphs
@app("gimp", "#45475a", "#1e1e2e", fg="#cba6f7", replace64=True)
@app("org.gimp.GIMP", "#45475a", "#1e1e2e", fg="#cba6f7", replace64=True)
def _():
    # Wilber-like head: two ears, snout, eye; brush stroke under it
    head = circle(7, 8.6, 4.8) + circle(8.4, 7.8, 1.1)
    return [(head, True),
            (poly((2.9, 6.4), (3.4, 1.0), (6.6, 4.2)), False),
            (poly((7.6, 4.0), (10.6, 1.0), (11.2, 5.6)), False),
            (poly((10.6, 7.8), (15.2, 9.6), (11.0, 12.2)), False),
            (cap(2.4, 14.8, 9.2, 14.8, 1.3), False)]


@app("obsidian", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("md.obsidian.Obsidian", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # faceted crystal with one facet cut out
    gem = poly((8.2, 0.8), (13.0, 4.6), (12.2, 12.4), (7.0, 15.2), (3.2, 11.0), (4.4, 4.2))
    facet = poly((8.4, 3.4), (10.6, 6.4), (7.6, 12.6), (6.4, 7.0))
    return [(gem + facet, True)]


@app("logseq", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # three soft blobs
    return [(circle(5.6, 10.4, 3.8), False), (rect(7.6, 2.4, 7.2, 4.6, 2.3), False),
            (circle(12.4, 11.8, 2.0), False)]


@app("notion-app", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("notion", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    n = poly((4.8, 4.4), (6.6, 4.4), (9.6, 9.0), (9.6, 4.4), (11.2, 4.4), (11.2, 11.6),
             (9.4, 11.6), (6.4, 7.0), (6.4, 11.6), (4.8, 11.6))
    return [(rring(1.4, 1.4, 13.2, 13.2, 2.2, 1.3), True), (n, False)]


@app("microsoft-edge", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("com.microsoft.Edge", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # an "e": open ring with a bar through the middle
    return [(arcband(8, 8, 7, 4.8, 35, 360), False), (rect(3.4, 7.0, 11.6, 2.0, 0.4), False)]


@app("teams-for-linux", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    t = poly((3.4, 6.6), (9.2, 6.6), (9.2, 8.1), (7.1, 8.1), (7.1, 12.6), (5.5, 12.6), (5.5, 8.1), (3.4, 8.1))
    return [(rect(1.2, 4.6, 9.4, 9.4, 1.6) + t, True), (circle(13.0, 4.4, 1.9), False),
            (rect(11.4, 7.0, 3.6, 6.2, 1.8), False)]


@app("protonvpn", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("proton-vpn-logo", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # downward triangle with an inner triangle cut out
    return [(poly((1.4, 2.6), (14.6, 2.6), (8, 14.6)) + poly((4.9, 4.8), (11.1, 4.8), (8, 10.6)), True)]


@app("proton-pass", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("me.proton.Pass", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    keyhole = "M6.8,8.4A2,2 0 1 1 9.2,8.4L9.8,12.2H6.2Z"
    return [(rect(2.4, 1.4, 11.2, 13.2, 3.6) + keyhole, True)]


@app("com.github.flxzt.rnote", "#45475a", "#1e1e2e", fg="#cba6f7")
@app("rnote", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # page outline with a pen across it
    return [(rring(1.6, 1.4, 9.6, 13.2, 1.5, 1.2), True), (cap(7.4, 12.0, 13.8, 3.2, 2.0), False),
            (poly((6.4, 13.4), (6.9, 11.0), (8.4, 12.1)), False)]


# installed here: Tauon, Yazi, Amberol, Resonance
@app("tauonmb", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # ring with a T inside
    t = poly((4.8, 4.8), (11.2, 4.8), (11.2, 6.5), (8.9, 6.5), (8.9, 11.6), (7.1, 11.6), (7.1, 6.5), (4.8, 6.5))
    return [(ring(8, 8, 7.2, 5.8), True), (t, False)]


@app("yazi", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # duck: body, head with an eye, beak
    head = circle(6.2, 5.6, 3.4) + circle(7.0, 4.9, 0.8)
    return [(head, True), (rect(1.4, 8.6, 12.4, 6.2, 3.1), False),
            (poly((9.2, 4.8), (13.6, 6.0), (9.4, 7.6)), False)]


@app("io.bassi.Amberol", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # record: disc with centre hole and two groove cuts
    disc = (circle(8, 8, 7.2) + circle(8, 8, 1.6) + arcband(8, 8, 5.4, 4.6, 200, 300)
            + arcband(8, 8, 5.4, 4.6, 20, 120))
    return [(disc, True)]


@app("io.github.db_mobile.resonance", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # sound waves spreading from a dot
    return [(circle(4.2, 11.8, 2.1), False), (arcband(4.2, 11.8, 6.6, 5.2, 270, 360), False),
            (arcband(4.2, 11.8, 10.6, 9.2, 270, 360), False)]


# installed here: Strata, the Storyteller Craft suite, Mailcraft
@app("io.github.zwezwe.Strata", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # three stacked layers, the top one carrying a play triangle
    top = rect(1.6, 1.8, 12.8, 6.4, 1.8) + poly((6.6, 3.2), (10.4, 5.0), (6.6, 6.8))
    return [(top, True), (rect(2.8, 9.4, 10.4, 2.0, 1.0), False), (rect(4.2, 12.6, 7.6, 1.8, 0.9), False)]


@app("ai.storyteller.artcraft-launcher", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # launcher: three tiles and a diamond
    return [(rect(1.6, 1.6, 5.6, 5.6, 1.4), False), (rect(8.8, 1.6, 5.6, 5.6, 1.4), False),
            (rect(1.6, 8.8, 5.6, 5.6, 1.4), False),
            (poly((11.6, 8.4), (14.8, 11.6), (11.6, 14.8), (8.4, 11.6)), False)]


def sparkle(cx, cy, r, w):
    return poly((cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w),
                (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w))


@app("ai.storyteller.craft-anything", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    return [(sparkle(6.6, 9.0, 6.0, 1.5), False), (sparkle(12.4, 3.6, 2.8, 0.8), False)]


@app("ai.storyteller.deckcraft", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # screen with a rising bar chart, on a stand
    bars = rect(4.4, 6.6, 1.6, 3.0) + rect(7.2, 5.0, 1.6, 4.6) + rect(10.0, 3.6, 1.6, 6.0)
    return [(rect(1.2, 1.6, 13.6, 9.6, 1.4) + bars, True), (rect(7.2, 11.0, 1.6, 2.6), False),
            (rect(4.4, 13.0, 7.2, 1.6, 0.8), False)]


@app("ai.storyteller.gridcraft", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # sheet: header row filled, 2x3 body cells cut out
    cells = "".join(rect(2.8 + c * 5.4, 6.0 + r * 4.2, 4.2, 3.0, 0.5) for c in range(2) for r in range(2))
    return [(rect(1.6, 1.6, 12.8, 12.8, 1.8) + cells, True)]


@app("ai.storyteller.pdfcraft", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # page with a folded corner and two stacked pages behind it
    front = page(4.4, 1.4, 10.2, 13.2, 3.6) + rect(6.4, 7.6, 6.2, 1.2, 0.6) + rect(6.4, 10.4, 4.4, 1.2, 0.6)
    return [(front, True), (rect(1.4, 3.6, 2.0, 11.0, 1.0), False)]


@app("ai.storyteller.wordcraft", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    w = poly((3.8, 4.6), (5.6, 4.6), (6.6, 9.2), (7.4, 6.4), (8.6, 6.4), (9.4, 9.2), (10.4, 4.6),
             (12.2, 4.6), (10.4, 11.8), (8.8, 11.8), (8.0, 9.0), (7.2, 11.8), (5.6, 11.8))
    return [(rect(1.6, 1.6, 12.8, 12.8, 2.4) + w, True)]


@app("io.github.billsecond.mailcraft", "#45475a", "#1e1e2e", fg="#cba6f7")
def _():
    # envelope with a small sparkle at the corner
    env = rect(1.2, 4.0, 11.6, 9.0, 1.4) + poly((2.6, 5.4), (11.4, 5.4), (7.0, 9.0))
    return [(env, True), (sparkle(13.0, 3.6, 2.6, 0.7), False)]


# ------------------------------------------------ standard symbolic glyphs
# name -> (directory, glyph)
SYM = {}


def sym(name, ctx):
    def deco(fn):
        SYM[name] = (ctx, fn())
        return fn
    return deco


@sym("audio-x-generic-symbolic", "mimetypes/symbolic")
def _():
    return note_single()


@sym("font-x-generic-symbolic", "mimetypes/symbolic")
def _():
    return [(poly((6.6, 1.8), (9.4, 1.8), (14, 14.2), (11.7, 14.2), (10.6, 11.1), (5.4, 11.1),
                  (4.3, 14.2), (2, 14.2)) + poly((6.1, 9.2), (9.9, 9.2), (8, 4.2)), True)]


@sym("image-x-generic-symbolic", "mimetypes/symbolic")
def _():
    return frame() + [(poly((3.4, 11.6), (6.6, 7.4), (9, 10.2), (10.5, 8.8), (12.6, 11.6)), False),
                      (circle(10.6, 5.8, 1.3), False)]


@sym("video-x-generic-symbolic", "mimetypes/symbolic")
def _():
    return [(rect(1.5, 3, 13, 10, 1.6) + poly((6.3, 5.4), (11, 8), (6.3, 10.6)), True)]


@sym("package-x-generic-symbolic", "mimetypes/symbolic")
def _():
    return package_box()


def _lines(ys, x0=5, x1=11):
    return "".join(rect(x0, y, x1 - x0, 1.1, 0.4) for y in ys)


@sym("text-x-generic-symbolic", "mimetypes/symbolic")
def _():
    return [(page() + _lines((6.2, 8.6, 11)), True)]


@sym("x-office-document-symbolic", "mimetypes/symbolic")
def _():
    return [(page() + rect(5, 4, 3.6, 1.4, 0.4) + _lines((7, 9.2, 11.4)), True)]


@sym("text-x-generic-template-symbolic", "mimetypes/symbolic")
def _():
    inner = poly((4.2, 2.7), (9.1, 2.7), (11.8, 5.4), (11.8, 13.3), (4.2, 13.3))
    return [(page() + inner, True), (_lines((7.2, 9.6), 6, 10), False)]


@sym("text-html-symbolic", "mimetypes/symbolic")
def _():
    lt = poly((7, 6.6), (7, 8.1), (5.6, 9), (7, 9.9), (7, 11.4), (4.4, 9.6), (4.4, 8.4))
    gt = poly((9, 6.6), (11.6, 8.4), (11.6, 9.6), (9, 11.4), (9, 9.9), (10.4, 9), (9, 8.1))
    return [(page() + lt + gt, True)]


@sym("text-x-script-symbolic", "mimetypes/symbolic")
def _():
    prompt = poly((4.8, 6.4), (8, 8.4), (4.8, 10.4), (4.8, 9), (6.1, 8.4), (4.8, 7.8))
    return [(page() + prompt + rect(8.4, 10.4, 3, 1.2, 0.4), True)]


@sym("x-office-spreadsheet-symbolic", "mimetypes/symbolic")
def _():
    cells = "".join(rect(x, y, 2.7, 2.6, 0.3) for x in (3, 6.65, 10.3) for y in (3.4, 7, 10.6))
    return [(rect(1.5, 1.5, 13, 13, 1.6) + cells, True)]


@sym("x-office-presentation-symbolic", "mimetypes/symbolic")
def _():
    bars = rect(4, 6, 1.6, 3) + rect(7.2, 4.2, 1.6, 4.8) + rect(10.4, 5.2, 1.6, 3.8)
    return [(rect(1.5, 1.8, 13, 8.6, 1.2) + bars, True), (cap(8, 10, 8, 12.6, 1.3), False),
            (cap(8, 12.4, 5, 14.8, 1.2), False), (cap(8, 12.4, 11, 14.8, 1.2), False)]


@sym("x-office-calendar-symbolic", "mimetypes/symbolic")
def _():
    dots = [(rect(x, y, 1.9, 1.7, 0.3), False) for x in (4, 7.05, 10.1) for y in (8, 10.9)]
    return [(rring(1.5, 2.6, 13, 12, 1.5, 1.2), True), (rect(1.5, 2.6, 13, 3.6, 1.4), False),
            (cap(5, 1.2, 5, 3.6, 1.3), False), (cap(11, 1.2, 11, 3.6, 1.3), False)] + dots


@sym("emblem-downloads-symbolic", "emblems/symbolic")
def _():
    return [(down_arrow(8, 6.4, 1.9), False), (rect(2, 12.4, 12, 2, 0.8), False)]


@sym("emblem-readonly-symbolic", "emblems/symbolic")
def _():
    return [(rect(2.8, 7, 10.4, 8, 1.5) + circle(8, 10.4, 1.2) + rect(7.4, 10.6, 1.2, 2.4, 0.3), True),
            (arcband(8, 7.2, 4.2, 2.8, 180, 360), False)]


@sym("emblem-symbolic-link-symbolic", "emblems/symbolic")
def _():
    return [(arcband(12.2, 13.6, 8.6, 7, 180, 270), False),
            (poly((12, 2.4), (15.4, 5.8), (12, 9.2)), False)]


@sym("emblem-synchronized-symbolic", "emblems/symbolic")
def _():
    return sync_arrows()


@sym("emblem-unreadable-symbolic", "emblems/symbolic")
def _():
    return [(circle(8, 8, 7) + cross_x(8, 8, 8, 1.8), True)]


@sym("help-contents-symbolic", "actions/symbolic")
def _():
    q = (arcband(8, 6.2, 3.1, 1.7, 180, 412, True) + rect(7.3, 8.6, 1.4, 2.2, 0.3)
         + circle(8, 12.2, 0.95))
    return [(circle(8, 8, 7) + q, True)]


@sym("window-new-symbolic", "actions/symbolic")
def _():
    return window_glyph(1.5, 1.5, 10.5, 9) + [(rect(11.3, 8.6, 1.7, 6.6, 0.4), False),
                                             (rect(8.85, 11.05, 6.6, 1.7, 0.4), False)]


@sym("image-missing-symbolic", "status/symbolic")
def _():
    return frame() + [(cross_x(8, 8, 7.4, 1.6), False)]


@sym("mail-signed-symbolic", "status/symbolic")
def _():
    return envelope() + [(circle(12.2, 11.2, 2.7), False),
                         (poly((10.6, 12.8), (11.8, 13.4), (11.2, 15.4), (10.4, 14.8), (9.6, 15.2)), False),
                         (poly((13.8, 12.8), (12.6, 13.4), (13.2, 15.4), (14, 14.8), (14.8, 15.2)), False)]


@sym("mail-signed-verified-symbolic", "status/symbolic")
def _():
    return envelope() + badge_check(12.2, 12.2, 3.4)


@sym("sync-synchronizing", "status/symbolic")
def _():
    return sync_arrows()


@sym("sync-synchronizing-symbolic", "status/symbolic")
def _():
    return sync_arrows()


@sym("sync-error", "status/symbolic")
def _():
    return sync_arrows(7, 7, 5.6, 4.1) + badge_bang(11.8, 11.8, 3.6)


@sym("sync-error-symbolic", "status/symbolic")
def _():
    return sync_arrows(7, 7, 5.6, 4.1) + badge_bang(11.8, 11.8, 3.6)


@sym("network-server-symbolic", "devices/symbolic")
def _():
    return [(rect(2, y, 12, 3.7, 0.9) + circle(4.3, y + 1.85, 0.7) + rect(7, y + 1.3, 5, 1.1, 0.4), True)
            for y in (1.4, 6.15, 10.9)]


@sym("pda-symbolic", "devices/symbolic")
def _():
    return [(rring(4, 1.4, 8, 13.2, 1.6, 1.2), True), (rect(5.8, 3.3, 4.4, 7.2, 0.4), False),
            (circle(8, 12.4, 0.75), False)]


@sym("user-bookmarks-symbolic", "places/symbolic")
def _():
    return [(poly((4, 1.4), (12, 1.4), (12, 14.6), (8, 11), (4, 14.6)), False)]


# Upstream action icons that are replaced outright (wrong meaning upstream):
# network-connect / -disconnect were a globe, so e.g. the Bluetooth "Connect"
# button looked like an internet icon. Plugs, as in Breeze.
def _plugs(gap):
    """Plug + socket on a 45deg diagonal; gap > 0 pulls them apart."""
    def box(x0, y0, x1, y1, c=0.0):
        if c <= 0:
            return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
                (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    h = gap / 2
    shapes = [box(2.6 - h, 4.0, 7.6 - h, 12.0, 1.4),            # plug body
              box(7.6 - h, 5.5, 10.4 - h, 6.9),                  # prong
              box(7.6 - h, 9.1, 10.4 - h, 10.5),                 # prong
              box(10.4 + h, 4.0, 13.8 + h, 12.0, 1.1),           # socket body
              box(0.2 + h, 7.2, 2.6 - h, 8.8),                   # cable
              box(13.8 + h, 7.2, 15.8 - h, 8.8)]                 # cable
    c, s, k = cos(radians(-45)), sin(radians(-45)), 0.86
    rot = lambda p: (8 + k * ((p[0] - 8) * c - (p[1] - 8) * s), 8 + k * ((p[0] - 8) * s + (p[1] - 8) * c))
    return [(poly(*[rot(p) for p in b]), False) for b in shapes if b[1][0] > b[0][0]]


REPLACE_ACTIONS = {
    "network-connect": _plugs(0),
    "network-disconnect": _plugs(2.6),
}

# emblem in the theme's own 16px emblem style (dark disc + white glyph)
# Toolbar/menu action names KDE apps ask for that upstream lacks (they fell back
# to Papirus/breeze). Written to actions/16, 22, 24 and actions/symbolic, only
# where no icon of that name exists. Near-equivalents are aliases in aliases.tsv.
def _slash(w=1.3, x0=2.0, y0=2.0, x1=14.0, y1=14.0):
    a = atan2(y1 - y0, x1 - x0); nx, ny = -sin(a) * w / 2, cos(a) * w / 2
    return poly((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny))


def _eye():
    return "M0.8,8C3.2,3.4 12.8,3.4 15.2,8C12.8,12.6 3.2,12.6 0.8,8Z" + circle(8, 8, 2.9) + circle(8, 8, 1.4)


def _pin():
    return poly((5.0, 1.4), (11.0, 1.4), (11.0, 3.0), (10.0, 3.0), (10.5, 7.6), (12.4, 9.6), (8.7, 9.6),
                (8.7, 14.6), (7.3, 14.6), (7.3, 9.6), (3.6, 9.6), (5.5, 7.6), (6.0, 3.0), (5.0, 3.0))


def _moon():
    return "M9.6,1.6A6.6,6.6 0 1 0 14.6,10.6A5.2,5.2 0 0 1 9.6,1.6Z"


def _chevrons(ys, up):
    g = []
    for y in ys:
        a, b = (y + 2.6, y - 2.4) if up else (y - 2.6, y + 2.4)
        g += [(cap(3.2, a, 8, b, 1.8), False), (cap(8, b, 12.8, a, 1.8), False)]
    return g


def _arrow_h(y, right):
    x0, x1 = (1.6, 11.0) if right else (5.0, 14.4)
    tip = 14.6 if right else 1.4
    back = 10.4 if right else 5.6
    return [(rect(x0, y - 0.7, x1 - x0, 1.4, 0.4), False),
            (poly((back, y - 3.0), (tip, y), (back, y + 3.0)), False)]


NEW_ACTIONS = {
    "password-show-on": [(_eye(), True)],
    "password-show-off": [(_eye() + _slash(), True)],
    "pin": [(_pin(), False)],
    "unpin": [(_pin() + _slash(1.2, 1.6, 1.6, 14.4, 14.4), True)],
    "overflow-menu": [(circle(8, 2.9, 1.6), False), (circle(8, 8, 1.6), False), (circle(8, 13.1, 1.6), False)],
    "vcs-commit": [(ring(8, 8, 3.6, 2.2), True), (rect(0.6, 7.3, 4.0, 1.4, 0.5), False),
                   (rect(11.4, 7.3, 4.0, 1.4, 0.5), False)],
    "vcs-diff": [(rect(7.3, 1.4, 1.4, 6.4, 0.4), False), (rect(4.8, 3.9, 6.4, 1.4, 0.4), False),
                 (rect(4.8, 11.4, 6.4, 1.4, 0.4), False)],
    "swap-panels": _arrow_h(4.6, True) + _arrow_h(11.4, False),
    "collapse": _chevrons([8], True),
    "expand": _chevrons([8], False),
    "collapse-all": _chevrons([5.2, 10.8], True),
    "expand-all": _chevrons([5.2, 10.8], False),
    "view-pages-single": [(rring(3.6, 1.4, 8.8, 13.2, 1.0, 1.3), True)],
    "view-pages-facing": [(rring(0.8, 2.4, 6.8, 11.2, 0.9, 1.2), True), (rring(8.4, 2.4, 6.8, 11.2, 0.9, 1.2), True)],
    "view-pages-facing-first-centered": [(rring(4.6, 1.4, 6.8, 5.6, 0.8, 1.2), True),
                                         (rring(0.8, 8.4, 6.8, 6.2, 0.8, 1.2), True),
                                         (rring(8.4, 8.4, 6.8, 6.2, 0.8, 1.2), True)],
    "view-pages-continuous": [(rect(3.6, 0.6, 8.8, 1.4, 0.5), False), (rring(3.6, 3.4, 8.8, 9.2, 1.0, 1.3), True),
                              (rect(3.6, 14.0, 8.8, 1.4, 0.5), False)],
    "trim-margins": [(rect(3.6, 0.8, 1.5, 11.6, 0.4), False), (rect(3.6, 10.9, 11.6, 1.5, 0.4), False),
                     (rect(0.8, 3.6, 11.6, 1.5, 0.4), False), (rect(10.9, 3.6, 1.5, 11.6, 0.4), False)],
    "view-pages-overview": [(rect(1.4, 1.4, 5.8, 5.8, 1.0), False), (rect(8.8, 1.4, 5.8, 5.8, 1.0), False),
                            (rect(1.4, 8.8, 5.8, 5.8, 1.0), False), (rect(8.8, 8.8, 5.8, 5.8, 1.0), False)],
    "color-mode-invert-text": [(ring(8, 8, 7, 5.6), True), ("M8,3.6A4.4,4.4 0 0 1 8,12.4Z", False)],
    "system-suspend-uninhibited": [(_moon(), False)],
    "system-suspend-inhibited": [(_moon() + _slash(1.2, 1.4, 1.4, 14.6, 14.6), True)],
    "keyboard-layout": [(rect(0.8, 3.4, 14.4, 9.2, 1.4) + "".join(rect(2.6 + i * 2.3, 5.2, 1.4, 1.4, 0.3)
                         for i in range(5)) + "".join(rect(3.75 + i * 2.3, 7.4, 1.4, 1.4, 0.3)
                         for i in range(4)) + rect(4.6, 9.6, 6.8, 1.3, 0.4), True)],
    "draw-arrow": [(cap(2.6, 13.4, 11.2, 4.8, 1.6), False), (poly((14.4, 1.6), (13.0, 8.0), (8.0, 3.0)), False)],
}

EMBLEM_STYLE = {"emblem-synchronized": sync_arrows(8, 8, 5.0, 3.6)}

# 64px device tiles restyled on purpose (upstream: loud full-colour squares).
# Written to devices/64 as Catppuccin surface tiles with an accent glyph.
def _headphones():
    band = arcband(8, 8.4, 6.3, 4.9, 180, 360, round_ends=True)
    return [(band, False), (rect(1.5, 8.0, 3.6, 5.4, 1.4), False),
            (rect(10.9, 8.0, 3.6, 5.4, 1.4), False)]


DEVICE_TILES = {
    "audio-headphones": _headphones(),
    # same as headphones: Plasma reports AirPods as "headphones" though they have
    # a mic, so a mic boom on one type only would be misleading
    "audio-headset": _headphones(),
}
