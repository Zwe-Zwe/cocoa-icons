"""The Cocoa GTK theme.

GTK 3: GTK's own Adwaita stylesheet (upstream/adwaita-gtk3, LGPL-2.1-or-later) with
every colour moved onto the Catppuccin palette, plus a Cocoa layer on top: Mantle
header bars, flat Surface0 buttons, 3 px corners, the accent on suggested buttons,
switches, checks, sliders and progress, and the KDE scheme's selection colour.

GTK 4 / libadwaita: libadwaita ignores GTK themes, so Cocoa gives it a colour file
(libadwaita.css) of libadwaita's own colour variables; install.sh --gtk4 links it
from ~/.config/gtk-4.0/gtk.css. Shapes stay libadwaita's.
"""
import colorsys, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADWAITA = os.path.join(ROOT, "upstream", "adwaita-gtk3")
ASSETS = "resource:///org/gtk/libgtk/theme/Adwaita/assets/"


def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, t):
    """a at t=0, b at t=1 (hex in, hex out)."""
    a, b = rgb(a), rgb(b)
    return hexc(tuple(x + (y - x) * t for x, y in zip(a, b)))


def light(h):
    r, g, b = (v / 255 for v in rgb(h))
    return colorsys.rgb_to_hls(r, g, b)[1]


def colours(pal, accent, selection, dark):
    """The named colours both layers use."""
    on = pal["crust"] if dark else pal["base"]
    return dict(pal, acc=pal[accent], on=on, sel=selection, selfg=pal["text"],
                field=pal["mantle"] if dark else "#ffffff", card=pal["mantle"] if dark else "#ffffff",
                popover=pal["surface0"] if dark else "#ffffff",
                knob=on, knoboff=pal["text"] if dark else "#ffffff",
                hover_acc=mix(pal[accent], pal["text"] if dark else "#ffffff", 0.15),
                shadow="rgba(0, 0, 0, 0.45)" if dark else "rgba(76, 79, 105, 0.22)")


class Recolour:
    """Adwaita's colours -> Catppuccin: greys by lightness along the neutral ramp,
    blues onto the accent and selection, green/orange/red onto the palette's."""

    def __init__(self, c, dark):
        self.c, self.dark = c, dark
        if dark:
            self.ramp = [(0x00, "#000000"), (0x1b, c["crust"]), (0x24, c["mantle"]), (0x2d, c["base"]),
                         (0x35, c["base"]), (0x3c, c["surface0"]), (0x4e, c["surface1"]), (0x5b, c["surface2"]),
                         (0x8a, c["overlay1"]), (0x91, c["overlay2"]), (0xd6, c["subtext1"]),
                         (0xee, c["text"]), (0xff, c["text"])]
            self.blue_ref, self.blue_hi = light("#15539e"), light("#3584e4")
        else:
            self.ramp = [(0x00, "#000000"), (0x2e, c["text"]), (0x5c, c["subtext1"]), (0x92, c["overlay1"]),
                         (0xc0, c["surface2"]), (0xcd, c["surface1"]), (0xd8, c["surface0"]),
                         (0xe8, c["mantle"]), (0xf6, c["base"]), (0xff, "#ffffff")]
            self.blue_ref, self.blue_hi = light("#3584e4"), light("#9bc4f3")
        self.hues = [(70, 170, c["green"], light("#4e9a06" if dark else "#33d17a")),
                     (15, 70, c["peach"], light("#f57900")),
                     (170, 200, c["teal"], light("#aadddd")),
                     (280, 330, c["mauve"], light("#9141ac")),
                     (330, 375, c["red"], light("#cc0000"))]

    def neutral(self, lv):
        for (a, ca), (b, cb) in zip(self.ramp, self.ramp[1:]):
            if lv <= b:
                return mix(ca, cb, (lv - a) / (b - a) if b > a else 0)
        return self.ramp[-1][1]

    def toward(self, target, L, ref):
        """target scaled to the source's lightness relative to ref."""
        dark_end = "#000000" if self.dark else self.c["text"]
        if L < ref:
            return mix(target, dark_end, min(1, (ref - L) / ref) * (0.85 if self.dark else 0.6))
        return mix(target, self.c["text"] if self.dark else "#ffffff", min(1, (L - ref) / max(1e-6, 1 - ref)))

    def __call__(self, h):
        r, g, b = rgb(h)
        hh, L, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if max(r, g, b) - min(r, g, b) <= 24:
            return self.neutral((r + g + b) / 3)
        deg = hh * 360
        if 200 <= deg < 280:                                    # Adwaita's blues
            c = self.c
            if self.dark:
                if L <= self.blue_ref:
                    return self.toward(c["sel"], L, self.blue_ref)
                if L <= self.blue_hi:
                    return mix(c["sel"], c["acc"], (L - self.blue_ref) / (self.blue_hi - self.blue_ref))
                return self.toward(c["acc"], L, self.blue_hi)
            return self.toward(c["acc"], L, self.blue_ref)
        for lo, hi, target, ref in self.hues:
            if lo <= deg < hi or lo <= deg + 360 < hi:
                return self.toward(target, L, ref)
        return self.toward(self.c["acc"], L, self.blue_ref)


def recolour_css(css, rc):
    css = re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", lambda m: rc(m.group()), css)

    def rgba(m):
        r, g, b = (int(float(v)) for v in m.group(2).split(",")[:3])
        alpha = m.group(2).split(",")[3] if m.group(1) == "rgba" else None
        if (r, g, b) in ((0, 0, 0), (255, 255, 255)) and alpha is not None:
            return m.group()                                    # shadows and highlights stay neutral
        nr, ng, nb = rgb(rc(hexc((r, g, b))))
        return f"rgba({nr}, {ng}, {nb},{alpha})" if alpha is not None else f"rgb({nr}, {ng}, {nb})"
    css = re.sub(r"\b(rgba?)\(([^)]*)\)", rgba, css)
    # bare colour keywords in values (not in selectors or property names)
    css = re.sub(r"(?<=[\s(,:])white(?=[\s;),])", rc("#ffffff"), css)
    css = css.replace('url("assets/', f'url("{ASSETS}')
    return css


LAYER = """
/* ---- Cocoa: shapes and accent on top of the recoloured Adwaita ---- */
* {{ -gtk-outline-radius: 3px; -gtk-secondary-caret-color: {acc}; }}
.background {{ background-color: {base}; color: {text}; }}

/* header bars: flat Mantle with a Surface0 rule */
headerbar, .titlebar:not(headerbar), headerbar:backdrop, .titlebar:not(headerbar):backdrop {{
  background-image: none; background-color: {mantle}; border-color: {surface0};
  box-shadow: none; color: {text}; text-shadow: none; }}
headerbar:backdrop, .titlebar:not(headerbar):backdrop {{ color: {subtext0}; }}
.titlebar, .titlebar:backdrop, window.csd > .titlebar:not(headerbar), decoration {{ border-radius: 3px 3px 0 0; }}
window.csd decoration {{ box-shadow: 0 3px 9px 1px rgba(0, 0, 0, 0.35), 0 0 0 1px {surface0}; }}
window.csd:backdrop decoration {{ box-shadow: 0 3px 9px 1px transparent, 0 2px 6px 2px rgba(0, 0, 0, 0.2), 0 0 0 1px {surface0}; }}

/* buttons: Surface0, no gradients or shadows */
button, button:backdrop {{ background-image: none; background-color: {surface0}; border-color: transparent;
  box-shadow: none; text-shadow: none; -gtk-icon-shadow: none; color: {text}; border-radius: 3px; }}
button:hover {{ background-color: {surface1}; }}
button:active, button:checked {{ background-color: {surface2}; }}
button:disabled, button:backdrop:disabled {{ background-image: none; background-color: {surface0}; color: {overlay0}; border-color: transparent; }}
button.flat, button.flat:backdrop, headerbar button, .titlebar button, button.titlebutton {{
  background-color: transparent; }}
button.flat:hover, headerbar button:hover, .titlebar button:hover {{ background-color: {surface0}; }}
button.flat:active, button.flat:checked, headerbar button:active, headerbar button:checked {{ background-color: {surface1}; }}
.linked > button, .linked > button:hover {{ border-color: {base}; }}
button.suggested-action, headerbar button.suggested-action, button.suggested-action:backdrop {{
  background-image: none; background-color: {acc}; color: {on}; border-color: transparent; box-shadow: none; }}
button.suggested-action:hover {{ background-color: {hover_acc}; }}
button.suggested-action:active, button.suggested-action:checked {{ background-image: none; background-color: {acc}; }}
button.destructive-action, headerbar button.destructive-action, button.destructive-action:backdrop {{
  background-image: none; background-color: {red}; color: {on}; border-color: transparent; box-shadow: none; }}
button.destructive-action:hover {{ background-color: {hover_red}; }}
button.suggested-action label, button.destructive-action label {{ color: inherit; }}

/* entries: a quiet field, a 2 px accent ring on focus */
entry, entry:backdrop, headerbar entry, spinbutton:not(.vertical) {{ background-image: none; background-color: {field};
  border: 1px solid {surface1}; border-radius: 3px; box-shadow: none; color: {text}; }}
entry:focus, headerbar entry:focus, spinbutton:focus:not(.vertical) {{ border-color: {acc}; box-shadow: inset 0 0 0 1px {acc}; }}
entry.error, entry.error:focus {{ color: {text}; border-color: {red}; box-shadow: inset 0 0 0 1px {red}; }}
entry:disabled {{ background-color: {base}; color: {overlay0}; }}
entry image {{ color: {subtext0}; }}
spinbutton:not(.vertical) entry, spinbutton:not(.vertical) entry:focus {{ border: none; box-shadow: none; background: none; }}
spinbutton:not(.vertical) button {{ border-radius: 0; background-color: transparent; border: none; border-left: 1px solid {surface0}; }}

/* switches, checks, radios */
switch, switch:backdrop {{ background-color: {surface1}; border-color: transparent; text-shadow: none; }}
switch:checked, switch:backdrop:checked {{ background-color: {acc}; border-color: transparent; }}
switch slider, switch:backdrop slider {{ background-image: none; background-color: {knoboff}; border-color: transparent; box-shadow: none; }}
switch:checked slider, switch:backdrop:checked slider {{ background-color: {knob}; }}
switch:disabled {{ background-color: {surface0}; }}
check, radio, check:backdrop, radio:backdrop {{ background-image: none; background-color: transparent;
  border: 1px solid {surface2}; box-shadow: inset 0 0 0 1px {surface2}; color: {text}; }}
check {{ border-radius: 3px; }}
check:hover, radio:hover {{ border-color: {overlay0}; box-shadow: inset 0 0 0 1px {overlay0}; }}
check:checked, check:indeterminate, radio:checked, radio:indeterminate,
check:checked:backdrop, check:indeterminate:backdrop, radio:checked:backdrop, radio:indeterminate:backdrop {{
  background-color: {acc}; border-color: {acc}; box-shadow: none; color: {on}; }}
menu menuitem check, menu menuitem radio, menu menuitem check:checked, menu menuitem radio:checked,
modelbutton check, modelbutton radio {{ background-color: transparent; border-color: transparent; box-shadow: none; color: inherit; }}

/* sliders and progress: a solid round accent knob on a Surface1 track */
scale trough, scale trough:backdrop, progressbar trough, progressbar trough:backdrop {{
  background-image: none; background-color: {surface1}; border-color: transparent; box-shadow: none; }}
scale highlight, scale highlight:backdrop, progressbar progress, progressbar progress:backdrop {{
  background-image: none; background-color: {acc}; border-color: {acc}; box-shadow: none; }}
scale slider, scale slider:backdrop {{ background-image: none; background-color: {acc}; border-color: {acc};
  box-shadow: none; border-radius: 50%; }}
scale slider:hover {{ background-color: {hover_acc}; border-color: {hover_acc}; }}
scale:disabled slider, scale:disabled highlight {{ background-color: {surface2}; border-color: {surface2}; }}
levelbar block.filled {{ background-color: {acc}; border-color: {acc}; }}

/* selection: the KDE colour scheme's selection colour */
.view:selected, .view:selected:focus, .view:selected:backdrop, iconview:selected, iconview:selected:focus,
.view text:selected, textview text:selected, textview text:selected:focus, text selection, entry selection,
label selection, spinbutton selection, treeview.view:selected, treeview.view:selected:focus,
treeview.view:selected:backdrop, row:selected, row:selected:focus, row:selected:backdrop,
flowbox flowboxchild:selected, .sidebar row:selected, placessidebar row:selected, list row:selected,
calendar:selected, menu menuitem:hover, .menu menuitem:hover, .context-menu menuitem:hover,
menubar > menuitem:hover {{ background-color: {sel}; color: {selfg}; }}
row:selected label, row:selected image, treeview.view:selected image {{ color: {selfg}; }}
.view text selection:focus, .view text selection, textview text selection {{ background-color: {sel}; color: {selfg}; }}

/* sidebars, tabs, popovers, menus, tooltips */
.sidebar, .sidebar:backdrop, placessidebar, placessidebar list, stacksidebar, stacksidebar list,
.navigation-sidebar {{ background-color: {mantle}; border-color: {surface0}; }}
.sidebar row, placessidebar row {{ border-radius: 3px; }}
notebook > header {{ background-color: {mantle}; border-color: {surface0}; }}
notebook > header tab {{ color: {subtext0}; }}
notebook > header tab:checked {{ color: {text}; }}
notebook > header.top > tabs > tab:checked, notebook > header.top > tabs > tab:checked:hover {{ box-shadow: inset 0 -3px {acc}; }}
notebook > header.bottom > tabs > tab:checked, notebook > header.bottom > tabs > tab:checked:hover {{ box-shadow: inset 0 3px {acc}; }}
notebook > header.left > tabs > tab:checked, notebook > header.left > tabs > tab:checked:hover {{ box-shadow: inset -3px 0 {acc}; }}
notebook > header.right > tabs > tab:checked, notebook > header.right > tabs > tab:checked:hover {{ box-shadow: inset 3px 0 {acc}; }}
popover.background, popover.background:backdrop {{ background-color: {popover}; border: 1px solid {surface1};
  border-radius: 3px; box-shadow: 0 4px 12px {shadow}; }}
menu, .menu, .context-menu {{ background-color: {popover}; border: 1px solid {surface1}; }}
tooltip.background, tooltip {{ background-color: {mantle}; color: {text}; border: 1px solid {surface0}; border-radius: 3px; }}
tooltip * {{ color: {text}; }}
list, list:backdrop {{ background-color: {base}; }}
frame > border, .frame {{ border-color: {surface0}; }}
separator {{ background-color: {surface0}; }}
scrollbar slider {{ background-color: {overlay0}; }}
scrollbar slider:hover {{ background-color: {overlay1}; }}
scrollbar slider:active {{ background-color: {acc}; }}
*:link, button:link, button:visited {{ color: {acc}; }}
"""


def gtk3_css(pal, accent, selection, dark):
    c = colours(pal, accent, selection, dark)
    c["hover_red"] = mix(c["red"], c["text"] if dark else "#ffffff", 0.15)
    src = open(os.path.join(ADWAITA, "gtk-contained-dark.css" if dark else "gtk-contained.css")).read()
    head = ("/* Cocoa GTK 3 theme: Adwaita (GTK 3.24, LGPL-2.1-or-later) recoloured to Catppuccin,\n"
            "   generated by build.py (src/gtk.py). Do not edit. */\n")
    return head + recolour_css(src, Recolour(c, dark)) + LAYER.format(**c)


def libadwaita_css(pal, accent, selection, dark):
    """libadwaita's colour variables in the Cocoa palette (GTK 4.16+ / libadwaita 1.6+)."""
    c = colours(pal, accent, selection, dark)
    v = {
        "accent-color": c["acc"], "accent-bg-color": c["acc"], "accent-fg-color": c["on"],
        "destructive-color": c["red"], "destructive-bg-color": c["red"], "destructive-fg-color": c["on"],
        "success-color": c["green"], "success-bg-color": c["green"], "success-fg-color": c["on"],
        "warning-color": c["yellow"], "warning-bg-color": c["yellow"], "warning-fg-color": c["on"],
        "error-color": c["red"], "error-bg-color": c["red"], "error-fg-color": c["on"],
        "window-bg-color": c["base"], "window-fg-color": c["text"],
        "view-bg-color": c["base"], "view-fg-color": c["text"],
        "headerbar-bg-color": c["mantle"], "headerbar-fg-color": c["text"],
        "headerbar-border-color": c["surface0"], "headerbar-backdrop-color": c["mantle"],
        "sidebar-bg-color": c["mantle"], "sidebar-fg-color": c["text"],
        "sidebar-backdrop-color": c["mantle"], "sidebar-border-color": c["surface0"],
        "secondary-sidebar-bg-color": c["mantle"], "secondary-sidebar-fg-color": c["text"],
        "secondary-sidebar-backdrop-color": c["mantle"], "secondary-sidebar-border-color": c["surface0"],
        "card-bg-color": c["card"], "card-fg-color": c["text"],
        "dialog-bg-color": c["base"], "dialog-fg-color": c["text"],
        "popover-bg-color": c["popover"], "popover-fg-color": c["text"],
        "thumbnail-bg-color": c["surface0"] if dark else "#ffffff", "thumbnail-fg-color": c["text"],
        "overview-bg-color": c["mantle"], "overview-fg-color": c["text"],
        "active-toggle-bg-color": c["surface1"] if dark else "#ffffff", "active-toggle-fg-color": c["text"],
        "banner-color": c["acc"], "border-color": c["surface0"],
    }
    body = "\n".join(f"  --{k}: {val};" for k, val in v.items())
    return ("/* Cocoa colours for GTK 4 / libadwaita apps, generated by build.py (src/gtk.py).\n"
            "   Linked from ~/.config/gtk-4.0/gtk.css by install.sh --gtk4. */\n"
            f":root {{\n{body}\n}}\n"
            f"selection {{ background-color: {c['sel']}; color: {c['selfg']}; }}\n"
            f".navigation-sidebar > row:selected {{ background-color: {c['sel']}; color: {c['selfg']}; }}\n")


def index_theme(name, display, comment):
    return (f"[Desktop Entry]\nType=X-GNOME-Metatheme\nName={display}\nComment={comment}\nEncoding=UTF-8\n\n"
            f"[X-GNOME-Metatheme]\nGtkTheme={name}\n")
