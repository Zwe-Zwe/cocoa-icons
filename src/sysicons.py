"""Cocoa system icons (System Settings categories and pages), style A: every
settings group has its own Catppuccin colour, drawn as a line glyph in that
colour on a soft tinted square. Apps keep their original icons (src/apps.py);
these are settings and system concepts, where Cocoa has its own look.

Each glyph is drawn on a 64-unit grid with round-capped strokes. Parts are
(kind, data, role): kind "s" a stroked path, "f" a filled path, "c" a filled
circle (cx, cy, r); role "p" the colour, "s" a softer second tone, "b" the
plate colour (to cut an overlap)."""
import math

# settings group -> Catppuccin colour
GROUP = {
    "appearance": "mauve", "input": "peach", "devices": "teal", "network": "sapphire",
    "windows": "blue", "search": "lavender", "security": "green", "power": "yellow",
    "system": "sky", "region": "flamingo", "help": "pink",
}


def C(cx, cy, r):
    """circle as a path, for stroking"""
    return f"M{cx - r},{cy}A{r},{r} 0 1 0 {cx + r},{cy}A{r},{r} 0 1 0 {cx - r},{cy}Z"


def R(x, y, w, h, r):
    """rounded rectangle as a path"""
    return (f"M{x + r},{y}H{x + w - r}A{r},{r} 0 0 1 {x + w},{y + r}V{y + h - r}"
            f"A{r},{r} 0 0 1 {x + w - r},{y + h}H{x + r}A{r},{r} 0 0 1 {x},{y + h - r}"
            f"V{y + r}A{r},{r} 0 0 1 {x + r},{y}Z")


def _f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def gear(cx, cy, ro, ri, n=8):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for da, r in ((-.42, ri), (-.24, ro), (.24, ro), (.42, ri)):
            t = a + da * 2 * math.pi / n
            pts.append(f"{_f(cx + r * math.cos(t))},{_f(cy + r * math.sin(t))}")
    return "M" + "L".join(pts) + "Z"


def star(cx, cy, ro, ri):
    pts = []
    for i in range(10):
        r = ro if i % 2 == 0 else ri
        t = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{_f(cx + r * math.cos(t))},{_f(cy + r * math.sin(t))}")
    return "M" + "L".join(pts) + "Z"


def rays(cx, cy, r1, r2, n=8):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        out.append(f"M{_f(cx + r1 * math.cos(t))},{_f(cy + r1 * math.sin(t))}"
                   f"L{_f(cx + r2 * math.cos(t))},{_f(cy + r2 * math.sin(t))}")
    return "".join(out)


BUBBLE = "M18,17H46A4,4 0 0 1 50,21V37A4,4 0 0 1 46,41H31L22,48V41H18A4,4 0 0 1 14,37V21A4,4 0 0 1 18,17Z"
DOC = "M21,14H33L46,27V47A3,3 0 0 1 43,50H21A3,3 0 0 1 18,47V17A3,3 0 0 1 21,14Z"

GLYPHS = {
    # appearance
    "theme": ("appearance", [
        ("s", "M32,16A16,16 0 1,0 32,48C35,48 36,46 36,44C36,41 34,41 34,38C34,36 36,34 39,34H42C46,34 48,31 48,27C48,21 41,16 32,16Z", "p"),
        ("c", (24, 27, 2.8), "s"), ("c", (31, 22.5, 2.8), "s"), ("c", (39, 25, 2.8), "s"), ("c", (24, 35.5, 2.8), "s")]),
    "wallpaper": ("appearance", [
        ("s", "M20,18H44A4,4 0 0 1 48,22V42A4,4 0 0 1 44,46H20A4,4 0 0 1 16,42V22A4,4 0 0 1 20,18Z", "p"),
        ("s", "M17,41L27,31L34,38L38,34L47,42", "s"), ("c", (39, 26, 3), "s")]),
    "color": ("appearance", [
        ("s", C(32, 24, 9), "p"), ("s", C(25, 37, 9), "s"), ("s", C(39, 37, 9), "p")]),
    "font": ("appearance", [
        ("s", "M14,46L23,19L32,46M17.5,37H28.5", "p"), ("s", C(42, 39.5, 6.5) + "M48.5,33V46", "s")]),
    "fontadd": ("appearance", [
        ("s", "M14,45L23,19L32,45M17.5,36H28.5", "p"), ("s", "M43,29V47M34,38H52", "s")]),
    "icons": ("appearance", [
        ("s", R(15, 15, 14, 14, 4), "p"), ("s", R(35, 15, 14, 14, 4), "s"),
        ("s", R(15, 35, 14, 14, 4), "s"), ("s", R(35, 35, 14, 14, 4), "p")]),
    "brush": ("appearance", [
        ("s", "M47,15L33,29", "s"),
        ("s", "M33,29C28,26 22,29 22,35C22,40 19,43 16,46C25,48 36,45 35,37C35,34 34.5,31 33,29Z", "p")]),
    "splash": ("appearance", [
        ("s", R(13, 16, 38, 32, 4), "p"), ("c", (32, 28, 4), "s"), ("s", "M23,39H41", "s")]),
    "effects": ("appearance", [
        ("s", "M29,14Q30,27 43,28Q30,29 29,42Q28,29 15,28Q28,27 29,14Z", "p"),
        ("s", "M44,37Q44.5,43.5 51,44Q44.5,44.5 44,51Q43.5,44.5 37,44Q43.5,43.5 44,37Z", "s")]),
    "animations": ("appearance", [
        ("s", C(39, 32, 9), "p"), ("s", "M15,25H24M13,32H24M15,39H24", "s")]),
    "daynight": ("appearance", [
        ("f", "M32,18A14,14 0 0 1 32,46Z", "s"), ("s", C(32, 32, 14), "p")]),
    # input
    "display": ("input", [
        ("s", "M17,16H47A3,3 0 0 1 50,19V37A3,3 0 0 1 47,40H17A3,3 0 0 1 14,37V19A3,3 0 0 1 17,16Z", "p"),
        ("s", "M32,40V46M23,47H41", "s")]),
    "sound": ("input", [
        ("s", "M17,27H23L31,20V44L23,37H17Z", "p"),
        ("s", "M37.5,26.5Q41.5,32 37.5,37.5M43,21.5Q50,32 43,42.5", "s")]),
    "keyboard": ("input", [
        ("s", "M17,20H47A4,4 0 0 1 51,24V40A4,4 0 0 1 47,44H17A4,4 0 0 1 13,40V24A4,4 0 0 1 17,20Z", "p"),
        *[("c", (x, y, 1.8), "s") for y in (27, 32.5) for x in (20, 26, 32, 38, 44)],
        ("s", "M25,38.5H39", "s")]),
    "mouse": ("input", [
        ("s", "M32,14A10,10 0 0 1 42,24V38A10,10 0 0 1 22,38V24A10,10 0 0 1 32,14Z", "p"),
        ("s", "M32,20V26", "s"), ("s", "M22,30H42", "s")]),
    "cursor": ("input", [
        ("s", "M23,14V45L30.5,38.5L35.5,49L40.5,46.8L35.5,36.5H45Z", "p")]),
    "touchpad": ("input", [
        ("s", R(14, 16, 36, 32, 5), "p"), ("s", "M14,38H50M32,38V48", "s")]),
    "tablet": ("input", [
        ("s", R(13, 19, 30, 29, 4), "p"), ("s", "M50,15L35,30L33,34L37,32L52,17Z", "s")]),
    "touchscreen": ("input", [
        ("s", R(13, 17, 38, 30, 4), "p"), ("c", (32, 32, 3), "s"), ("s", C(32, 32, 8), "s")]),
    "gamepad": ("input", [
        ("s", "M22,22H42C48,22 51,28 52,36C53,43 48,46 44,42L40,38H24L20,42C16,46 11,43 12,36C13,28 16,22 22,22Z", "p"),
        ("s", "M22,27V35M18,31H26", "s"), ("c", (41, 28.5, 2.2), "s"), ("c", (45.5, 33, 2.2), "s")]),
    "shortcut": ("input", [
        ("s", "M26,26V21A5,5 0 1 0 21,26H26M38,26V21A5,5 0 1 1 43,26H38"
              "M26,38V43A5,5 0 1 1 21,38H26M38,38V43A5,5 0 1 0 43,38H38", "p"),
        ("s", "M26,26H38V38H26Z", "s")]),
    "media": ("input", [
        ("s", C(32, 32, 16), "p"), ("s", "M28,24V40L41,32Z", "s")]),
    # devices
    "bluetooth": ("devices", [
        ("s", "M23,24L41,39L32,47V17L41,25L23,40", "p")]),
    "plug": ("devices", [
        ("s", "M26,13V21M38,13V21", "s"), ("s", "M21,21H43V30A11,11 0 0 1 21,30Z", "p"), ("s", "M32,41V51", "p")]),
    "disk": ("devices", [
        ("s", R(13, 20, 38, 24, 5), "p"), ("s", "M13,33H51", "p"),
        ("s", "M19,38.5H29", "s"), ("c", (44, 38.5, 2.2), "s")]),
    "thunderbolt": ("devices", [
        ("s", "M38,14L25,32H39L26,50", "p"), ("s", "M27.5,42.2L26,50L33,46.1", "s")]),
    "printer": ("devices", [
        ("s", "M22,24V14H42V24", "s"), ("s", R(13, 24, 38, 16, 4), "p"),
        ("f", "M22,33H42V50H22Z", "b"), ("s", "M22,33H42V50H22Z", "s"), ("s", "M27,40H37M27,45H34", "s")]),
    "phone": ("devices", [
        ("s", R(21, 13, 22, 38, 5), "p"), ("s", "M29,45H35", "s")]),
    "xorg": ("devices", [
        ("s", "M21,18L43,46", "p"), ("s", "M43,18L21,46", "s")]),
    # network
    "network": ("network", [
        ("s", "M15,27Q32,12 49,27", "s"), ("s", "M20.5,33Q32,23.5 43.5,33", "p"),
        ("s", "M26,39Q32,34 38,39", "p"), ("c", (32, 45.5, 2.8), "p")]),
    "proxy": ("network", [
        ("s", C(17, 32, 5) + C(47, 32, 5), "p"), ("s", R(26, 23, 12, 18, 3), "s"), ("s", "M22,32H26M38,32H42", "p")]),
    "globe": ("network", [
        ("s", C(32, 32, 16), "p"), ("s", "M32,16C24,22 24,42 32,48C40,42 40,22 32,16ZM16,32H48", "s")]),
    "at": ("network", [
        ("s", C(32, 32, 6.5), "s"), ("s", "M38.5,26V35A4,4 0 0 0 46.5,35V32A14.5,14.5 0 1 0 40,44.5", "p")]),
    "share": ("network", [
        ("s", C(42, 19, 5) + C(20, 32, 5) + C(42, 45, 5), "p"), ("s", "M24.5,29.5L37.5,21.5M24.5,34.5L37.5,42.5", "s")]),
    "mail": ("network", [
        ("s", R(13, 19, 38, 26, 4), "p"), ("s", "M16,23L32,34L48,23", "s")]),
    "remote": ("network", [
        ("s", R(14, 16, 36, 24, 3), "p"), ("s", "M32,40V46M24,47H40", "s"), ("s", "M26,34L37,23M30,23H37V30", "s")]),
    # windows
    "notifications": ("windows", [
        ("s", "M22,40V30A10,10 0 0 1 42,30V40L45,43H19Z", "p"), ("s", "M28.5,47A3.5,3.5 0 0 0 35.5,47", "s")]),
    "windows": ("windows", [
        ("s", "M17,17H37A3,3 0 0 1 40,20V34A3,3 0 0 1 37,37H17A3,3 0 0 1 14,34V20A3,3 0 0 1 17,17Z", "s"),
        ("f", "M27,26H47A3,3 0 0 1 50,29V44A3,3 0 0 1 47,47H27A3,3 0 0 1 24,44V29A3,3 0 0 1 27,26Z", "b"),
        ("s", "M27,26H47A3,3 0 0 1 50,29V44A3,3 0 0 1 47,47H27A3,3 0 0 1 24,44V29A3,3 0 0 1 27,26Z", "p"),
        ("s", "M24,32H50", "p")]),
    "activities": ("windows", [
        ("s", C(32, 33, 13), "s"), *[x for cx, cy in ((32, 20), (43.3, 39.5), (20.7, 39.5)) for x in (("c", (cx, cy, 7), "b"), ("c", (cx, cy, 4.5), "p"))]]),
    "virtual": ("windows", [
        ("f", R(13, 16, 17, 14, 3), "p"), ("s", R(35, 17, 15, 12, 3), "s"),
        ("s", R(15, 36, 15, 12, 3), "s"), ("s", R(35, 36, 15, 12, 3), "s")]),
    "panel": ("windows", [
        ("s", R(13, 16, 38, 32, 4), "p"), ("f", "M13,40H51V44A4,4 0 0 1 47,48H17A4,4 0 0 1 13,44Z", "p"),
        ("s", "M20,27H32", "s")]),
    # search
    "search": ("search", [
        ("s", "M29,18A11,11 0 1 1 29,40A11,11 0 1 1 29,18Z", "p"), ("s", "M37,37L46.5,46.5", "s")]),
    "filesearch": ("search", [
        ("s", "M35,50H21A3,3 0 0 1 18,47V17A3,3 0 0 1 21,14H33L44,25V31M33,14V25H44", "p"),
        ("s", C(39, 40, 6), "s"), ("s", "M43.5,44.5L48,49", "s")]),
    "runner": ("search", [
        ("s", R(12, 21, 40, 22, 6), "p"), ("s", C(23, 30.5, 4.5) + "M26.2,33.7L29,36.5", "s"), ("s", "M35,32H44", "s")]),
    # security
    "users": ("security", [
        ("s", "M32,17A7.5,7.5 0 1 1 32,32A7.5,7.5 0 1 1 32,17Z", "p"), ("s", "M18.5,47A13.5,11 0 0 1 45.5,47", "p")]),
    "lock": ("security", [
        ("s", "M24,30V24A8,8 0 0 1 40,24V30", "s"),
        ("s", "M23,30H41A4,4 0 0 1 45,34V44A4,4 0 0 1 41,48H23A4,4 0 0 1 19,44V34A4,4 0 0 1 23,30Z", "p"),
        ("c", (32, 39, 2.4), "s")]),
    "shield": ("security", [
        ("s", "M32,14L47,19V31C47,40 41,46 32,50C23,46 17,40 17,31V19Z", "p"), ("s", "M25,32L30,37L39,27", "s")]),
    "firewall": ("security", [
        ("s", R(13, 17, 38, 30, 3), "p"), ("s", "M13,27H51M13,37H51M31,17V27M22,27V37M40,27V37M31,37V47", "s")]),
    "login": ("security", [
        ("s", "M31,15H44A3,3 0 0 1 47,18V46A3,3 0 0 1 44,49H31", "p"), ("s", "M15,32H37M30,25L37,32L30,39", "s")]),
    "key": ("security", [
        ("s", C(22, 32, 8), "p"), ("s", "M30,32H49M43,32V38M49,32V37", "s")]),
    "eye": ("security", [
        ("s", "M12,32C18,22 25,18 32,18C39,18 46,22 52,32C46,42 39,46 32,46C25,46 18,42 12,32Z", "p"),
        ("s", C(32, 32, 6), "s")]),
    "family": ("security", [
        ("s", C(26, 22, 6.5) + "M14,47A12,11 0 0 1 38,47", "p"), ("s", C(43, 28, 4.5) + "M39,47A6,6.5 0 0 1 51,47", "s")]),
    # power
    "power": ("power", [
        ("s", "M35,14L22,35H31L29,50L42,28H33Z", "p")]),
    "update": ("power", [
        ("s", "M44.5,28A13,13 0 0 0 20.5,25", "p"), ("s", "M20,17V25H28", "p"),
        ("s", "M19.5,36A13,13 0 0 0 43.5,39", "s"), ("s", "M44,47V39H36", "s")]),
    "sun": ("power", [
        ("s", C(32, 32, 7.5), "p"), ("s", rays(32, 32, 13, 17), "s")]),
    "session": ("power", [
        ("s", "M24,21A14,14 0 1 0 40,21", "p"), ("s", "M32,14V30", "s")]),
    # system
    "about": ("system", [
        ("s", C(32, 32, 16), "p"), ("c", (32, 24.5, 2.4), "s"), ("s", "M32,30.5V41", "s")]),
    "gear": ("system", [
        ("s", gear(32, 32, 16, 12), "p"), ("s", C(32, 32, 5), "s")]),
    "services": ("system", [
        ("s", gear(27, 27, 12.5, 9.5), "p"), ("s", C(27, 27, 3.5), "p"),
        ("s", gear(43, 43, 7.5, 5.5, 6), "s")]),
    "sliders": ("system", [
        ("s", "M16,22H48M16,32H48M16,42H48", "s"),
        *[x for cx, cy in ((24, 22), (40, 32), (28, 42))
          for x in (("f", C(cx, cy, 4), "b"), ("s", C(cx, cy, 4), "p"))]]),
    "apps": ("system", [
        ("f", R(x, y, 9, 9, 2.5), "s" if (x, y) == (27.5, 27.5) else "p")
        for y in (15, 27.5, 40) for x in (15, 27.5, 40)]),
    "star": ("system", [
        ("s", star(32, 33, 17, 7.5), "p")]),
    "filetype": ("system", [
        ("s", DOC, "p"), ("s", "M33,14V24A3,3 0 0 0 36,27H46", "p"), ("s", "M25,37H39M25,43H35", "s")]),
    "puzzle": ("system", [
        ("s", "M18,22H29A4.5,4.5 0 1 1 35,22H46V30A4.5,4.5 0 1 1 46,36V48H18Z", "p")]),
    "calendar": ("system", [
        ("s", R(14, 18, 36, 30, 4), "p"), ("s", "M14,27H50", "p"), ("s", "M23,14V21M41,14V21", "s"),
        *[("c", (x, y, 2), "s") for x, y in ((24, 35), (32, 35), (40, 35), (24, 41), (32, 41))]]),
    "pencil": ("system", [
        ("s", "M40,15L49,24L26,47L15,49L17,38Z", "p"), ("s", "M35,20L44,29", "s")]),
    # region
    "flag": ("region", [
        ("s", "M18,14V50", "s"), ("s", "M18,16C26,12 32,22 46,17V35C32,40 26,30 18,34", "p")]),
    "clock": ("region", [
        ("s", C(32, 32, 16), "p"), ("s", "M32,22V32L39,37", "s")]),
    # help
    "accessibility": ("help", [
        ("c", (32, 18.5, 3.8), "p"), ("s", "M17,25C26,28 38,28 47,25M32,27.5V36", "p"),
        ("s", "M32,36L26,48M32,36L38,48", "s")]),
    "feedback": ("help", [
        ("s", BUBBLE, "p"),
        ("f", "M32,36C25,31 23,28.5 23,26A4.5,4.5 0 0 1 32,24.5A4.5,4.5 0 0 1 41,26C41,28.5 39,31 32,36Z", "s")]),
    "speech": ("help", [
        ("s", BUBBLE, "p"), ("s", "M24,27V31M29,24V34M34,26V32M39,23V35", "s")]),
}

# glyph -> the icon names System Settings (and its pages) ask for. Names an app
# owns in src/apps.py (preferences-system is System Settings itself) are left
# to the app; build.py skips them.
NAMES = {
    "theme": ["preferences-desktop-theme-global", "preferences-desktop-theme", "preferences-theme",
              "preferences-desktop-theme-applications", "preferences-gtk-config"],
    "wallpaper": ["preferences-desktop-wallpaper", "preferences-wallpaper"],
    "color": ["preferences-desktop-color", "preferences-color", "preferences-desktop-display-color"],
    "font": ["preferences-desktop-font"],
    "fontadd": ["preferences-desktop-font-installer"],
    "icons": ["preferences-desktop-icons"],
    "brush": ["preferences-desktop-plasma-theme"],
    "splash": ["preferences-system-splash"],
    "effects": ["preferences-desktop-effects"],
    "animations": ["preferences-desktop-animations", "preferences-tweaks-anim"],
    "daynight": ["lighttable"],
    "display": ["preferences-desktop-display", "preferences-desktop-display-randr"],
    "sound": ["preferences-desktop-sound", "preferences-sound", "preferences-system-sound"],
    "keyboard": ["preferences-desktop-keyboard"],
    "mouse": ["preferences-desktop-mouse"],
    "cursor": ["preferences-desktop-cursors", "preferences-desktop-launch-feedback"],
    "touchpad": ["preferences-desktop-touchpad"],
    "tablet": ["preferences-desktop-tablet"],
    "touchscreen": ["preferences-desktop-touchscreen"],
    "gamepad": ["preferences-desktop-gaming"],
    "shortcut": ["preferences-desktop-keyboard-shortcuts", "preferences-desktop-keyboard-shortcut"],
    "media": ["preferences-desktop-multimedia"],
    "bluetooth": ["preferences-system-bluetooth", "preferences-bluetooth"],
    "plug": ["preferences-desktop-peripherals"],
    "disk": ["preferences-system-disks"],
    "thunderbolt": ["preferences-desktop-thunderbolt"],
    "printer": ["preferences-desktop-printer"],
    "phone": ["preferences-kde-connect"],
    "xorg": ["xorg"],
    "network": ["preferences-system-network", "preferences-system-network-connection"],
    "proxy": ["preferences-system-network-proxy"],
    "globe": ["preferences-web-browser-shortcuts", "preferences-web-browser-adblock",
              "preferences-web-browser-cache", "preferences-web-browser-cookies",
              "preferences-web-browser-identification", "preferences-web-browser-ssl",
              "preferences-web-browser-stylesheets"],
    "at": ["preferences-online-accounts", "preferences-desktop-online-accounts"],
    "share": ["preferences-system-network-sharing", "preferences-system-sharing"],
    "mail": ["preferences-mail", "preferences-mail-accounts"],
    "remote": ["preferences-desktop-remote-desktop"],
    "notifications": ["preferences-desktop-notification", "preferences-desktop-notification-bell",
                      "preferences-desktop-notifications", "preferences-system-notifications"],
    "windows": ["preferences-system-windows", "preferences-system-windows-actions",
                "preferences-system-windows-move", "preferences-system-tabbox",
                "preferences-desktop-theme-windowdecorations", "preferences-tweaks-shadows"],
    "activities": ["preferences-desktop-activities", "preferences-activities"],
    "virtual": ["preferences-desktop-virtual"],
    "panel": ["preferences-desktop-plasma", "preferences-ubuntu-panel"],
    "search": ["preferences-desktop-search", "plasma-search", "preferences-system-search"],
    "filesearch": ["preferences-desktop-baloo"],
    "runner": ["krunner", "preferences-autocompletion"],
    "users": ["preferences-system-users", "preferences-desktop-user", "preferences-desktop-personal"],
    "lock": ["preferences-desktop-user-password", "preferences-desktop-screensaver"],
    "shield": ["preferences-security"],
    "firewall": ["preferences-security-firewall", "preferences-system-firewall"],
    "login": ["preferences-system-login"],
    "key": ["preferences-desktop-cryptography", "preferences-certificates"],
    "eye": ["preferences-system-privacy"],
    "family": ["preferences-system-parental-controls", "preferences-system-parental-control"],
    "power": ["preferences-system-power-management", "preferences-system-power"],
    "update": ["system-software-update"],
    "sun": ["preferences-system-brightness-lock"],
    "session": ["preferences-system-session"],
    "about": ["ktip"],
    "gear": ["preferences-management-service"],
    "services": ["preferences-system-session-services"],
    "sliders": ["preferences-desktop", "preferences-desktop-tweaks", "preferences-other",
                "preferences-tweaks-cerbere"],
    "apps": ["applications-all", "preferences-desktop-applications", "preferences-tweaks-slingshot"],
    "star": ["preferences-desktop-default-applications"],
    "filetype": ["preferences-desktop-filetype-association"],
    "puzzle": ["preferences-plugin"],
    "calendar": ["preferences-calendar-and-tasks"],
    "pencil": ["preferences-composer"],
    "flag": ["preferences-desktop-locale"],
    "clock": ["preferences-system-time"],
    "accessibility": ["preferences-desktop-accessibility"],
    "feedback": ["preferences-desktop-feedback"],
    "speech": ["preferences-desktop-text-to-speech"],
}


def _mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def icon(key, c, light, width=4.0, keep=lambda v: v):
    """SVG for one glyph in palette c. keep() maps a colour so the build's
    accent swap leaves it alone."""
    group, parts = GLYPHS[key]
    col = c[GROUP[group]]
    tint = _mix(col, c["base"], .80 if light else .78)
    soft = _mix(col, c["text"], .25)
    role = {"p": keep(col), "s": keep(soft), "b": keep(tint)}
    out = [f'<rect x="6" y="6" width="52" height="52" rx="14" fill="{keep(tint)}"/>']
    for kind, d, r in parts:
        if kind == "s":
            out.append(f'<path d="{d}" fill="none" stroke="{role[r]}" stroke-width="{width}" '
                       'stroke-linecap="round" stroke-linejoin="round"/>')
        elif kind == "f":
            out.append(f'<path d="{d}" fill="{role[r]}"/>')
        else:
            cx, cy, rad = d
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="{role[r]}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" id="cocoa-system">'
            + "".join(out) + "</svg>")
