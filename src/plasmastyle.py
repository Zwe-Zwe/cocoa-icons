"""Cocoa Plasma Style ("Plate"): the panel, popups, tooltips and task buttons.

The look, settled on the design canvas:
  * panel: Mantle with a Surface0 hairline (all four sides when floating);
  * popups and desktop widgets: Base with a Surface0 hairline and a soft shadow,
    headers and footers in Mantle;
  * selection: solid Surface0 plates; the current item in lists takes the colour
    scheme's selection colour, the same as in apps;
  * task buttons ("Breeze top"): Breeze's layout made quieter. Every running
    app sits on a faint plate with a 2 px line on the edge away from the screen
    (the top of a bottom panel): grey when running, mauve on a Surface0 plate
    when focused, dimmer and plate-less when minimised, peach for attention;
  * apps with several windows: a small solid accent dot with a "+" cut in, at
    the panel edge under the icon (Plasma's group-expander overlay). Plasma only
    says "more than one", so the mark never looks like a window count;
  * active tabs / system tray popups: a translucent plate with the same accent
    line on the edge away from the screen;
  * tooltips: Base with a hairline, as app tooltips;
  * sliders: a 4 px track, accent fill and a solid round accent handle;
  * every corner 3 px, the same as the window decoration.

Colours are written straight into the SVGs (one style per flavour and accent),
so nothing depends on the system colour scheme; the bundled `colors` file makes
Plasma's text match. Anything this style leaves out falls back to Breeze, whose
SVGs follow that `colors` file.

Each frame is drawn as nine separate pieces (corners, edges, centre) of filled
shapes with no strokes and no transforms, since Plasma sizes every piece from
its element's bounding box.
"""

R = 3        # corner radius, as the window decoration
K = 8        # length of the stretchable edges / centre in the source drawings


def _corner(cw, ch, r, inset, fx, fy, ox, oy):
    """Path for one rounded corner piece of size cw x ch at (ox, oy).
    Drawn for the top-left corner and mirrored by fx/fy (flip x / flip y);
    `inset` pulls the shape in from the outer edges (for the fill inside a border)."""
    i = inset
    rr = max(r - i, 0)
    pts = [(i, ch), (i, r), None, (r, i), (cw, i), (cw, ch)]   # None marks the arc
    out, sweep = [], 1 if fx == fy else 0
    def m(p):
        x, y = p
        return (ox + (cw - x if fx else x), oy + (ch - y if fy else y))
    for n, p in enumerate(pts):
        if p is None:
            continue
        x, y = m(p)
        if n == 0:
            out.append(f"M{x:g},{y:g}")
        elif pts[n - 1] is None:
            out.append(f"A{rr:g},{rr:g} 0 0 {sweep} {x:g},{y:g}" if rr else f"L{x:g},{y:g}")
        else:
            out.append(f"L{x:g},{y:g}")
    return "".join(out) + "Z"


def _paint(col, op=1.0):
    return f'fill="{col}"' + (f' fill-opacity="{op:g}"' if op != 1 else "")


def frame(p, ox, oy, fill, *, op=1.0, border=None, cw=4, ch=4, k=K, r=R,
          bar=None, side="south", hints=None):
    """Nine elements `<p>topleft` ... `<p>center` for a rounded plate.
    border: hairline colour (1 px on every side); bar: (colour, length-free) a
    2 px indicator along the `side` edge piece, inset 1 px from the edge."""
    W, H = 2 * cw + k, 2 * ch + k
    xs, ys = (ox, ox + cw, ox + cw + k), (oy, oy + ch, oy + ch + k)
    sw, sh = (cw, k, cw), (ch, k, ch)
    names = {(0, 0): "topleft", (1, 0): "top", (2, 0): "topright",
             (0, 1): "left", (1, 1): "center", (2, 1): "right",
             (0, 2): "bottomleft", (1, 2): "bottom", (2, 2): "bottomright"}
    el = []
    for (cx, cy), nm in names.items():
        x, y, w, h = xs[cx], ys[cy], sw[cx], sh[cy]
        g = []
        if cx != 1 and cy != 1:                       # a corner
            fx, fy = cx == 2, cy == 2
            if border:
                g.append(f'<path d="{_corner(w, h, r, 0, fx, fy, x, y)}" {_paint(border)}/>')
                g.append(f'<path d="{_corner(w, h, r, 1, fx, fy, x, y)}" {_paint(fill, op)}/>')
            else:
                g.append(f'<path d="{_corner(w, h, r, 0, fx, fy, x, y)}" {_paint(fill, op)}/>')
        else:                                         # an edge or the centre
            if border and (cx, cy) != (1, 1):
                g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {_paint(border)}/>')
                bx, by, bw, bh = x, y, w, h
                if cy == 0: by, bh = y + 1, h - 1
                if cy == 2: bh = h - 1
                if cx == 0: bx, bw = x + 1, w - 1
                if cx == 2: bw = w - 1
                g.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" {_paint(fill, op)}/>')
            else:
                g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {_paint(fill, op)}/>')
            if bar:
                col = bar
                if side == "south" and (cx, cy) == (1, 2):
                    g.append(f'<rect x="{x}" y="{y + h - 3}" width="{w}" height="2" rx="1" fill="{col}"/>')
                if side == "north" and (cx, cy) == (1, 0):
                    g.append(f'<rect x="{x}" y="{y + 1}" width="{w}" height="2" rx="1" fill="{col}"/>')
                if side == "west" and (cx, cy) == (0, 1):
                    g.append(f'<rect x="{x + 1}" y="{y}" width="2" height="{h}" rx="1" fill="{col}"/>')
                if side == "east" and (cx, cy) == (2, 1):
                    g.append(f'<rect x="{x + w - 3}" y="{y}" width="2" height="{h}" rx="1" fill="{col}"/>')
        el.append(f'<g id="{p}{nm}">{"".join(g)}</g>')
    if hints:
        t, b, l, rt = hints
        hx, hy = ox + W + 4, oy
        el.append(f'<rect id="{p}hint-top-margin" x="{hx}" y="{hy}" width="2" height="{t}" fill="#f0f" fill-opacity="0"/>')
        el.append(f'<rect id="{p}hint-bottom-margin" x="{hx + 3}" y="{hy}" width="2" height="{b}" fill="#f0f" fill-opacity="0"/>')
        el.append(f'<rect id="{p}hint-left-margin" x="{hx}" y="{hy + 12}" width="{l}" height="2" fill="#f0f" fill-opacity="0"/>')
        el.append(f'<rect id="{p}hint-right-margin" x="{hx}" y="{hy + 15}" width="{rt}" height="2" fill="#f0f" fill-opacity="0"/>')
    return "".join(el), W + 24, H


def shadow(ox, oy, s, alpha, k=K):
    """`shadow-*` elements: a soft drop shadow s px wide around the frame."""
    stops = lambda gid: (f'<stop offset="0" stop-color="#000" stop-opacity="{alpha:g}"/>'
                         f'<stop offset=".45" stop-color="#000" stop-opacity="{alpha * .4:g}"/>'
                         f'<stop offset="1" stop-color="#000" stop-opacity="0"/>')
    defs, el = [], []
    xs, ys = (ox, ox + s, ox + s + k), (oy, oy + s, oy + s + k)
    sizes = (s, k, s)
    names = {(0, 0): "topleft", (1, 0): "top", (2, 0): "topright",
             (0, 1): "left", (1, 1): "center", (2, 1): "right",
             (0, 2): "bottomleft", (1, 2): "bottom", (2, 2): "bottomright"}
    for (cx, cy), nm in names.items():
        x, y, w, h = xs[cx], ys[cy], sizes[cx], sizes[cy]
        gid = f"sg-{nm}"
        if (cx, cy) == (1, 1):
            el.append(f'<rect id="shadow-center" x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>')
            continue
        if cx != 1 and cy != 1:          # corner: radial from the inner corner
            fx = x + (s if cx == 0 else 0)
            fy = y + (s if cy == 0 else 0)
            defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{fx}" cy="{fy}" r="{s}">{stops(gid)}</radialGradient>')
        else:                            # edge: linear away from the frame
            if cy == 0: a = (x, y + s, x, y)
            elif cy == 2: a = (x, y, x, y + s)
            elif cx == 0: a = (x + s, y, x, y)
            else: a = (x, y, x + s, y)
            defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{a[0]}" y1="{a[1]}" x2="{a[2]}" y2="{a[3]}">{stops(gid)}</linearGradient>')
        el.append(f'<rect id="shadow-{nm}" x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{gid})"/>')
    hx = ox + 2 * s + k + 4
    for n, sd in enumerate(("top", "bottom", "left", "right")):
        if sd in ("top", "bottom"):
            el.append(f'<rect id="shadow-hint-{sd}-margin" x="{hx + 3 * n}" y="{oy}" width="2" height="{s}" fill="#f0f" fill-opacity="0"/>')
        else:
            el.append(f'<rect id="shadow-hint-{sd}-margin" x="{hx}" y="{oy + s + 3 * n}" width="{s}" height="2" fill="#f0f" fill-opacity="0"/>')
    return "".join(defs), "".join(el)


def svg(parts, defs=""):
    body = "".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">'
            f'<defs>{defs}</defs>{body}'
            # without this Plasma tiles the edge pieces, which turns an indicator bar into dashes
            '<rect id="hint-stretch-borders" x="390" y="390" width="2" height="2" fill-opacity="0"/></svg>')


def files(pal, accent, light, selection):
    """{relative path: svg text} for one flavour palette and accent; `selection` is
    the colour scheme's selection colour (hex), so Plasma and apps select alike."""
    acc = pal[accent]
    # running-window dot: Overlay1 (Overlay2 in Latte) keeps 3:1 against the panel
    dot = pal["overlay2"] if light else pal["overlay1"]
    dim = pal["overlay1"] if light else pal["overlay0"]
    sh_a = .16 if light else .45
    attention = pal["peach"]
    F = {}

    def framed(fill, border, margins, s=10, extra=None):
        m, w, h = frame("", 40, 40, fill, border=border, hints=margins)
        d, sm = shadow(0, 140, s, sh_a)
        return svg([m, sm] + ([extra] if extra else []), d)

    # popups (Kickoff, tray, calendar ...), desktop widgets, tooltips
    F["dialogs/background.svg"] = framed(pal["base"], pal["surface0"], (6, 6, 6, 6))
    F["widgets/background.svg"] = framed(pal["base"], pal["surface0"], (10, 10, 10, 10))
    F["widgets/tooltip.svg"] = framed(pal["base"], pal["surface0"], (6, 6, 8, 8), s=8)   # as app tooltips
    # panel: hairline toward the desktop; all sides and a shadow when floating
    F["widgets/panel-background.svg"] = framed(pal["mantle"], pal["surface0"], (4, 4, 4, 4), s=8)

    # Mantle header / footer bands inside popups
    hm, _, hh = frame("header-", 0, 0, pal["mantle"], border=pal["surface0"])
    fm, _, _ = frame("footer-", 0, hh + 8, pal["mantle"], border=pal["surface0"])
    hints = ('<rect id="hint-top-margin" x="80" y="0" width="2" height="6" fill-opacity="0"/>'
             '<rect id="hint-bottom-margin" x="84" y="0" width="2" height="6" fill-opacity="0"/>'
             '<rect id="hint-left-margin" x="80" y="10" width="6" height="2" fill-opacity="0"/>'
             '<rect id="hint-right-margin" x="80" y="14" width="6" height="2" fill-opacity="0"/>')
    F["widgets/plasmoidheading.svg"] = svg([hm, fm, hints])

    # task buttons ("Breeze top"): every corner piece is `long` px wide, so a
    # 40 px button keeps a line of 40 - 2*long px (it stretches with the button).
    # The line sits on the edge away from the screen, as Breeze's does.
    faint = pal["surface2"] if light else pal["surface1"]
    states = {
        "focus": dict(fill=pal["surface0"], bar=acc, long=5),
        "normal": dict(fill=pal["text"], op=.06, bar=dim, long=8),
        "hover": dict(fill=acc, op=.16, bar=dot, long=8),
        "minimized": dict(fill="#000000", op=0, bar=faint, long=8),
        "attention": dict(fill=attention, op=.18, bar=attention, long=5),
        "progress": dict(fill=pal["green"], op=.3, bar=None, long=4),
    }
    far = {"south": "north", "north": "south", "west": "east", "east": "west"}
    parts, y = [], 0
    for orient, side in (("", "south"), ("north-", "north"), ("west-", "west"), ("east-", "east")):
        x = 0
        for st, o in states.items():
            vertical = side in ("west", "east")
            cw, ch = (4, o["long"]) if vertical else (o["long"], 4)
            m, w, h = frame(f"{orient}{st}-", x, y, o["fill"], op=o.get("op", 1), bar=o["bar"],
                            side=far[side], cw=cw, ch=ch, k=40 - 2 * o["long"], hints=(3, 3, 3, 3))
            parts.append(m)
            x += w + 8
        y += 60
    # apps with several windows: Plasma lays `group-expander-<edge>` over the button,
    # centred on the panel edge at its natural size. The mark is a 6.8 px accent dot
    # with a "+" cut in (drawn in the panel colour), touching the screen-side edge.
    gy = y + 10
    def plusdot(cx, cy):
        a = 1.6
        return (f'<circle cx="{cx}" cy="{cy}" r="3.4" fill="{acc}"/>'
                f'<path d="M{cx - a:g},{cy}H{cx + a:g}M{cx},{cy - a:g}V{cy + a:g}" stroke="{pal["mantle"]}" '
                f'stroke-width="1.1" stroke-linecap="round" fill="none"/>')
    clear = lambda x, y_, w, h: f'<rect x="{x}" y="{y_}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
    parts.append(f'<g id="group-expander-bottom">{clear(0, gy, 12, 8)}{plusdot(6, gy + 4.5)}</g>')
    parts.append(f'<g id="group-expander-top">{clear(20, gy, 12, 8)}{plusdot(26, gy + 3.5)}</g>')
    parts.append(f'<g id="group-expander-left">{clear(40, gy, 8, 12)}{plusdot(43.5, gy + 6)}</g>')
    parts.append(f'<g id="group-expander-right">{clear(60, gy, 8, 12)}{plusdot(64.5, gy + 6)}</g>')
    F["widgets/tasks.svg"] = svg(parts)

    # list and grid items (Kickoff, the tray, settings lists)
    parts = []
    for n, (st, fill, op) in enumerate((("normal", "#000000", 0), ("hover", pal["surface0"], 1),
                                        ("selected", selection, 1), ("selected+hover", selection, 1))):
        m, _, _ = frame(f"{st}-", n * 40, 0, fill, op=op)
        parts.append(m)
    F["widgets/viewitem.svg"] = svg(parts)

    # active tabs & open system tray popups: a translucent plate (it blends to about
    # Surface0 on Mantle) with the task buttons' accent line on the edge away from
    # the screen, as Breeze. Must stay translucent because Plasma's Peek at Desktop /
    # Minimize All applet draws `widgets/tabbar` on top of its icon.
    parts, x = [], 0
    for sd in ("north", "south", "west", "east"):
        vertical = sd in ("west", "east")
        cw, ch = (4, 8) if vertical else (8, 4)
        m, w, _ = frame(f"{sd}-active-tab-", x, 0, pal["text"], op=.15, bar=acc, side=far[sd],
                        cw=cw, ch=ch, k=14, hints=(6, 6, 10, 10))
        parts.append(m)
        x += w + 8
    F["widgets/tabbar.svg"] = svg(parts)

    # sliders: 4 px track, accent fill, solid round handle
    gm, _, _ = frame("groove-", 0, 0, pal["surface2"], cw=2, ch=2, k=2, r=2)
    hm, _, _ = frame("groove-highlight-", 20, 0, acc, cw=2, ch=2, k=2, r=2)
    def dot(id_, cx, cy, body):
        return f'<g id="{id_}">{body.format(cx=cx, cy=cy)}</g>'
    handle = '<circle cx="{cx}" cy="{cy}" r="8" fill="' + acc + '"/>'
    hover = ('<circle cx="{cx}" cy="{cy}" r="8" fill="' + acc + '"/>'
             '<circle cx="{cx}" cy="{cy}" r="8" fill="' + pal["text"] + '" fill-opacity=".18"/>')
    focus = ('<path d="M{cx},{cy}m-10,0a10,10 0 1,0 20,0a10,10 0 1,0 -20,0z'
             'M{cx},{cy}m-8,0a8,8 0 1,1 16,0a8,8 0 1,1 -16,0z" fill="' + acc + '" fill-opacity=".35" fill-rule="evenodd"/>')
    parts = [gm, hm,
             dot("horizontal-slider-handle", 60, 20, handle), dot("vertical-slider-handle", 90, 20, handle),
             dot("horizontal-slider-hover", 60, 50, hover), dot("vertical-slider-hover", 90, 50, hover),
             dot("horizontal-slider-focus", 60, 84, focus), dot("vertical-slider-focus", 90, 84, focus),
             '<rect id="horizontal-slider-shadow" x="52" y="112" width="16" height="16" fill-opacity="0"/>',
             '<rect id="vertical-slider-shadow" x="82" y="112" width="16" height="16" fill-opacity="0"/>',
             '<circle id="hint-handle-size" cx="130" cy="20" r="8" fill-opacity="0"/>']
    F["widgets/slider.svg"] = svg(parts)
    return F


def metadata(ident, name, desc, version):
    import json
    return json.dumps({
        "KPlugin": {
            "Authors": [{"Name": "Cocoa"}],
            "Category": "",
            "Description": desc,
            "EnabledByDefault": True,
            "Id": ident,
            "License": "GPL-3.0",
            "Name": name,
            "Version": version,
            "Website": "https://github.com/Zwe-Zwe/cocoa-icons",
        },
        "X-Plasma-API": "5.0",
        "X-Plasma-API-Minimum-Version": "6.0",
    }, indent=4) + "\n"
