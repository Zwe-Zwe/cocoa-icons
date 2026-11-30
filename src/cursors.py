"""Cocoa cursors: tailless "Curve" arrow heads in solid accent, no outline.

Every cursor is drawn on a 32x32 grid. The arrow-based cursors have their
hotspot at the tip (4,4); symmetric ones at the centre. build.py renders each
cursor at every size in SIZES and writes Xcursor files (see build_cursors).

CURSORS maps a file name to (hotspot, frames): frames is a list of SVG bodies
(one for a still cursor, several for an animated one). LINKS maps the other
names apps ask for (X11 core names, CSS names, Qt hashes) to one of those files.
"""
import math

SIZES = [24, 28, 32, 36, 37, 40, 48, 56, 64, 72, 96]   # 37 = 24 at 1.55 scale
FRAME_MS = 45                                            # animation frame delay
FRAMES = 16

def shadow(size=32, rim="#11111b"):
    """filter "sh": a dark hairline exactly ~1px wide at this pixel size (keeps
    the light accent shape crisp on any background) plus a tight drop shadow."""
    k = 32 / size                      # one output pixel in grid units
    return (f'<filter id="sh" x="-40%" y="-40%" width="180%" height="190%">'
            f'<feMorphology in="SourceAlpha" operator="dilate" radius="{.75 * k:.3f}" result="d"/>'
            f'<feFlood flood-color="{rim}" flood-opacity=".8"/><feComposite in2="d" operator="in" result="rim"/>'
            f'<feGaussianBlur in="d" stdDeviation="{.75 * k:.3f}"/><feOffset dy="{.9 * k:.3f}" result="b"/>'
            f'<feComponentTransfer in="b" result="s"><feFuncA type="linear" slope=".38"/></feComponentTransfer>'
            f'<feMerge><feMergeNode in="s"/><feMergeNode in="rim"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


SHADOW = shadow(48)


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy)
    return dx / l, dy / l


def _at(p, u, r):
    return p[0] + u[0] * r, p[1] + u[1] * r


def _rot(p, deg, o=(4, 4)):
    a = math.radians(deg); x, y = p[0] - o[0], p[1] - o[1]
    return o[0] + x * math.cos(a) - y * math.sin(a), o[1] + x * math.sin(a) + y * math.cos(a)


def head_path(tilt=0.0, grow=1.0, T=(4, 4), W1=(25.6, 11.8), W2=(11.8, 25.6), c1=(17.4, 13.4), c2=(13.4, 17.4),
              rt=0.9, rw=2.1):
    """sharp-ish tip, round wing ends, smooth concave back (one cubic).
    tilt turns the head clockwise around the tip (0 = symmetric on the diagonal)."""
    big = lambda q: (T[0] + (q[0] - T[0]) * grow, T[1] + (q[1] - T[1]) * grow)
    W1, W2, c1, c2 = (_rot(big(q), tilt, T) for q in (W1, W2, c1, c2))
    A1 = _at(W1, _unit(W1, T), rw); B1 = _at(W1, _unit(W1, c1), rw)
    A2 = _at(W2, _unit(W2, c2), rw); B2 = _at(W2, _unit(W2, T), rw)
    A3 = _at(T, _unit(T, W2), rt); B3 = _at(T, _unit(T, W1), rt)
    f = lambda p: f"{p[0]:.2f},{p[1]:.2f}"
    return (f"M{f(B3)}L{f(A1)}Q{f(W1)} {f(B1)}C{f(c1)} {f(c2)} {f(A2)}Q{f(W2)} {f(B2)}"
            f"L{f(A3)}Q{f(T)} {f(B3)}Z")


TILT = 20                       # left edge upright, like the classic pointer
HEAD = head_path(TILT, 1.1)     # the pointer (a little larger: more pixels, crisper)
HEAD_SYM = head_path(0)         # small heads on resize/move arrows
W = 2.4  # one stroke weight for the whole set


class Cur:
    """one cursor; holes cut a gap in the arrow heads around badges."""
    def __init__(self, acc):
        self.acc, self.defs, self.parts, self.holes, self.n = acc, [], [], [], 0

    def head(self, s=1.0, rot=0, x=4, y=4, sym=False):
        d = HEAD_SYM if sym else HEAD
        self.parts.append((f'<path transform="translate({x} {y}) rotate({rot}) scale({s}) translate(-4 -4)" '
                           f'd="{d}" fill="{self.acc}"/>', True))
        return self

    def add(self, svg):
        self.parts.append((svg, False)); return self

    def hole(self, cx, cy, r):
        self.holes.append((cx, cy, r)); return self

    def svg(self):
        out = "".join(self.defs)
        if self.holes:
            out += ('<mask id="km" maskUnits="userSpaceOnUse" x="-8" y="-8" width="48" height="48">'
                    '<rect x="-8" y="-8" width="48" height="48" fill="#fff"/>' +
                    "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#000"/>' for x, y, r in self.holes) + "</mask>")
            heads = "".join(p for p, k in self.parts if k)
            return f"<defs>{out}</defs>" + f'<g mask="url(#km)">{heads}</g>' + "".join(p for p, k in self.parts if not k)
        return f"<defs>{out}</defs>" + "".join(p for p, _ in self.parts)


def ln(col, *pts, w=W):
    d = "M" + "L".join(f"{x},{y}" for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def comet(col, cx, cy, R, w, start=0, n=14, sweep=290):
    """spinner arc that fades toward its tail; start rotates it (degrees)."""
    out = []
    for i in range(n):
        a0 = start - 90 - sweep + sweep * i / n
        a1 = start - 90 - sweep + sweep * (i + 1) / n + (1 if i < n - 1 else 0)
        p0 = (cx + R * math.cos(math.radians(a0)), cy + R * math.sin(math.radians(a0)))
        p1 = (cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1)))
        cap = "round" if i == n - 1 else "butt"
        out.append(f'<path d="M{p0[0]:.2f},{p0[1]:.2f}A{R},{R} 0 0 1 {p1[0]:.2f},{p1[1]:.2f}" fill="none" '
                   f'stroke="{col}" stroke-opacity="{(i + 1) / n:.2f}" stroke-width="{w}" stroke-linecap="{cap}"/>')
    return "".join(out)


def question(col, cx, cy, s=1.0):
    """a "?" as paths (no font needed)."""
    return (f'<path d="M{cx - 1.9 * s},{cy - 1.5 * s}A{1.95 * s},{1.95 * s} 0 1 1 {cx + .3 * s},{cy + .4 * s}'
            f'Q{cx},{cy + .6 * s} {cx},{cy + 1.3 * s}" fill="none" stroke="{col}" stroke-width="{1.7 * s}" '
            f'stroke-linecap="round" stroke-linejoin="round"/><circle cx="{cx}" cy="{cy + 3.2 * s}" r="{1.05 * s}" fill="{col}"/>')


TIP, MID = (4, 4), (16, 16)
BX, BY = 22.2, 26.0  # badge centre, off the back of the head


def cursors(acc, red, dark="#11111b"):
    """file name -> (hotspot on the 32 grid, [svg body per frame])."""
    k = dark
    badge = lambda inner: f'<circle cx="{BX}" cy="{BY}" r="5.6" fill="{acc}"/>{inner}'
    with_badge = lambda inner: Cur(acc).head().hole(BX, BY, 7.2).add(badge(inner)).svg()

    def resize(rot):
        c = Cur(acc)
        c.add(f'<g transform="rotate({rot} 16 16)">' + ln(acc, (16, 10.4), (16, 21.6), w=2.2) + "</g>")
        a = math.radians(rot)
        for r_, x, y in ((45, 16, 3.4), (225, 16, 28.6)):
            dx, dy = x - 16, y - 16
            c.head(.44, r_ + rot, 16 + dx * math.cos(a) - dy * math.sin(a), 16 + dx * math.sin(a) + dy * math.cos(a), sym=True)
        return c.svg()

    ibeam = (ln(acc, (16, 7.4), (16, 24.6), w=2.2) +
             f'<path d="M12.2,5.2Q16,5.2 16,7.6Q16,5.2 19.8,5.2M12.2,26.8Q16,26.8 16,24.4Q16,26.8 19.8,26.8" '
             f'fill="none" stroke="{acc}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    mv = Cur(acc)
    for r_, x, y in ((45, 16, 3.6), (225, 16, 28.4), (-45, 3.6, 16), (135, 28.4, 16)):
        mv.head(.36, r_, x, y, sym=True)
    zoom = lambda plus: (f'<circle cx="13.6" cy="13.6" r="7.6" fill="none" stroke="{acc}" stroke-width="2.6"/>'
                         + ln(acc, (19.4, 19.4), (26.4, 26.4), w=3.4) + ln(acc, (10.6, 13.6), (16.6, 13.6), w=2.2)
                         + (ln(acc, (13.6, 10.6), (13.6, 16.6), w=2.2) if plus else ""))
    spin = [i * 360 / FRAMES for i in range(FRAMES)]
    return {
        "default": (TIP, [Cur(acc).head().svg()]),
        "pointer": (TIP, [Cur(acc).head().hole(21.2, 25.4, 4.6).add(f'<circle cx="21.2" cy="25.4" r="2.9" fill="{acc}"/>').svg()]),
        "text": (MID, [ibeam]),
        "vertical-text": (MID, [f'<g transform="rotate(90 16 16)">{ibeam}</g>']),
        "wait": (MID, [comet(acc, 16, 16, 9, 3.6, a) for a in spin]),
        "progress": (TIP, [Cur(acc).head().hole(BX, BY, 7.2).add(comet(acc, BX, BY, 4.4, 2.4, a, 10)).svg() for a in spin]),
        "help": (TIP, [with_badge(question(k, BX, BY - .9, .95))]),
        "copy": (TIP, [with_badge(ln(k, (BX, BY - 2.8), (BX, BY + 2.8), w=1.9) + ln(k, (BX - 2.8, BY), (BX + 2.8, BY), w=1.9))]),
        "alias": (TIP, [with_badge(f'<path d="M{BX - 2.4},{BY + 2.4}L{BX + 2.2},{BY - 2.2}M{BX - .6},{BY - 2.4}'
                                   f'H{BX + 2.4}V{BY + .6}" fill="none" stroke="{k}" stroke-width="1.8" '
                                   f'stroke-linecap="round" stroke-linejoin="round"/>')]),
        "context-menu": (TIP, [Cur(acc).head().hole(22.2, 26.2, 7.8).add(
            f'<rect x="16.6" y="21" width="11.4" height="10.4" rx="3.2" fill="{acc}"/>'
            + ln(k, (19.4, 24), (25.2, 24), w=1.4) + ln(k, (19.4, 26.2), (25.2, 26.2), w=1.4)
            + ln(k, (19.4, 28.4), (22.8, 28.4), w=1.4)).svg()]),
        "crosshair": (MID, [ln(acc, (16, 4), (16, 11.6)) + ln(acc, (16, 20.4), (16, 28)) + ln(acc, (4, 16), (11.6, 16))
                            + ln(acc, (20.4, 16), (28, 16)) + f'<circle cx="16" cy="16" r="1.6" fill="{acc}"/>']),
        "cell": (MID, [ln(acc, (16, 7), (16, 25), w=3.2) + ln(acc, (7, 16), (25, 16), w=3.2)]),
        "move": (MID, [mv.add(f'<circle cx="16" cy="16" r="2.4" fill="{acc}"/>').svg()]),
        "ns-resize": (MID, [resize(0)]),
        "ew-resize": (MID, [resize(90)]),
        "nwse-resize": (MID, [resize(-45)]),
        "nesw-resize": (MID, [resize(45)]),
        "grab": (MID, ["".join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{acc}"/>' for x in (12.6, 19.4) for y in (9.2, 16, 22.8))]),
        "grabbing": (MID, ["".join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{acc}"/>' for x in (13.6, 18.4) for y in (11.2, 16, 20.8))]),
        "zoom-in": ((13.6, 13.6), [zoom(True)]),
        "zoom-out": ((13.6, 13.6), [zoom(False)]),
        "not-allowed": (MID, [f'<circle cx="16" cy="16" r="9.4" fill="none" stroke="{red}" stroke-width="2.8"/>'
                              + ln(red, (9.4, 22.6), (22.6, 9.4), w=2.8)]),
    }


# every other cursor name -> one of the files above
LINKS = {
    "default": "arrow left_ptr top_left_arrow wayland-cursor center_ptr right_ptr up-arrow down-arrow left-arrow "
               "right-arrow pencil draft color-picker crosshair-old",
    "pointer": "hand hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106",
    "text": "xterm ibeam",
    "wait": "watch",
    "progress": "left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd "
                "3ecb610c1bf2410f44200f48c40d3599",
    "help": "question_arrow whats_this left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "copy": "dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8",
    "alias": "link dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8",
    "crosshair": "cross tcross cross_reverse diamond_cross",
    "cell": "plus",
    "move": "fleur all-scroll size_all dnd-move 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f",
    "ns-resize": "size_ver sb_v_double_arrow v_double_arrow n-resize s-resize top_side bottom_side row-resize split_v "
                 "size-ver 00008160000006810000408080010102",
    "ew-resize": "size_hor sb_h_double_arrow h_double_arrow e-resize w-resize left_side right_side col-resize split_h "
                 "size-hor 028006030e0e7ebffc7f7070c0600140",
    "nwse-resize": "size_fdiag bd_double_arrow nw-resize se-resize top_left_corner bottom_right_corner ul_angle lr_angle "
                   "size-fdiag c7088f0f3e6c8088236ef8e1e3e70000",
    "nesw-resize": "size_bdiag fd_double_arrow ne-resize sw-resize top_right_corner bottom_left_corner ur_angle ll_angle "
                   "size-bdiag fcf1c3c7cd4491d801f1e1c78f100000",
    "grab": "openhand 5aca4d189052212118709018842178c0",
    "grabbing": "closedhand dnd-none fcf21c00b30f7e3f83fe0dfd12e71cff 208530c400c041818281048008011002",
    "not-allowed": "forbidden no-drop dnd-no-drop crossed_circle circle X_cursor x-cursor pirate "
                   "03b6e0fcb3499374a867c041f52298f0",
}
