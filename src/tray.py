"""Cocoa tray icons, drawn on the 16-unit grid.

Two kinds:
- names the theme serves (Notifications applet, Cachy-Update): build.py writes
  them into every flavour, the glyph in the accent marker so each accent
  variant gets its own colour;
- pictures some apps ship inside their own files (Claude, Mullvad VPN, XDM):
  tools/cocoa-tray renders these for one flavour and accent and swaps them in.

Status colours keep the original meaning (Cachy-Update: green up to date, red
updates; Mullvad: red disconnected to green connected) in Catppuccin colours."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs  # noqa: E402


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def svg(body, defs="", size=16):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 16 16">'
            f'<defs>{defs}</defs>{body}</svg>')


def cut(id_, shape):
    """a mask that cuts `shape` (drawn in black) out of what it is applied to"""
    return (f'<mask id="{id_}" maskUnits="userSpaceOnUse" x="0" y="0" width="16" height="16">'
            f'<rect width="16" height="16" fill="#fff"/>{shape}</mask>')


# ------------------------------------------------------------ Notifications
BELL = ("M8,1.3C8.55,1.3 9,1.75 9,2.3V2.75C10.75,3.2 12,4.8 12,6.7V9.4L13.3,10.9C13.7,11.35 13.4,12 12.8,12"
        "H3.2C2.6,12 2.3,11.35 2.7,10.9L4,9.4V6.7C4,4.8 5.25,3.2 7,2.75V2.3C7,1.75 7.45,1.3 8,1.3Z"
        "M6.2,13H9.8A1.8,1.8 0 0 1 6.2,13Z")


def bell(acc, c, state):
    """state: idle, unread (peach dot), dnd (slashed)"""
    if state == "idle":
        return svg(f'<path d="{BELL}" fill="{acc}"/>')
    if state == "unread":
        return svg(f'<path d="{BELL}" fill="{acc}" mask="url(#cut)"/>'
                   f'<circle cx="12.7" cy="3.3" r="2.5" fill="{c["peach"]}"/>',
                   cut("cut", '<circle cx="12.7" cy="3.3" r="3.7" fill="#000"/>'))
    return svg(f'<path d="{BELL}" fill="{acc}" mask="url(#cut)"/>'
               f'<path d="M2,2L14,14" stroke="{acc}" stroke-width="1.5" stroke-linecap="round"/>',
               cut("cut", '<path d="M1.5,1.5L14.5,14.5" stroke="#000" stroke-width="3.6"/>'))


# icon name -> state, for the names Plasma's Notifications applet asks for
BELL_NAMES = {
    "preferences-desktop-notification-bell-symbolic": "idle",
    "notification-inactive": "idle", "notification-inactive-symbolic": "idle",
    "notification-progress-inactive": "idle", "notification-progress-inactive-symbolic": "idle",
    "notification-active": "unread", "notification-active-symbolic": "unread",
    "notification-new-symbolic": "unread",
    "notifications-disabled": "dnd", "notifications-disabled-symbolic": "dnd",
    "notification-disabled-symbolic": "dnd",
}


# ------------------------------------------------------------ Cachy-Update
CACHY_C = glyphs.cachy_logo(0.3, 10.6, 7.0, dots=False)[0][0]


def cachy(acc, badge, kind):
    """the CachyOS C with a status badge (kind: check or down) cut clear of it"""
    cx = cy = 11.9
    r = 3.9
    inner = glyphs.down_arrow(cx, cy, r / 3.8) if kind == "down" else glyphs.check(cx, cy, r / 3.6)
    return svg(f'<path d="{CACHY_C}" fill="{acc}" mask="url(#cut)"/>'
               f'<path d="{glyphs.circle(cx, cy, r)}{inner}" fill="{badge}" fill-rule="evenodd"/>',
               cut("cut", f'<circle cx="{cx}" cy="{cy}" r="{r + 1.2}" fill="#000"/>'))


# icon name -> (badge colour key, kind). The app picks a style (blue, dark,
# light) and a colour-blind mode (-cb); all styles get the same drawing here.
CACHY_NAMES = {}
for style in ("blue", "dark", "light"):
    CACHY_NAMES[f"cachy-update-{style}"] = ("green", "check")
    CACHY_NAMES[f"cachy-update_updates-available-{style}"] = ("red", "down")
    CACHY_NAMES[f"cachy-update_updates-available-{style}-cb"] = ("yellow", "down")
# Plasma's tray tries "<name>-symbolic" first, so those get the drawing too
CACHY_NAMES.update({f"{k}-symbolic": v for k, v in list(CACHY_NAMES.items())})


# ------------------------------------------------------------ app-shipped pictures
def claude(acc):
    return svg(f'<path d="{glyphs.si_path("claude")}" fill="{acc}"/>')


LOCK_BODY = ("M4.6,7.6H11.4A1.9,1.9 0 0 1 13.3,9.5V13.3A1.9,1.9 0 0 1 11.4,15.2H4.6"
             "A1.9,1.9 0 0 1 2.7,13.3V9.5A1.9,1.9 0 0 1 4.6,7.6Z")
SHACKLE = "M5.2,7.8V5.2A2.8,2.8 0 0 1 10.8,5.2V7.8"


def mullvad(acc, c, frame, mono=False, note=False):
    """Mullvad's tray padlock. frame 1 (open, red) .. 9 (closed, green) is its
    connect animation; frame 10 is connected with a red dot (blocked). mono:
    the monochrome setting, in the accent. note: the yellow notification dot."""
    t = min(frame - 1, 8) / 8
    col = acc if mono else mix(c["red"], c["green"], t)
    lift, ang = (1 - t) * 2.2, (1 - t) * 28
    body = (f'<path d="{SHACKLE}" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" '
            f'transform="translate(0 {-lift:.2f}) rotate({ang:.1f} 10.8 7.8)"/>'
            f'<path d="{LOCK_BODY}" fill="{col}"/>')
    defs = ""
    if frame == 10:
        defs += cut("hole", '<circle cx="8" cy="11.4" r="2.1" fill="#000"/>')
        body = (f'<g mask="url(#hole)">{body}</g>'
                f'<circle cx="8" cy="11.4" r="1.5" fill="{acc if mono else c["red"]}"/>')
    if note:
        defs += cut("note", '<circle cx="12.6" cy="12.6" r="3.8" fill="#000"/>')
        body = f'<g mask="url(#note)">{body}</g><circle cx="12.6" cy="12.6" r="2.7" fill="{c["yellow"]}"/>'
    return svg(body, defs)


def xdm(acc):
    return svg(f'<path d="M4,1.5H12A2.5,2.5 0 0 1 14.5,4V12A2.5,2.5 0 0 1 12,14.5H4A2.5,2.5 0 0 1 1.5,12V4'
               f'A2.5,2.5 0 0 1 4,1.5ZM7,4V8.6H4.9L8,11.9L11.1,8.6H9V4Z" fill="{acc}" fill-rule="evenodd"/>')


def app_pictures(acc, c):
    """{app: {file name: (svg, pixel size)}} for tools/cocoa-tray"""
    m = {}
    for n in range(1, 11):
        for mono in (False, True):
            for note in (False, True):
                name = f"lock-{n}{'_white' if mono else ''}{'_notification' if note else ''}.png"
                m[name] = (mullvad(acc, c, n, mono, note), 48)
    return {
        "claude-desktop": {"TrayIconLinux.png": (claude(acc), 64), "TrayIconLinux-Dark.png": (claude(acc), 64)},
        "mullvad-vpn": m,
        "xdm-app": {"xdm-logo-64.png": (xdm(acc), 64)},
    }
