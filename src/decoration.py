"""Cocoa window decoration (Aurorae): direction "C · Glyph".

No button shapes, thin 1.5 px glyphs; a soft rounded plate appears on hover
(Surface0, Red for close). Title left-aligned after the app icon. Active vs
inactive by value: Mantle bar / Text title vs Crust bar / Overlay0 title.

Layout (4 px grid): bar 36 = 6 + 24 + 6, buttons 30x24 with 4 px spacing,
edge inset 10, window radius 3 (top corners), 1 px Surface0 edge. The shadow
is drawn in the frame padding with gradients (no SVG filters), stronger and
lower on the active window.

files(pal, name, title) returns {filename: text} for one Aurorae theme.
"""

# ---------------------------------------------------------------- layout
PL = PR = 22        # shadow padding left/right
PT, PB = 14, 30     # shadow padding top/bottom (light comes from above)
R = 10              # corner piece size
RAD = 3             # window corner radius (top corners), 0..R
PLATE_R = 3         # hover plate radius
GLYPH_R = .08       # maximise/restore glyph corner, x glyph size
BAR = 36            # title bar height
EDGE = 1            # visible frame edge (BorderLeft/Right/Bottom)
BW, BH = 30, 24     # button size
LW = PL + R         # left/right piece width (the part past PL+EDGE sits under the window)
TH = PT + BAR       # top piece height
BTM = PB + R        # bottom piece height


def _rgba(a):
    return f'stop-color="#000" stop-opacity="{a:.3f}"'


# shadow falloff: alpha at the window edge -> 0 at the padding's outer edge
FALL = [(0.0, 0.0), (0.35, 0.05), (0.62, 0.16), (0.84, 0.32), (1.0, 0.46)]


def _stops(strength, rev=False):
    pts = FALL if not rev else [(1 - o, a) for o, a in reversed(FALL)]
    return "".join(f'<stop offset="{o:.3f}" {_rgba(a * strength)}/>' for o, a in pts)


class Frame:
    """collects one frame (prefix) of decoration.svg."""
    def __init__(self, prefix, pal, active):
        self.p, self.pal, self.active = prefix, pal, active
        self.s = 1.0 if active else 0.55
        self.bar = pal["mantle"] if active else pal["crust"]
        self.edge = pal["surface0"] if active else pal["mantle"]
        self.defs, self.parts, self.n = [], [], 0
        self.ox = 0  # x offset of this frame on the canvas

    def gid(self):
        self.n += 1
        return f"{self.p}g{self.n}"

    def lin(self, x1, y1, x2, y2, rev=False):
        g = self.gid()
        self.defs.append(f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" '
                         f'y2="{y2}">{_stops(self.s, rev)}</linearGradient>')
        return f"url(#{g})"

    def rad(self, cx, cy, rx, ry, inner):
        """elliptical radial: alpha follows FALL from the inner radius outwards."""
        g = self.gid()
        stops = "".join(f'<stop offset="{inner + (1 - inner) * (1 - o):.3f}" {_rgba(a * self.s)}/>'
                        for o, a in reversed(FALL))
        self.defs.append(f'<radialGradient id="{g}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{rx}" '
                         f'gradientTransform="translate({cx} {cy}) scale(1 {ry / rx}) translate({-cx} {-cy})">'
                         f'<stop offset="0" {_rgba(FALL[-1][1] * self.s)}/>{stops}</radialGradient>')
        return f"url(#{g})"

    def piece(self, name, x, y, w, h, body):
        """one element; an invisible rect pins its bounds."""
        self.parts.append(f'<g id="{self.p}-{name}" transform="translate({self.ox + x} {y})">'
                          f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>{body}</g>')


def normal_frame(prefix, pal, active, ox):
    global RI
    RI = max(RAD, 1)   # inner edge radius + 1
    f = Frame(prefix, pal, active)
    f.ox = ox
    bar, edge = f.bar, f.edge
    full = f'fill="#000" fill-opacity="{FALL[-1][1] * f.s:.3f}"'
    # top-left: radial corner shadow off the window corner, straight shadows beside it,
    # full shadow in the pocket outside the arc, then the rounded bar corner
    tl = (f'<rect width="{PL}" height="{PT}" fill="{f.rad(PL, PT, PL, PT, 0)}"/>'
          f'<rect x="{PL}" width="{R}" height="{PT}" fill="{f.lin(0, 0, 0, PT)}"/>'
          f'<rect y="{PT}" width="{PL}" height="{BAR}" fill="{f.lin(0, 0, PL, 0)}"/>'
          f'<rect x="{PL}" y="{PT}" width="{RAD}" height="{RAD}" {full}/>'
          f'<path d="M{PL},{TH}V{PT + RAD}A{RAD},{RAD} 0 0 1 {PL + RAD},{PT}H{LW}V{TH}Z" fill="{bar}"/>'
          f'<path d="M{PL},{TH}V{PT + RAD}A{RAD},{RAD} 0 0 1 {PL + RAD},{PT}H{LW}V{PT + 1}H{PL + RI}'
          f'A{RI - 1},{RI - 1} 0 0 0 {PL + 1},{PT + RI}V{TH}Z" fill="{edge}"/>')
    f.piece("topleft", 0, 0, LW, TH, tl)
    tr = (f'<rect x="{R}" width="{PR}" height="{PT}" fill="{f.rad(R, PT, PR, PT, 0)}"/>'
          f'<rect width="{R}" height="{PT}" fill="{f.lin(0, 0, 0, PT)}"/>'
          f'<rect x="{R}" y="{PT}" width="{PR}" height="{BAR}" fill="{f.lin(LW, 0, R, 0)}"/>'
          f'<rect x="{R - RAD}" y="{PT}" width="{RAD}" height="{RAD}" {full}/>'
          f'<path d="M{R},{TH}V{PT + RAD}A{RAD},{RAD} 0 0 0 {R - RAD},{PT}H0V{TH}Z" fill="{bar}"/>'
          f'<path d="M{R},{TH}V{PT + RAD}A{RAD},{RAD} 0 0 0 {R - RAD},{PT}H0V{PT + 1}H{R - RI}'
          f'A{RI - 1},{RI - 1} 0 0 1 {R - 1},{PT + RI}V{TH}Z" fill="{edge}"/>')
    f.piece("topright", 0, 0, LW, TH, tr)   # placed later on the canvas
    top = (f'<rect width="10" height="{PT}" fill="{f.lin(0, 0, 0, PT)}"/>'
           f'<rect y="{PT}" width="10" height="{BAR}" fill="{bar}"/>'
           f'<rect y="{PT}" width="10" height="1" fill="{edge}"/>')
    f.piece("top", 0, 0, 10, TH, top)
    left = (f'<rect width="{PL}" height="10" fill="{f.lin(0, 0, PL, 0)}"/>'
            f'<rect x="{PL}" width="{EDGE}" height="10" fill="{edge}"/>')
    f.piece("left", 0, 0, LW, 10, left)
    right = (f'<rect x="{R}" width="{PR}" height="10" fill="{f.lin(LW, 0, R, 0)}"/>'
             f'<rect x="{R - EDGE}" width="{EDGE}" height="10" fill="{edge}"/>')
    f.piece("right", 0, 0, LW, 10, right)
    bottom = (f'<rect y="{R}" width="10" height="{PB}" fill="{f.lin(0, BTM, 0, R)}"/>'
              f'<rect y="{R - EDGE}" width="10" height="{EDGE}" fill="{edge}"/>')
    f.piece("bottom", 0, 0, 10, BTM, bottom)
    bl = (f'<rect width="{PL}" height="{R}" fill="{f.lin(0, 0, PL, 0)}"/>'
          f'<rect x="{PL}" y="{R}" width="{R}" height="{PB}" fill="{f.lin(0, BTM, 0, R)}"/>'
          f'<rect y="{R}" width="{PL}" height="{PB}" fill="{f.rad(PL, R, PL, PB, 0)}"/>'
          f'<path d="M{PL},0V{R}H{LW}V{R - 1}H{PL + 1}V0Z" fill="{edge}"/>')
    f.piece("bottomleft", 0, 0, LW, BTM, bl)
    br = (f'<rect x="{R}" width="{PR}" height="{R}" fill="{f.lin(LW, 0, R, 0)}"/>'
          f'<rect width="{R}" height="{PB}" y="{R}" fill="{f.lin(0, BTM, 0, R)}"/>'
          f'<rect x="{R}" y="{R}" width="{PR}" height="{PB}" fill="{f.rad(R, R, PR, PB, 0)}"/>'
          f'<path d="M{R},0V{R}H0V{R - 1}H{R - 1}V0Z" fill="{edge}"/>')
    f.piece("bottomright", 0, 0, LW, BTM, br)
    f.piece("center", 0, 0, 10, 10, f'<rect width="10" height="10" fill="{pal["base"]}"/>')
    return f


def maximized_frame(prefix, pal, active, ox):
    """maximised: just the bar, no shadow, no corners, no edges."""
    f = Frame(prefix, pal, active)
    f.ox = ox
    bar = f.bar
    # KWin draws only the center element (NoBorder), stretched over the bar
    for n in ("topleft", "top", "topright", "left", "right", "bottomleft", "bottom", "bottomright"):
        f.piece(n, 0, 0, 1, 1, "")
    f.piece("center", 0, 0, 10, 10, f'<rect width="10" height="10" fill="{bar}"/>')
    return f


def decoration_svg(pal):
    frames = [normal_frame("decoration", pal, True, 0), normal_frame("decoration-inactive", pal, False, 200),
              maximized_frame("decoration-maximized", pal, True, 400),
              maximized_frame("decoration-maximized-inactive", pal, False, 500)]
    # spread pieces out on the canvas so no two overlap (bounds are what FrameSvg reads)
    out, defs = [], []
    for fr in frames:
        defs += fr.defs
        y = 0
        for i, part in enumerate(fr.parts):
            out.append(part.replace(f'transform="translate({fr.ox} 0)"', f'transform="translate({fr.ox} {y})"', 1))
            y += 60
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600">'
            f'<defs>{"".join(defs)}</defs>{"".join(out)}</svg>')


# ---------------------------------------------------------------- buttons
def _g(kind, c, cx, cy, s=10, sw=1.5):
    h = s / 2
    st = f'stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "minimize":
        return f'<path d="M{cx - h},{cy + h * .15}H{cx + h}" {st}/>'
    if kind in ("maximize", "restore"):   # crisp corners: the glyph radius alone sets the rounding
        st = st.replace('stroke-linejoin="round"', 'stroke-linejoin="miter"')
    if kind == "maximize":
        return f'<rect x="{cx - h * .85}" y="{cy - h * .85}" width="{s * .85}" height="{s * .85}" rx="{s * GLYPH_R}" {st}/>'
    if kind == "restore":
        q = s * GLYPH_R * .9
        return (f'<rect x="{cx - h}" y="{cy - h * .45}" width="{s * .72}" height="{s * .72}" rx="{s * GLYPH_R * .9}" {st}/>'
                f'<path d="M{cx - h * .45},{cy - h}H{cx + h - q}Q{cx + h},{cy - h} {cx + h},{cy - h + q}V{cy + h * .45}" {st}/>')
    if kind == "close":
        k = h * .8
        return f'<path d="M{cx - k},{cy - k}L{cx + k},{cy + k}M{cx + k},{cy - k}L{cx - k},{cy + k}" {st}/>'
    if kind == "keepabove":
        return (f'<path d="M{cx - h},{cy - h}H{cx + h}" {st}/>'
                f'<path d="M{cx - h * .7},{cy + h * .6}L{cx},{cy - h * .15}L{cx + h * .7},{cy + h * .6}" {st}/>')
    if kind == "keepbelow":
        return (f'<path d="M{cx - h},{cy + h}H{cx + h}" {st}/>'
                f'<path d="M{cx - h * .7},{cy - h * .6}L{cx},{cy + h * .15}L{cx + h * .7},{cy - h * .6}" {st}/>')
    if kind == "alldesktops":
        return (f'<circle cx="{cx}" cy="{cy - h * .25}" r="{h * .55}" {st}/>'
                f'<path d="M{cx},{cy + h * .3}V{cy + h}" {st}/>')
    if kind == "shade":
        return (f'<path d="M{cx - h},{cy - h * .7}H{cx + h}" {st}/>'
                f'<path d="M{cx - h * .7},{cy + h * .7}L{cx},{cy}L{cx + h * .7},{cy + h * .7}" {st}/>')
    if kind == "help":
        return (f'<path d="M{cx - h * .6},{cy - h * .45}A{h * .62},{h * .62} 0 1 1 {cx + h * .1},{cy + h * .15}'
                f'Q{cx},{cy + h * .2} {cx},{cy + h * .45}" {st}/><circle cx="{cx}" cy="{cy + h * .95}" r="{sw * .55}" fill="{c}"/>')
    return ""


def button_svg(kind, pal):
    """states: active, hover, pressed, inactive (+ hover/pressed while inactive), deactivated."""
    close = kind == "close"
    ink, ink_off, dis = pal["subtext0"], pal["overlay0"], pal["surface1"]
    on_red = pal["crust"] if pal["base"] < "#888888" else pal["base"]
    plate = lambda fill, op=1: (f'<rect x="0" y="0" width="{BW}" height="{BH}" rx="{PLATE_R}" fill="{fill}" '
                                f'fill-opacity="{op}"/>')
    states = {
        "active": ("", ink),
        "hover": (plate(pal["red"] if close else pal["surface0"]), on_red if close else pal["text"]),
        "pressed": (plate(pal["red"], .78) if close else plate(pal["surface1"]), on_red if close else pal["text"]),
        "inactive": ("", ink_off),
        "hover-inactive": (plate(pal["red"] if close else pal["surface0"]), on_red if close else pal["text"]),
        "pressed-inactive": (plate(pal["red"], .78) if close else plate(pal["surface1"]), on_red if close else pal["text"]),
        "deactivated": ("", dis),
        "deactivated-inactive": ("", dis),
    }
    parts = []
    for i, (st, (bg, c)) in enumerate(states.items()):
        parts.append(f'<g id="{st}-center" transform="translate({i * (BW + 6)} 0)">'
                     f'<rect width="{BW}" height="{BH}" fill="#000" fill-opacity="0"/>{bg}'
                     f'{_g(kind, c, BW / 2, BH / 2)}</g>')
    w = len(states) * (BW + 6)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{BH}" viewBox="0 0 {w} {BH}">'
            + "".join(parts) + "</svg>")


BUTTONS = ["close", "maximize", "restore", "minimize", "alldesktops", "keepabove", "keepbelow", "shade", "help"]


def rc(pal):
    return f"""[General]
ActiveTextColor={pal["text"]}
InactiveTextColor={pal["overlay0"]}
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=120
Shadow=true
DecorationPosition=0

[Layout]
BorderLeft={EDGE}
BorderRight={EDGE}
BorderBottom={EDGE}
BorderTop=0
TitleEdgeTop=6
TitleEdgeBottom=6
TitleEdgeLeft=10
TitleEdgeRight=8
TitleEdgeTopMaximized=6
TitleEdgeBottomMaximized=6
TitleEdgeLeftMaximized=10
TitleEdgeRightMaximized=8
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={BH}
ButtonWidth={BW}
ButtonHeight={BH}
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop={PT}
PaddingBottom={PB}
PaddingLeft={PL}
PaddingRight={PR}
"""


def files(pal, theme_id, display, comment):
    out = {"decoration.svg": decoration_svg(pal), f"{theme_id}rc": rc(pal)}
    for b in BUTTONS:
        out[f"{b}.svg"] = button_svg(b, pal)
    out["metadata.json"] = ('{\n    "KPlugin": {\n        "Authors": [{"Name": "Cocoa"}],\n'
                            f'        "Description": "{comment}",\n        "EnabledByDefault": true,\n'
                            f'        "Id": "{theme_id}",\n        "License": "GPL-3.0",\n'
                            f'        "Name": "{display}",\n        "Version": "1.0"\n    }},\n'
                            '    "X-Plasma-API": "declarativeappletscript"\n}\n')
    out["metadata.desktop"] = (f"[Desktop Entry]\nName={display}\nComment={comment}\n"
                               f"X-KDE-PluginInfo-Name={theme_id}\nX-KDE-PluginInfo-Version=1.0\n"
                               "X-KDE-PluginInfo-License=GPL-3.0\nX-KDE-PluginInfo-EnabledByDefault=true\n")
    return out
