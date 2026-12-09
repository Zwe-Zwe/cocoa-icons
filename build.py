#!/usr/bin/env python3
"""Build the icon themes into ./build/.

  ./build.py all                     Base + the default accents (pink, mauve, peach, blue)
  ./build.py base [--source DIR]     only the hidden Base theme
  ./build.py variants [--accents pink,mauve | all]   (each accent also gets Cocoa-<Accent>-Cursors,
                                     the Catppuccin cursors recoloured, and Cocoa-<Accent>-Plasma,
                                     the Plasma Style, and Cocoa-<Accent>-Global, the Global Theme)

Base: the upstream theme (upstream/Catppuccin-Mocha.tar.xz, or --source DIR),
with the oomox highlight blue mapped to Catppuccin Blue, plus the glyphs in
src/glyphs.py, the aliases in src/aliases.tsv and the app tiles listed in
src/tile_apps.txt. Hidden in icon pickers.
Variants: one complete theme per accent; accent-coloured icons are recoloured
copies, everything else links into Base (which must be installed next to them).

Only folders carrying the marker file are ever deleted.
"""
import argparse, glob, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "build")                       # generated themes (git-ignored)
UPSTREAM_TARBALL = os.path.join(ROOT, "upstream", "Catppuccin-Mocha.tar.xz")
sys.path.insert(0, os.path.join(ROOT, "src"))
import glyphs  # noqa: E402

# Theme naming: change these two lines to rename the theme.
PREFIX = "Cocoa"      # folder names: PREFIX-Base, PREFIX-Mauve, ...
DISPLAY = "Cocoa"     # names shown in System Settings
BASE = f"{PREFIX}-Base"
MARK = ".icon-theme-build"            # marker in every folder this script may delete

# Official Catppuccin Mocha accents (github.com/catppuccin/palette, palette.json)
MOCHA = {
    "rosewater": "#f5e0dc", "flamingo": "#f2cdcd", "pink": "#f5c2e7", "mauve": "#cba6f7",
    "red": "#f38ba8", "maroon": "#eba0ac", "peach": "#fab387", "yellow": "#f9e2af",
    "green": "#a6e3a1", "teal": "#94e2d5", "sky": "#89dceb", "sapphire": "#74c7ec",
    "blue": "#89b4fa", "lavender": "#b4befe",
}
DEFAULT_ACCENTS = ["pink", "mauve", "peach", "blue"]

# Full Catppuccin palettes (accents + neutrals) for the flavour builds. Mocha is
# the source; Macchiato, Frappe and Latte themes are Mocha with every palette
# colour swapped for the flavour's equivalent.
NEUTRALS = ["text", "subtext1", "subtext0", "overlay2", "overlay1", "overlay0",
            "surface2", "surface1", "surface0", "base", "mantle", "crust"]
PALETTES = {
    "mocha": dict(MOCHA, text="#cdd6f4", subtext1="#bac2de", subtext0="#a6adc8", overlay2="#9399b2",
                  overlay1="#7f849c", overlay0="#6c7086", surface2="#585b70", surface1="#45475a",
                  surface0="#313244", base="#1e1e2e", mantle="#181825", crust="#11111b"),
    "macchiato": dict(rosewater="#f4dbd6", flamingo="#f0c6c6", pink="#f5bde6", mauve="#c6a0f6",
                      red="#ed8796", maroon="#ee99a0", peach="#f5a97f", yellow="#eed49f", green="#a6da95",
                      teal="#8bd5ca", sky="#91d7e3", sapphire="#7dc4e4", blue="#8aadf4", lavender="#b7bdf8",
                      text="#cad3f5", subtext1="#b8c0e0", subtext0="#a5adcb", overlay2="#939ab7",
                      overlay1="#8087a2", overlay0="#6e738d", surface2="#5b6078", surface1="#494d64",
                      surface0="#363a4f", base="#24273a", mantle="#1e2030", crust="#181926"),
    "latte": dict(rosewater="#dc8a78", flamingo="#dd7878", pink="#ea76cb", mauve="#8839ef",
                  red="#d20f39", maroon="#e64553", peach="#fe640b", yellow="#df8e1d", green="#40a02b",
                  teal="#179299", sky="#04a5e5", sapphire="#209fb5", blue="#1e66f5", lavender="#7287fd",
                  text="#4c4f69", subtext1="#5c5f77", subtext0="#6c6f85", overlay2="#7c7f93",
                  overlay1="#8c8fa1", overlay0="#9ca0b0", surface2="#acb0be", surface1="#bcc0cc",
                  surface0="#ccd0da", base="#eff1f5", mantle="#e6e9ef", crust="#dce0e8"),
    "frappe": dict(rosewater="#f2d5cf", flamingo="#eebebe", pink="#f4b8e4", mauve="#ca9ee6",
                   red="#e78284", maroon="#ea999c", peach="#ef9f76", yellow="#e5c890", green="#a6d189",
                   teal="#81c8be", sky="#99d1db", sapphire="#85c1dc", blue="#8caaee", lavender="#babbf1",
                   text="#c6d0f5", subtext1="#b5bfe2", subtext0="#a5adce", overlay2="#949cbb",
                   overlay1="#838ba7", overlay0="#737994", surface2="#626880", surface1="#51576d",
                   surface0="#414559", base="#303446", mantle="#292c3c", crust="#232634"),
}
FLAVOUR_TITLES = {"mocha": "Mocha", "macchiato": "Macchiato", "frappe": "Frappé", "latte": "Latte"}
FLAVOUR_DIRS = {"mocha": "", "macchiato": "Macchiato", "frappe": "Frappe", "latte": "Latte"}

UPSTREAM_ACCENT = "#cba6f7"      # what the oomox Catppuccin-Mocha theme was built with
OOMOX_HIGHLIGHT = "#5294e2"      # oomox default, not a Catppuccin colour
BASE_HIGHLIGHT = MOCHA["blue"]   # ColorScheme-Highlight in the Base theme


def highlight_for(accent, flavour="mocha"):
    """Secondary colour; must stay distinguishable from the accent."""
    pal = PALETTES[flavour]
    return pal["sapphire"] if accent in ("blue", "lavender") else pal["blue"]


def theme_name(part, flavour="mocha"):
    """Folder name: Cocoa-Mauve, Cocoa-Frappe-Mauve, Cocoa-Base, Cocoa-Frappe-Base."""
    fd = FLAVOUR_DIRS[flavour]
    return f"{PREFIX}-{fd + '-' if fd else ''}{part}"


def nudge(hexv):
    """One step off a palette colour, so the accent/highlight swaps skip it."""
    return "#%06x" % (int(hexv.lstrip("#"), 16) + 1)


def log(*a):
    print(*a, flush=True)


def safe_rmtree(path):
    if not os.path.lexists(path):
        return
    if not os.path.exists(os.path.join(path, MARK)):
        sys.exit(f"refusing to delete {path}: not made by this script (no {MARK})")
    shutil.rmtree(path)


def hex_re(*colors):
    return re.compile("|".join(re.escape(c) for c in colors).encode(), re.I)


# ------------------------------------------------------------ index.theme
def read_index(path):
    head, sections, cur = [], [], None
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("[") and line.rstrip().endswith("]"):
            cur = [line.strip()[1:-1], []]
            sections.append(cur)
        elif cur is None:
            head.append(line)
        else:
            cur[1].append(line)
    return head, sections


def write_index(path, head, sections):
    out = list(head)
    for name, lines in sections:
        while lines and not lines[-1].strip():
            lines = lines[:-1]
        out += [f"[{name}]"] + lines + [""]
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


def set_key(lines, key, value):
    pat = re.compile(rf"^{re.escape(key)}(\[.*\])?=")
    lines[:] = [l for l in lines if not (pat.match(l) and "[" in l.split("=")[0])]  # drop translations
    for i, l in enumerate(lines):
        if l.startswith(key + "="):
            lines[i] = f"{key}={value}"
            return
    lines.append(f"{key}={value}")


def get_key(lines, key):
    for l in lines:
        if l.startswith(key + "="):
            return l.split("=", 1)[1]
    return None


# ------------------------------------------------------------- svg writers
def paths(glyph, attrs):
    return "\n".join(
        f'  <path {attrs}{" fill-rule=" + chr(34) + "evenodd" + chr(34) if eo else ""} d="{d}"/>'
        for d, eo in glyph)


def svg_colorscheme(glyph, size=16):
    off = (size - 16) / 2
    tr = f' transform="translate({glyphs.f(off)} {glyphs.f(off)})"' if off else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" version="1.1" '
            f'viewBox="0 0 {size} {size}">\n <defs>\n  <style id="current-color-scheme" type="text/css">\n'
            f'   .ColorScheme-Text {{ color:{UPSTREAM_ACCENT.upper()}; }} '
            f'.ColorScheme-Highlight {{ color:{BASE_HIGHLIGHT}; }}\n  </style>\n </defs>\n'
            f' <g{tr}>\n{paths(glyph, "class=" + chr(34) + "ColorScheme-Text" + chr(34) + " style=" + chr(34) + "fill:currentColor" + chr(34))}\n </g>\n</svg>\n')


def svg_symbolic(glyph):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" version="1.1" viewBox="0 0 16 16">\n'
            f'{paths(glyph, "style=" + chr(34) + "fill:" + UPSTREAM_ACCENT.upper() + chr(34))}\n</svg>\n')


# Tile glyphs come from many sources drawn at different sizes; each one is
# measured and scaled so its longest side fills TILE_FILL of the 16-unit glyph
# box (square-ish shapes a little less), centred.
TILE_FILL = 0.80
TILE_SQUARE_PENALTY = 0.12


def fit_glyph(body):
    import subprocess, io
    from PIL import Image
    probe = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
             f'width="256" height="256" viewBox="0 0 16 16"><g style="fill:#000000">{body}</g></svg>')
    r = subprocess.run(["rsvg-convert", "-w", "256", "-h", "256"], input=probe.encode(), capture_output=True)
    if r.returncode or not r.stdout:
        return body
    bb = Image.open(io.BytesIO(r.stdout)).getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bb:
        return body
    x0, y0, x1, y1 = (v / 16 for v in bb)
    w, h = x1 - x0, y1 - y0
    sq = min(w, h) / max(w, h)
    S = 16 * TILE_FILL * (1 - TILE_SQUARE_PENALTY * sq) / max(w, h)
    tx, ty = 8 - S * (x0 + w / 2), 8 - S * (y0 + h / 2)
    if abs(S - 1) < 0.02 and abs(tx) < 0.1 and abs(ty) < 0.1:
        return body
    return f'<g transform="matrix({S:.5f} 0 0 {S:.5f} {tx:.4f} {ty:.4f})">{body}</g>'


def svg_squircle(glyph, bg, fg):
    t = open(os.path.join(ROOT, "src", "squircle-template.svg"), encoding="utf-8").read()
    body = fit_glyph("\n".join(f'  <path{" fill-rule=" + chr(34) + "evenodd" + chr(34) if eo else ""} d="{d}"/>'
                                for d, eo in glyph))
    return (t.replace("{BG1}", bg[0]).replace("{BG2}", bg[1]).replace("{FG}", fg)
             .replace("{TX}", "52").replace("{TY}", "50").replace("{SC}", "9.5").replace("{GLYPH}", body))


def svg_emblem(glyph, size):
    s = size / 16
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" version="1.1" '
            f'viewBox="0 0 {size} {size}">\n <g transform="scale({glyphs.f(s)})">\n'
            f'  <circle style="fill:#252a35" cx="8" cy="8" r="7"/>\n'
            f'{paths(glyph, "style=" + chr(34) + "fill:#ffffff" + chr(34))}\n </g>\n</svg>\n')




# ------------------------------------------------------------ app tiles
# Every 64px app icon in one style: Catppuccin surface square + accent glyph.
# Our own glyphs (APP) use it directly; installed apps listed in
# src/tile_apps.txt get their upstream one-colour 16px glyph placed on the tile.
# Tile/page gradient (Surface 1 -> Base), one step off the palette values so
# each flavour can give tiles their own gradient (Latte lights them from the top).
TILE_BG = ("#45475b", "#1e1e2f")
TILE_MARK = "translate(52 50) scale(9.5)"     # the glyph slot of squircle-template.svg
# Folder body (Mocha Base in places/): Latte's Base is the light desktop
# colour itself, so light folders get a slightly darker body.
FOLDER_BODY = {"latte": "surface0"}
TILE_FLAVOUR = {   # flavour -> (top, bottom)
    "macchiato": ("surface1", "base"), "frappe": ("surface1", "base"), "latte": ("base", "surface0"),
}


def tile_glyph(s):
    """Inner markup of a one-colour accent glyph (16-unit coordinates), or None."""
    if "<svg:" in s or "<image" in s:
        return None
    s = re.sub(r"<\?xml[^>]*>|<!--.*?-->|<!DOCTYPE[^>]*>", "", s, flags=re.S)
    m = re.search(r"<svg\b[^>]*>", s)
    if not m or "</svg>" not in s:
        return None
    root, inner = m.group(0), s[m.end():s.rindex("</svg>")]
    refs = set(re.findall(r"url\(\s*#([^)\s]+)\s*\)", inner)) | set(re.findall(r'href="#([^"]+)"', inner))
    inner = re.sub(r'<(linearGradient|radialGradient)\b[^>]*\bid="([^"]+)"[^>]*?(?:/>|>.*?</\1>)',
                   lambda x: x.group(0) if x.group(2) in refs else "", inner, flags=re.S)
    used = {c for cl in re.findall(r'class="([^"]*)"', inner) for c in cl.split()}
    inner = re.sub(r"\.((?:ColorScheme|CS-fixed)-[A-Za-z]+)\s*\{[^}]*\}",
                   lambda x: x.group(0) if x.group(1) in used else "", inner)
    cols = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", inner)}
    acc = UPSTREAM_ACCENT.lower()
    if acc not in cols or not cols <= {acc, "#000000", "#ffffff"} or re.search(r"#[0-9a-fA-F]{3}\b", inner):
        return None
    inner = re.sub(r"<style\b.*?</style>", "", inner, flags=re.S)
    # shadow filters break once the glyph is moved onto the tile; drop them
    inner = re.sub(r"filter\s*:\s*url\([^)]*\)\s*;?", "", inner)
    inner = re.sub(r'\sfilter="url\([^)]*\)"', "", inner)
    inner = re.sub(r"currentColor", acc, inner)
    vb = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)', root)
    if vb:
        x, y, w, h = map(float, vb.groups())
    else:
        wm, hm = re.search(r'width="([\d.]+)', root), re.search(r'height="([\d.]+)', root)
        x = y = 0.0; w = float(wm.group(1)) if wm else 16.0; h = float(hm.group(1)) if hm else w
    if (x, y, w, h) != (0.0, 0.0, 16.0, 16.0):
        k = 16.0 / max(w, h)
        inner = f'<g transform="scale({glyphs.f(k)}) translate({glyphs.f(-x)} {glyphs.f(-y)})">{inner}</g>'
    return inner


def svg_tile_markup(inner):
    t = open(os.path.join(ROOT, "src", "squircle-template.svg"), encoding="utf-8").read()
    return (t.replace("{BG1}", TILE_BG[0]).replace("{BG2}", TILE_BG[1]).replace("{FG}", UPSTREAM_ACCENT)
             .replace("{TX}", "52").replace("{TY}", "50").replace("{SC}", "9.5").replace("{GLYPH}", fit_glyph(inner)))


def build_app_tiles(dst, rep):
    done, skipped = 0, []
    for line in open(os.path.join(ROOT, "src", "tile_apps.txt"), encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        name, _, srcrel = line.partition("\t")
        if name in glyphs.APP:
            continue
        src = os.path.join(dst, srcrel or f"apps/16/{name}.svg")
        if not os.path.exists(src):
            skipped.append(name); continue
        inner = tile_glyph(open(os.path.realpath(src), encoding="utf-8", errors="ignore").read())
        if inner is None:
            skipped.append(name); continue
        p = os.path.join(dst, f"apps/64/{name}.svg")
        if os.path.lexists(p):
            os.remove(p)
        open(p, "w", encoding="utf-8").write(svg_tile_markup(inner))
        rep["added"].append(f"apps/64/{name}.svg")
        done += 1
    log(f"app tiles: {done} written, skipped (no one-colour glyph): {', '.join(skipped) or 'none'}")

# ------------------------------------------------------------ app icons
# Apps drawn on their own original icon (src/apps.py), per flavour, at every size. Brand Mauve and
# Blue are nudged one step off the palette so the accent/highlight swaps of
# build_variant leave them alone; the files then carry no accent and are shared
# by every accent of the flavour.
def build_app_icons(dst, flavour, rep=None):
    import apps
    d = os.path.join(dst, "apps", "64")
    keep = {UPSTREAM_ACCENT.lower(): nudge(UPSTREAM_ACCENT), BASE_HIGHLIGHT.lower(): nudge(BASE_HIGHLIGHT)}
    rx = re.compile("|".join(map(re.escape, keep)), re.I)
    n = 0
    # 64 serves 22 px and up; 16 gets the same drawing so an
    # app looks the same in menus, the sidebar and small panels
    dirs = [d] + [os.path.join(dst, "apps", "16")] * os.path.isdir(os.path.join(dst, "apps", "16"))
    for key, svg in apps.icons(PALETTES[flavour], PALETTES["mocha"]).items():
        svg = rx.sub(lambda m: keep[m.group(0).lower()], svg)
        main, *others = apps.NAMES[key]
        for dd in dirs:
            p = os.path.join(dd, f"{main}.svg")
            if os.path.lexists(p):
                os.remove(p)
            open(p, "w", encoding="utf-8").write(svg)
            for a in others:
                q = os.path.join(dd, f"{a}.svg")
                if os.path.lexists(q):
                    if os.path.realpath(q) == os.path.realpath(p):
                        continue
                    os.remove(q)
                os.symlink(f"{main}.svg", q)
        n += 1
        if rep is not None:
            rep["added"].append(f"apps/64/{main}.svg")
    log(f"app icons: {n} drawn on their originals ({FLAVOUR_TITLES[flavour]})")

# ------------------------------------------------------------ redraw helpers
# When a name is redrawn, other names that link to it (apps such as Gourmet or
# YaST that upstream pointed at a settings icon) keep the drawing they had.
def link_index(dst):
    links = {}
    for root, dirs, files in os.walk(dst):
        for f in dirs + files:
            q = os.path.join(root, f)
            if os.path.islink(q):
                links.setdefault(os.path.normpath(os.path.join(root, os.readlink(q))), []).append(q)
    return links


def keep_followers(p, links, mine):
    """before p is replaced: move what p shows to the names linking to it
    (except names in `mine`, which are being redrawn too)"""
    fol = sorted(q for q in links.pop(p, []) if os.path.basename(q)[:-4] not in mine and q not in mine)
    if not fol:
        return
    if os.path.islink(p):
        home = os.path.normpath(os.path.join(os.path.dirname(p), os.readlink(p)))
    else:
        home = fol.pop(0)
        os.remove(home)
        shutil.move(p, home)
    for q in fol:
        os.remove(q)
        os.symlink(os.path.relpath(home, os.path.dirname(q)), q)
    links.setdefault(home, []).extend(fol)


def redraw(dst, rel, text, links, mine):
    p = os.path.join(dst, rel)
    if os.path.lexists(p):
        keep_followers(p, links, mine)
        if os.path.lexists(p):
            os.remove(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)


# ------------------------------------------------------------ system icons
# System Settings categories and pages in Cocoa's own style (src/sysicons.py):
# each settings group has its own Catppuccin colour. Written per flavour at 64
# and 16 px (16 with a bolder stroke); colours are nudged off the palette so the
# accent/highlight swaps of build_variant leave them alone.
def build_system_icons(dst, flavour):
    import sysicons, apps
    owned = {n for names in apps.NAMES.values() for n in names}   # app icons stay original
    c = PALETTES[flavour]
    light = int(c["base"][1:3], 16) > 0x80
    swap = {UPSTREAM_ACCENT.lower(), BASE_HIGHLIGHT.lower()}
    keep = lambda v: nudge(v) if v.lower() in swap else v
    mine = {x for names in sysicons.NAMES.values() for x in names}
    links = link_index(dst)
    n = kept = 0
    for key, names in sysicons.NAMES.items():
        names = [x for x in names if x not in owned]
        for size, width in (("64", 4.0), ("16", 5.0)):
            d = os.path.join(dst, "apps", size)
            if not os.path.isdir(d) or os.path.islink(d):
                continue
            svg = sysicons.icon(key, c, light, width, keep)
            for name in names:
                p = os.path.join(d, f"{name}.svg")
                if os.path.lexists(p):
                    kept += len(links.get(p, []))
                    keep_followers(p, links, mine)
                    if os.path.lexists(p):
                        os.remove(p)
                open(p, "w", encoding="utf-8").write(svg)
        n += len(names)
    log(f"system icons: {n} names in Cocoa's settings style, {kept} linked names kept as they were "
        f"({FLAVOUR_TITLES[flavour]})")

# ------------------------------------------------------------ tray icons
# The Notifications applet and Cachy-Update in the tray (src/tray.py): glyph in
# the accent marker, status colours from the flavour. Written per flavour after
# the app icons, at 16/22/24 (apps/16 too where the name is there, since apps/
# wins over panel/ in lookups); apps_22 links these names to the 16 px glyph.
def tray_dirs(dst, name):
    if name.endswith("-symbolic"):
        have = [os.path.relpath(p, dst) for p in glob.glob(os.path.join(dst, "*", "symbolic", f"{name}.svg"))]
        return have or [f"status/symbolic/{name}.svg"]
    have = [f"apps/16/{name}.svg"] if os.path.lexists(os.path.join(dst, "apps", "16", f"{name}.svg")) else []
    sub = "panel" if name.startswith("cachy-update") else "status"
    return have + [f"{sub}/{s}/{name}.svg" for s in ("16", "22", "24")]


def build_tray_icons(dst, flavour):
    import tray
    c = PALETTES[flavour]
    acc = UPSTREAM_ACCENT
    mine = set(tray.BELL_NAMES) | set(tray.CACHY_NAMES)
    links = link_index(dst)
    for name, state in tray.BELL_NAMES.items():
        for rel in tray_dirs(dst, name):
            redraw(dst, rel, tray.bell(acc, c, state), links, mine)
    for name, (badge, kind) in tray.CACHY_NAMES.items():
        for rel in tray_dirs(dst, name):
            redraw(dst, rel, tray.cachy(acc, c[badge], kind), links, mine)
    # Easy Effects asks for its -symbolic name in the tray; at 16/22 px that was
    # its full-colour app icon. Give it the one-colour glyph.
    ee = "com.github.wwmm.easyeffects"
    if ee in glyphs.APP:
        redraw(dst, f"apps/16/{ee}-symbolic.svg", svg_symbolic(glyphs.APP[ee]["glyph"]), links, mine)
    log(f"tray icons: {len(tray.BELL_NAMES)} notification and {len(tray.CACHY_NAMES)} Cachy-Update names "
        f"({FLAVOUR_TITLES[flavour]})")


# Tray and panel glyphs take Plasma's text colour: Plasma restyles icons that
# carry the "current-color-scheme" style sheet, so they are light on a dark
# panel and dark on a light one. Covers panel/*, status/symbolic and the names
# tray items ask for (TRAY_TEXT); app toolbars keep the accent elsewhere.
TRAY_TEXT = ["klipper-symbolic", "com.github.wwmm.easyeffects-symbolic",
             "com.github.wwmm.easyeffects-symbolic-symbolic",   # Plasma's tray tries <name>-symbolic first
             "easyeffects-symbolic",
             "telegram-panel", "telegram-attention-panel", "telegram-mute-panel",
             "desktop-symbolic"]          # the Show Desktop applet
_ACC_RX = re.compile(re.escape(UPSTREAM_ACCENT), re.I)
_TAG_RX = re.compile(r"<(path|circle|rect|ellipse|polygon|polyline|line|g|use)\b[^>]*>")
CCS = '<style id="current-color-scheme" type="text/css">.ColorScheme-Text {{ color:{text}; }}</style>'


def text_svg(t, text):
    if "current-color-scheme" in t or not _ACC_RX.search(t):
        return None
    t = re.sub(r'id="cs-fixed"', 'id="current-color-scheme"', t)
    t = re.sub(r"\.CS-fixed-Text\s*\{\s*color:\s*#[0-9a-fA-F]{6};?\s*\}", f".ColorScheme-Text {{ color:{text}; }}", t)
    t = t.replace('class="CS-fixed-Text"', 'class="ColorScheme-Text"')

    def tag(m):
        g = m.group(0)
        if not _ACC_RX.search(g):
            return g
        g = _ACC_RX.sub("currentColor", g)
        if "ColorScheme-Text" in g:
            return g
        if 'class="' in g:
            return g.replace('class="', 'class="ColorScheme-Text ', 1)
        return g.replace(m.group(1), m.group(1) + ' class="ColorScheme-Text"', 1)
    t = _TAG_RX.sub(tag, t)
    if "current-color-scheme" not in t:
        t = re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + "<defs>" + CCS.format(text=text) + "</defs>", t, count=1)
    return t


# status/symbolic names the Plasma tray applets show (volume, network, battery,
# Bluetooth, brightness, notifications, KDE Connect, keyboard indicators, ...)
TRAY_STATUS = ("audio-volume", "audio-on", "audio-off", "microphone-sensitivity", "network-", "nm-",
               "battery", "bluetooth", "display-brightness", "brightness", "notification",
               "kdeconnect", "input-caps", "input-num", "redshift-status", "night-light",
               "airplane-mode", "touchpad", "update-", "software-update")


def follow_text(dst, c):
    """runs after pin_classes (Base) / build_tray_icons (flavour bases). Each tray
    name gets its own text-colour glyph; names outside the tray that shared the
    file keep the accent drawing."""
    import tray
    occ = []                                   # (path, name) the tray uses
    for sub in ("panel/16", "panel/22", "panel/24"):
        d = os.path.join(dst, sub)
        if os.path.isdir(d) and not os.path.islink(d):
            occ += [(os.path.join(d, f), f[:-4]) for f in os.listdir(d) if f.endswith(".svg")]
    d = os.path.join(dst, "status/symbolic")
    occ += [(os.path.join(d, f), f[:-4]) for f in os.listdir(d)
            if f.endswith(".svg") and f.startswith(TRAY_STATUS)]
    for name in list(tray.BELL_NAMES) + list(tray.CACHY_NAMES) + TRAY_TEXT:
        occ += [(p, name) for p in glob.glob(os.path.join(dst, "*", "*", f"{name}.svg"))
                if p.split(os.sep)[-2] in ("16", "22", "24", "symbolic")
                and not os.path.islink(os.path.dirname(p))]      # e.g. apps/22 -> 64 early on
    mine = {os.path.normpath(p) for p, _ in occ}      # these exact files, not every same-named one
    occ = [(os.path.normpath(p), name) for p, name in occ]
    links = link_index(dst)
    n = 0
    # real files first, then links (which may now point at a converted file)
    for p, name in sorted(set(occ), key=lambda x: (os.path.islink(x[0]), x[0])):
        if not os.path.lexists(p):
            continue
        real = os.path.realpath(p)
        if not os.path.isfile(real):
            continue
        new = text_svg(open(real, encoding="utf-8", errors="replace").read(), c["text"])
        if new is None:
            continue                           # no accent, or converted already
        keep_followers(p, links, mine)         # outside names keep the accent glyph
        if os.path.lexists(p):
            os.remove(p)                       # a link becomes its own copy
        open(p, "w", encoding="utf-8").write(new)
        n += 1
    log(f"{n} panel and tray glyphs follow the panel's text colour")
    return n


# ------------------------------------------------------------ device tiles
# 64px device icons (drives, USB, phones, printers, ...) and the Trash were loud
# teal tiles upstream; they become Cocoa tiles with the device's own one-colour
# glyph, like the app icons.
PLACE_TILES = ["user-trash", "user-trash-full"]


def build_device_tiles(dst, rep):
    jobs = []
    D = os.path.join(dst, "devices", "64")
    for n in sorted(os.listdir(D)):
        b = n[:-4]
        if n.endswith(".svg") and not os.path.islink(os.path.join(D, n)) and b not in glyphs.DEVICE_TILES:
            jobs.append(("devices", b, [("devices/symbolic", "-symbolic"), ("devices/16", ""),
                                        ("devices/22", ""), ("status/symbolic", "-symbolic")]))
    for b in PLACE_TILES:
        jobs.append(("places", b, [("places/16", ""), ("places/symbolic", "-symbolic")]))
    # links (e.g. drive-removable-media) whose target is not a tile get their own
    for n in sorted(os.listdir(D)):
        p = os.path.join(D, n)
        if n.endswith(".svg") and os.path.islink(p) and n[:-4] not in glyphs.DEVICE_TILES:
            tgt = os.path.realpath(p)
            if os.path.dirname(tgt) != os.path.realpath(D) or not os.path.exists(tgt):
                jobs.append(("devices", n[:-4], [("devices/symbolic", "-symbolic"), ("devices/16", ""),
                                                 ("devices/22", ""), ("status/symbolic", "-symbolic")]))
    done, skipped = 0, []
    for ctx, b, sources in jobs:
        inner = None
        for d, suf in sources:
            q = os.path.join(dst, d, b + suf + ".svg")
            if os.path.exists(q):
                inner = tile_glyph(open(os.path.realpath(q), encoding="utf-8", errors="ignore").read())
                if inner:
                    break
        if not inner:
            skipped.append(b)
            continue
        p = os.path.join(dst, ctx, "64", b + ".svg")
        if os.path.lexists(p):
            os.remove(p)
        open(p, "w", encoding="utf-8").write(svg_tile_markup(inner))
        done += 1
    log(f"device/place tiles: {done} written, skipped (no glyph): {', '.join(skipped) or 'none'}")


# ------------------------------------------------------------ folder colours
# Dolphin's "Assign folder colour" uses folder-<colour>[-<kind>]; upstream drew
# them as loud full-colour folders. Each becomes the matching Cocoa folder
# (dark body, coloured tab) in a Catppuccin Mocha colour. Mauve and Blue are
# nudged by one step so the per-accent and highlight recolouring leave them alone.
FOLDER_COLOURS = {
    "red": "#f38ba8", "yellow": "#f9e2af", "orange": "#fab387", "green": "#a6e3a1",
    "cyan": "#94e2d5", "blue": "#89b4fb", "violet": "#cba6f8",
    "brown": "#eba0ac",   # Catppuccin has no brown: Maroon
    "grey": "#9399b2",    # Overlay 2
}


def build_folder_colours(dst, rep):
    acc = re.compile(re.escape(UPSTREAM_ACCENT), re.I)
    pat = re.compile(r"folder-(%s)(-.*)?\.svg$" % "|".join(FOLDER_COLOURS))
    done = 0
    places = os.path.join(dst, "places")
    for d in sorted(os.listdir(places)):
        D = os.path.join(places, d)
        if os.path.islink(D) or not os.path.isdir(D):
            continue
        for n in os.listdir(D):
            m = pat.match(n)
            p = os.path.join(D, n)
            if not m or os.path.islink(p):
                continue
            src = os.path.join(D, "folder" + (m.group(2) or "") + ".svg")
            if not os.path.exists(src):
                continue
            svg = open(os.path.realpath(src), encoding="utf-8", errors="ignore").read()
            if not acc.search(svg):
                continue
            open(p, "w", encoding="utf-8").write(acc.sub(FOLDER_COLOURS[m.group(1)], svg))
            done += 1
    log(f"folder colours: {done} files restyled ({', '.join(FOLDER_COLOURS)})")


# ------------------------------------------------------------- file types
# File-type icons: a dark Mocha page (64px design for 32-64, a wider 16px one
# for 16-24) whose folded
# corner carries a Catppuccin category colour, like the folder tab, with the
# category's one-colour glyph. First matching rule wins. Blue and Mauve are
# nudged by one step so accent/highlight recolouring leaves them alone.
MIME_RULES = [
    ("text",         r"^(text-plain|text-x-generic|text-x-readme|text-x-log|text-x-changelog|text-x-markdown|"
                     r"text-markdown|text-x-copying|text-x-authors|text-x-install)$", "text-x-generic", "#a6adc8"),
    ("ebook",        r"epub|mobipocket|fictionbook|djvu|ebook",                  "x-office-document", "#89b4fb"),
    ("pdf",          r"pdf|postscript|x-dvi",                                   "x-office-document", "#f38ba8"),
    ("archive",      r"zip|tar|compress|archive|7z|rar|gzip|bzip|-xz|zstd|lzma|lzip|lzop|cpio|cab|arj|"
                     r"package|deb|rpm|apk|iso|cd-image|disk-image|raw-disk|squashfs|appimage|flatpak|snap|"
                     r"virtualbox|amiga-disk|-(ace|arc|bin|lha|lhz|shar|stuffit|tha|thz|tzo|xar|zoo|jar)$",
                                                                                "package-x-generic", "#f9e2af"),
    ("spreadsheet",  r"spreadsheet|excel|csv|calc|gnumeric|sheet|(^|[-.])table|database|access|gnucash","x-office-spreadsheet", "#a6e3a1"),
    ("presentation", r"presentation|powerpoint|impress|slide|keynote",           "x-office-presentation", "#fab387"),
    ("calendar",     r"calendar|ical|vcal",                                      "x-office-calendar", "#89dceb"),
    ("document",     r"msword|wordprocessing|opendocument|document|rtf|abiword|office|epub|djvu|ebook|"
                     r"fictionbook|mobipocket|kword|word|gddoc|gdform|gdnote|publisher|lyx|scribus|mbox", "x-office-document", "#89b4fb"),
    ("font",         r"font|truetype|opentype|ttf|otf|woff",                     "font-x-generic", "#f2cdcd"),
    ("image",        r"image|svg|graphics|photo|drawing|xcf|krita|inkscape|gimp|bitmap|icon|vector|vestor|"
                     r"gddraw|blender|model|animation",
                                                                                "image-x-generic", "#cba6f8"),
    ("audio",        r"audio|sound|music|midi|playlist|mpegurl|flac|ogg|opus|riff","audio-x-generic", "#f5c2e7"),
    ("video",        r"video|movie|matroska|flash|subtitle|subrip|mp4|webm",     "video-x-generic", "#94e2d5"),
    ("web",          r"html|xml|css|xhtml|web|rss|atom|xslt",                    "text-html", "#b4befe"),
    ("code",         r"text-x|script|python|java|ruby|perl|php|shell|json|yaml|toml|source|sql|make|"
                     r"javascript|typescript|rust|golang|cmake|patch|diff|kotlin|csharp|lua", "text-x-script", "#b4befe"),
    ("executable",   r"executable|sharedlib|x-object|dosexec|ms-dos|desktop|x-msi|wine|exe|software|octet-stream|"
                     r"-rom$|install|gambas|mono-develop|glade|extension",  None, "#eba0ac"),
    ("template",     r"template",                                                "text-x-generic-template", "#a6adc8"),
    ("text",         r"text|txt|plain|log|readme|markdown|tex|ascii",           "text-x-generic", "#a6adc8"),
]
MIME_DEFAULT = ("other", "text-x-generic", "#9399b2")
MIME_PAGE = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
             ' <defs>\n  <linearGradient id="mt_page" x1="0" x2="0" y1="0" y2="1">\n'
             '   <stop offset="0" stop-color="{BG1}"/>\n   <stop offset="1" stop-color="{BG2}"/>\n'
             '  </linearGradient>\n </defs>\n'
             ' <path fill="#000000" opacity=".25" d="M14,6H40L54,20V57Q54,62 49,62H15Q10,62 10,57V10Q10,6 14,6Z"/>\n'
             ' <path fill="url(#mt_page)" d="M14,4H40L54,18V55Q54,60 49,60H15Q10,60 10,55V8Q10,4 14,4Z"/>\n'
             ' <path fill="#ffffff" opacity=".06" d="M14,4H40V5H14Q11,5 11,8V55H10V8Q10,4 14,4Z"/>\n'
             ' <path fill="{COL}" d="M40,4V14Q40,18 44,18H54Z"/>\n'
             ' <g transform="translate({TX} {TY}) scale({SC})" style="fill:{COL}">\n{GLYPH}\n </g>\n</svg>\n')


MIME_PAGE_SMALL = ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">\n'
                   ' <defs>\n  <linearGradient id="mt_page" x1="0" x2="0" y1="0" y2="1">\n'
                   '   <stop offset="0" stop-color="{BG1}"/>\n   <stop offset="1" stop-color="{BG2}"/>\n'
                   '  </linearGradient>\n </defs>\n'
                   ' <path fill="url(#mt_page)" d="M3.4,0.6H10L13.6,4.2V14.2Q13.6,15.4 12.4,15.4H3.6Q2.4,15.4 2.4,14.2V1.6Q2.4,0.6 3.4,0.6Z"/>\n'
                   ' <path fill="{COL}" d="M10,0.6V3.4Q10,4.2 10.8,4.2H13.6Z"/>\n'
                   ' <g transform="translate({TX} {TY}) scale({SC})" style="fill:{COL}">\n{GLYPH}\n </g>\n</svg>\n')
MIME_SKIP = re.compile(r"^(inode|x-content)-|^x-cocoa-page-")


# Names that are folders, not apps: upstream also links them under apps/, and
# apps/ is searched before places/, so its blue monitor replaced the Desktop folder.
# Only the links go: the files they point at (desktop.svg is the display-settings
# icon many app names link to) stay.
PLACE_ONLY = ["user-desktop", "folder-remote", "network-workgroup"]


# The Desktop folder: upstream draws it as a monitor tile; Cocoa gives it the
# folder every other place uses, with a monitor glyph in the same outline style
# as the Documents page (a screen with a panel strip, on a stand).
DESKTOP_GLYPH = ("M80 100c-4.4 0-8 3.6-8 8v64c0 4.4 3.6 8 8 8h40v16h-16c-2.7 0-4.8 2.1-4.8 4.8S101.3 205.6 104 205.6"
                 "h48c2.7 0 4.8-2.1 4.8-4.8S154.7 196 152 196h-16v-16h40c4.4 0 8-3.6 8-8v-64c0-4.4-3.6-8-8-8H80z"
                 "m0 4.8h96c1.8 0 3.2 1.4 3.2 3.2v52H76.8v-52c0-1.8 1.4-3.2 3.2-3.2z")


def desktop_folder(dst):
    src = os.path.join(dst, "places", "64", "folder-oomox-documents.svg")
    out = os.path.join(dst, "places", "64", "user-oomox-desktop.svg")
    if not os.path.exists(src):
        return
    s = open(src, encoding="utf-8").read()
    i = s.rfind("<g fill=")
    s = s[:i] + f'<g fill="{UPSTREAM_ACCENT}">\n  <path fill-rule="evenodd" d="{DESKTOP_GLYPH}"/>\n </g>\n</svg>\n'
    if os.path.lexists(out):
        os.remove(out)
    open(out, "w", encoding="utf-8").write(s)


# 22 px is what the panel and System Settings' sidebar ask for at common scales.
# apps/22 linked to apps/16 (Cocoa's small glyphs), so a tile app showed a bare
# glyph in the panel beside full icons. Linking all of apps/22 to apps/64 fixed
# that but swapped every settings and category icon for its big full-colour
# drawing. So apps/22 is its own folder: tile apps (src/tile_apps.txt and
# src/glyphs.py, with their aliases) link to their 64 px tile, everything else
# keeps its 16 px glyph.
def apps_22(dst):
    import glyphs
    tiles = set(glyphs.APP)
    for line in open(os.path.join(ROOT, "src", "tile_apps.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            tiles.add(line.split("\t")[0].strip())
    import tray
    tiles -= set(tray.CACHY_NAMES) | set(TRAY_TEXT)      # tray glyphs, not the app tile
    d16, d64 = os.path.join(dst, "apps", "16"), os.path.join(dst, "apps", "64")
    d22 = os.path.join(dst, "apps", "22")
    if os.path.islink(d22) or os.path.isfile(d22):
        os.remove(d22)
    elif os.path.isdir(d22):
        shutil.rmtree(d22)
    os.mkdir(d22)
    n_tile = 0
    for e in os.scandir(d16):
        if not e.name.endswith(".svg"):
            continue
        real = os.path.basename(os.path.realpath(e.path))[:-4]
        if (e.name[:-4] in tiles or real in tiles) and os.path.exists(os.path.join(d64, e.name)):
            os.symlink(f"../64/{e.name}", os.path.join(d22, e.name)); n_tile += 1
        else:
            os.symlink(f"../16/{e.name}", os.path.join(d22, e.name))
    for name in ("22@2x",):
        p = os.path.join(dst, "apps", name)
        if os.path.lexists(p):
            os.remove(p) if os.path.islink(p) else shutil.rmtree(p)
        os.symlink("22", p)
    log(f"apps/22: {n_tile} tile apps use their 64 px tile, the rest the 16 px glyph")


# A few upstream glyphs (compiz, qt, scanner, mumble, crossover, vim) reference
# Inkscape clip paths or filters that Qt and librsvg read differently: Plasma
# drew them blank or oversized, GTK drew others blank. Small and symbolic glyphs
# are flat one-colour shapes, so dropping those references draws them the same
# everywhere. tools/qtcheck.py compares the two renderers over a whole build.
QT_UNSAFE = [re.compile(r'\s*clip-path="url\(#clipPath-[^)]*\)"'),
             re.compile(r'filter:url\(#[^)]*\);?')]


def qt_safe(dst):
    n = 0
    for d in glob.glob(os.path.join(dst, "*", "*")):
        if os.path.islink(d) or os.path.basename(d).split("@")[0] not in ("16", "22", "24", "symbolic"):
            continue
        for f in os.scandir(d):
            if f.is_symlink() or not f.name.endswith(".svg"):
                continue
            s = open(f.path, encoding="utf-8", errors="surrogateescape").read()
            t = s
            for rx in QT_UNSAFE:
                t = rx.sub("", t)
            if t != s:
                with open(f.path, "w", encoding="utf-8", errors="surrogateescape") as o:
                    o.write(t)
                n += 1
    log(f"qt-safe: {n} small glyphs had clip or filter references removed")


def drop_app_shadows(dst):
    n = 0
    for d in glob.glob(os.path.join(dst, "apps", "*")):
        for name in PLACE_ONLY:
            for suffix in ("", "-symbolic"):
                p = os.path.join(d, f"{name}{suffix}.svg")
                if os.path.islink(p):
                    os.remove(p)
                    n += 1
    # and the reverse: upstream links some app names (org.kde.dolphin) under places/,
    # which GTK finds before Cocoa's own drawing in apps/
    import apps
    drawn = {n for names in apps.NAMES.values() for n in names}
    for d in glob.glob(os.path.join(dst, "places", "*")):
        for name in drawn:
            p = os.path.join(d, f"{name}.svg")
            if os.path.islink(p):
                os.remove(p)
                n += 1
    log(f"places: {n} links between app and folder names removed")


def build_mime_pages(dst, rep):
    acc = re.compile(re.escape(UPSTREAM_ACCENT), re.I)
    glyph_cache, counts = {}, {}

    def glyph(name):
        if name not in glyph_cache:
            inner = None
            if name:
                for d in ("mimetypes/symbolic", "apps/symbolic", "actions/symbolic"):
                    p = os.path.join(dst, d, f"{name}-symbolic.svg")
                    if os.path.exists(p):
                        inner = tile_glyph(open(os.path.realpath(p), encoding="utf-8", errors="ignore").read())
                        if inner:
                            break
            if inner is None:      # executables and anything without a glyph: a cog
                inner = "\n".join(f'<path{" fill-rule=" + chr(34) + "evenodd" + chr(34) if eo else ""} '
                                  f'fill="{UPSTREAM_ACCENT}" d="{d}"/>' for d, eo in glyphs.cog())
            glyph_cache[name] = fit_glyph(inner)
        return glyph_cache[name]

    # Every file-type name (upstream's plus the freedesktop list in
    # src/mime_icons.txt) is sorted by its *own* name (upstream links e.g.
    # ms-excel to a document icon) and linked to one shared page per category,
    # in mimetypes/64 (also serves 32/48) and mimetypes/16 (also 22/24).
    listed = [l.strip() for l in open(os.path.join(ROOT, "src", "mime_icons.txt"), encoding="utf-8")
              if l.strip() and not l.startswith("#")]
    # a places name (user-home, folder, ...) must never become a file page: mimetypes/
    # is searched before places/, so the page would replace the folder in Dolphin
    place_names = {n[:-4] for _, _, fs in os.walk(os.path.join(dst, "places")) for n in fs if n.endswith(".svg")}
    for size, tpl, sc, cy in (("64", MIME_PAGE, 2.35, 36.5), ("16", MIME_PAGE_SMALL, 0.72, 9.5)):
        D = os.path.join(dst, "mimetypes", size)
        names = {n[:-4] for n in os.listdir(D) if n.endswith(".svg")} | set(listed)
        pages = {}
        for key in sorted(names):
            if MIME_SKIP.search(key):
                continue
            p = os.path.join(D, key + ".svg")
            if key in place_names:
                if os.path.lexists(p):
                    os.remove(p)
                continue
            cat, gname, col = MIME_DEFAULT
            for c, rx, g, cl in MIME_RULES:
                if re.search(rx, key.lower()):
                    cat, gname, col = c, g, cl
                    break
            if cat not in pages:
                half = 8 * (64 if size == "64" else 16) / 16
                svg = (tpl.replace("{BG1}", TILE_BG[0]).replace("{BG2}", TILE_BG[1]).replace("{COL}", col)
                       .replace("{TX}", glyphs.f(half - 8 * sc)).replace("{TY}", glyphs.f(cy - 8 * sc))
                       .replace("{SC}", glyphs.f(sc)).replace("{GLYPH}", acc.sub(col, glyph(gname))))
                pages[cat] = f"x-cocoa-page-{cat}.svg"
                open(os.path.join(D, pages[cat]), "w", encoding="utf-8").write(svg)
            if os.path.lexists(p):
                os.remove(p)
            os.symlink(pages[cat], p)
            if size == "64":
                counts[cat] = counts.get(cat, 0) + 1
    log("file-type pages: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])))


# ------------------------------------------------------------------ battery
# Plasma's BatteryIcon asks for battery-NNN[-charging][-profile-X] in steps of
# 10 (and battery-profile-X when full and plugged in). Upstream only had even
# steps, so e.g. battery-070 fell back to the generic 'battery' power logo.
# Own set: outline + level bar, red <=10 %, yellow 20 %, accent above; a bolt
# (XOR'd with the bar so it always shows) when plugged in.
BATTERY_LOW = "#f38ba8"    # Catppuccin red
BATTERY_WARN = "#f9e2af"   # Catppuccin yellow
BATTERY_DIRS = ["panel/16", "panel/22", "panel/24", "status/symbolic"]
BATTERY_PROFILES = ["performance", "powersave", "balanced", "power-saver"]


def svg_battery(level, charging):
    col = BATTERY_LOW if level <= 10 else BATTERY_WARN if level <= 20 else UPSTREAM_ACCENT.upper()
    outline = glyphs.rring(1.0, 3.5, 13.0, 9.0, 2.0, 1.25)
    tip = glyphs.rect(14.4, 6.3, 1.4, 3.4, 0.6)
    w = 0 if level == 0 else max(1.3, 9.0 * level / 100)
    bar = glyphs.rect(3.0, 5.5, w, 5.0, 0.7) if w else ""
    bolt = glyphs.poly((8.7, 5.4), (5.7, 8.35), (7.45, 8.35), (6.6, 10.6), (9.6, 7.55), (7.85, 7.55))
    inner = bar + (bolt if charging else "")
    body = (f'  <path fill-rule="evenodd" style="fill:{col}" d="{outline}"/>\n'
            f'  <path style="fill:{col}" d="{tip}"/>\n')
    if inner:
        body += f'  <path fill-rule="evenodd" style="fill:{col}" d="{inner}"/>\n'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" version="1.1" '
            f'viewBox="0 0 16 16">\n{body}</svg>\n')


def build_battery(dst, rep):
    def place(rel, text=None, link=None):
        p = os.path.join(dst, rel)
        if os.path.lexists(p):
            os.remove(p)
        if link:
            os.symlink(link, p)
        else:
            open(p, "w", encoding="utf-8").write(text)
        rep["added"].append(rel)
    for d in BATTERY_DIRS:
        if not os.path.isdir(os.path.join(dst, d)):
            continue
        sufs = [""] + (["-symbolic"] if d.endswith("symbolic") else [])
        for lvl in range(0, 101, 10):
            for ch in (False, True):
                base = f"battery-{lvl:03d}" + ("-charging" if ch else "")
                svg = svg_battery(lvl, ch)
                for suf in sufs:
                    place(f"{d}/{base}{suf}.svg", text=svg)
                    for pr in BATTERY_PROFILES:
                        place(f"{d}/{base}-profile-{pr}{suf}.svg", link=f"{base}{suf}.svg")
        for suf in sufs:
            for pr in BATTERY_PROFILES:
                place(f"{d}/battery-profile-{pr}{suf}.svg", link=f"battery-100-charging{suf}.svg")

# ------------------------------------------------- optical size normalising
# Panel/tray and symbolic icons were drawn at very different sizes inside their
# canvas (panel/24: 67%, panel/22: 73%, */symbolic: ~90%), so the tray mixed
# tiny and huge glyphs. Every real file in these folders is measured (rendered
# with rsvg-convert) and re-wrapped so its glyph fills FILL of the canvas,
# centred. Square-ish glyphs get a little less so they don't look heavier.
NORMALISE_DIRS = ["panel/16", "panel/22", "panel/24", "actions/symbolic", "apps/symbolic",
                  "categories/symbolic", "devices/symbolic", "mimetypes/symbolic",
                  "places/symbolic", "status/symbolic"]
FILL = 0.86
SQUARE_PENALTY = 0.10
CACHE = os.path.join(OUT, ".measure-cache.json")
ROOT_TAG = re.compile(r"<svg\b[^>]*>", re.S)


def _num(tag, attr):
    m = re.search(rf'\b{attr}="\s*([-\d.]+)', tag)
    return float(m.group(1)) if m else None


def _viewbox(tag):
    m = re.search(r'viewBox="([^"]+)"', tag)
    if m:
        v = [float(x) for x in re.split(r"[\s,]+", m.group(1).strip())]
        if len(v) == 4 and v[2] > 0 and v[3] > 0:
            return v
    w, h = _num(tag, "width"), _num(tag, "height")
    return [0, 0, w, h] if w and h else None


def _measure(job):
    """-> (key, [x0,y0,x1,y1] in 0..1 of the viewBox) or (key, None)."""
    import subprocess, io
    from PIL import Image
    key, path = job
    px = 256
    r = subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), path], capture_output=True)
    if r.returncode or not r.stdout:
        return key, None
    a = Image.open(io.BytesIO(r.stdout)).getchannel("A").point(lambda v: 255 if v > 40 else 0)
    bb = a.getbbox()
    return key, ([b / px for b in bb] if bb else None)


def normalise_sizes(theme):
    import hashlib, json
    from concurrent.futures import ProcessPoolExecutor
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    files, seen = [], set()
    for d in NORMALISE_DIRS:
        full = os.path.join(theme, d)
        if not os.path.isdir(full) or os.path.realpath(full) in seen:
            continue
        seen.add(os.path.realpath(full))
        canvas = int(d.split("/")[1]) if d.split("/")[1].isdigit() else 16
        for n in sorted(os.listdir(full)):
            p = os.path.join(full, n)
            if n.endswith(".svg") and not os.path.islink(p) and os.path.isfile(p):
                b = open(p, "rb").read()
                files.append((p, canvas, b, hashlib.sha1(b).hexdigest()))
    todo = [(h, p) for p, c, b, h in files if h not in cache]
    if todo:
        with ProcessPoolExecutor() as ex:
            for k, bb in ex.map(_measure, todo, chunksize=32):
                cache[k] = bb
        json.dump(cache, open(CACHE, "w"))
    changed = skipped = 0
    for p, canvas, b, h in files:
        bb = cache.get(h)
        s = b.decode("utf-8", "replace")
        m = ROOT_TAG.search(s)
        vb = _viewbox(m.group(0)) if m else None
        if not bb or not vb or "<image" in s or "</svg>" not in s or "<svg:" in s:
            skipped += 1
            continue
        vx, vy, vw, vh = vb
        # glyph box in viewBox units (render was square, so map each axis)
        gx0, gy0 = vx + bb[0] * vw, vy + bb[1] * vh
        gx1, gy1 = vx + bb[2] * vw, vy + bb[3] * vh
        gw, gh = gx1 - gx0, gy1 - gy0
        if gw <= 0 or gh <= 0:
            skipped += 1
            continue
        sq = min(gw, gh) / max(gw, gh)
        target = FILL * canvas * (1 - SQUARE_PENALTY * sq)
        S = target / max(gw, gh)
        base_S = canvas / max(vw, vh)
        S = max(min(S, base_S * 1.45), base_S * 0.5)      # never distort wildly
        tx = canvas / 2 - S * (gx0 + gw / 2)
        ty = canvas / 2 - S * (gy0 + gh / 2)
        if (abs(S / base_S - 1) < 0.03 and abs(tx - (-vx * base_S)) < 0.25
                and abs(ty - (-vy * base_S)) < 0.25 and vw == canvas and vh == canvas):
            continue
        tag = m.group(0)
        new_tag = re.sub(r'\s(width|height|viewBox)="[^"]*"', "", tag)
        new_tag = new_tag[:-1].rstrip("/").rstrip() + \
            f' width="{canvas}" height="{canvas}" viewBox="0 0 {canvas} {canvas}">'
        inner = s[m.end():s.rindex("</svg>")]
        keep = "".join(re.findall(r"<defs\b.*?</defs>|<style\b.*?</style>", inner, re.S))
        body = re.sub(r"<defs\b.*?</defs>|<style\b.*?</style>", "", inner, flags=re.S)
        out = (s[:m.start()] + new_tag + "\n" + keep +
               f'\n<g transform="matrix({S:.5f} 0 0 {S:.5f} {tx:.4f} {ty:.4f})">' + body + "</g>\n</svg>\n")
        open(p, "w", encoding="utf-8").write(out)
        changed += 1
    log(f"size-normalised {changed} of {len(files)} panel/symbolic icons "
        f"(fill {int(FILL * 100)}%, {skipped} unmeasurable left as is)")


# ------------------------------------------------------------------ base
def unpack_upstream():
    """Extract the vendored upstream snapshot to build/.upstream and return its path."""
    import tarfile
    dest = os.path.join(OUT, ".upstream")
    theme = os.path.join(dest, "Catppuccin-Mocha")
    if os.path.isdir(theme):
        shutil.rmtree(dest)
    os.makedirs(dest, exist_ok=True)
    log(f"unpacking {os.path.relpath(UPSTREAM_TARBALL, ROOT)}")
    with tarfile.open(UPSTREAM_TARBALL) as t:
        t.extractall(dest, filter="tar")
    return theme


def check_source(src):
    if not os.path.isfile(os.path.join(src, "index.theme")):
        sys.exit(f"{src}: no index.theme")
    fake = 0
    for dp, dn, fn in os.walk(src):
        for n in fn:
            p = os.path.join(dp, n)
            if n.endswith(".svg") and not os.path.islink(p) and os.path.getsize(p) < 200:
                if b"<svg" not in open(p, "rb").read():
                    fake += 1
    if fake:
        sys.exit(f"{src}: {fake} .svg files are not SVGs (symlinks flattened into text). "
                 "Use an intact copy, e.g. ~/.local/share/icons/Catppuccin-Mocha")


def put(theme, rel, text, report):
    p = os.path.join(theme, rel)
    if os.path.lexists(p):
        report["skipped"].append(rel)
        return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    report["added"].append(rel)
    return True


def real_size_dirs(theme, ctx):
    d = os.path.join(theme, ctx)
    out = []
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if os.path.isdir(p) and not os.path.islink(p) and n.isdigit():
            out.append(int(n))
    return out


def build_base(src):
    src = os.path.abspath(os.path.expanduser(src))
    check_source(src)
    dst = os.path.join(OUT, BASE)
    safe_rmtree(dst)
    log(f"copying {src} -> {dst}")
    shutil.copytree(src, dst, symlinks=True)
    open(os.path.join(dst, MARK), "w").write("base\n")

    # oomox highlight blue -> Catppuccin Blue
    rx = hex_re(OOMOX_HIGHLIGHT)
    n = 0
    for dp, dn, fn in os.walk(dst):
        for name in fn:
            p = os.path.join(dp, name)
            if os.path.islink(p) or not name.endswith(".svg"):
                continue
            b = open(p, "rb").read()
            if rx.search(b):
                open(p, "wb").write(rx.sub(BASE_HIGHLIGHT.encode(), b))
                n += 1
    log(f"highlight {OOMOX_HIGHLIGHT} -> {BASE_HIGHLIGHT} in {n} files")

    # oomox left some one-colour glyphs in its stock grey (e.g. emblem-music,
    # used by System Settings > System Sounds). Recolour files whose ONLY colour
    # is that grey to the accent; multi-colour icons are left alone.
    grey = re.compile(rb"#5c616c", re.I)
    anyhex = re.compile(rb"#[0-9a-fA-F]{6}\b")
    n = 0
    for dp, dn, fn in os.walk(dst):
        for name in fn:
            p = os.path.join(dp, name)
            if os.path.islink(p) or not name.endswith(".svg"):
                continue
            b = open(p, "rb").read()
            cols = {c.lower() for c in anyhex.findall(b)}
            if cols == {b"#5c616c"}:
                open(p, "wb").write(grey.sub(UPSTREAM_ACCENT.encode(), b))
                n += 1
    log(f"stock grey -> accent in {n} one-colour files")

    rep = {"added": [], "skipped": []}
    # app icons
    for name, a in glyphs.APP.items():
        if a.get("override"):
            for rel in (f"apps/16/{name}.svg", f"apps/64/{name}.svg", f"apps/symbolic/{name}-symbolic.svg"):
                p = os.path.join(dst, rel)
                if os.path.islink(p):
                    os.remove(p)
        if a.get("replace64") and os.path.lexists(os.path.join(dst, f"apps/64/{name}.svg")):
            os.remove(os.path.join(dst, f"apps/64/{name}.svg"))
        put(dst, f"apps/16/{name}.svg", svg_colorscheme(a["glyph"]), rep)
        put(dst, f"apps/64/{name}.svg", svg_squircle(a["glyph"], TILE_BG, UPSTREAM_ACCENT), rep)
        if a["symbolic"]:
            put(dst, f"apps/symbolic/{name}-symbolic.svg", svg_symbolic(a["glyph"]), rep)
        for t in a["tray"]:
            put(dst, f"panel/16/{t}.svg", svg_colorscheme(a["glyph"], 16), rep)
            put(dst, f"panel/22/{t}.svg", svg_colorscheme(a["glyph"], 22), rep)
            put(dst, f"panel/24/{t}.svg", svg_colorscheme(a["glyph"], 24), rep)
    # standard symbolic icons
    for name, (ctx, g) in glyphs.SYM.items():
        put(dst, f"{ctx}/{name}.svg", svg_symbolic(g), rep)
    build_battery(dst, rep)
    for name, g in glyphs.DEVICE_TILES.items():
        p = os.path.join(dst, f"devices/64/{name}.svg")
        if os.path.lexists(p):
            os.remove(p)
        put(dst, f"devices/64/{name}.svg",
            svg_squircle(g, TILE_BG, UPSTREAM_ACCENT), rep)
    # upstream action icons replaced on purpose (only where they already exist)
    for name, g in glyphs.REPLACE_ACTIONS.items():
        for s in real_size_dirs(dst, "actions"):
            p = os.path.join(dst, f"actions/{s}/{name}.svg")
            if os.path.lexists(p) and s <= 24:
                os.remove(p)
                put(dst, f"actions/{s}/{name}.svg", svg_colorscheme(g, s), rep)
        p = os.path.join(dst, f"actions/symbolic/{name}-symbolic.svg")
        if os.path.islink(p):
            os.remove(p)
        put(dst, f"actions/symbolic/{name}-symbolic.svg", svg_symbolic(g), rep)
    # action names upstream lacks (KDE apps fell back to Papirus/breeze)
    for name, g in glyphs.NEW_ACTIONS.items():
        for sz in (16, 22, 24):
            put(dst, f"actions/{sz}/{name}.svg", svg_colorscheme(g, sz), rep)
        put(dst, f"actions/symbolic/{name}-symbolic.svg", svg_symbolic(g), rep)
    # emblems in the theme's own disc style
    for name, g in glyphs.EMBLEM_STYLE.items():
        for s in real_size_dirs(dst, "emblems"):
            put(dst, f"emblems/{s}/{name}.svg", svg_emblem(g, s), rep)

    # aliases
    al = {"added": 0, "missing": []}
    for line in open(os.path.join(ROOT, "src", "aliases.tsv"), encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        alias, target = line.split("\t")
        if "/" in alias:
            # explicit path form: [!]dir/name.svg <TAB> relative-link-target
            # "!" may replace an existing upstream *symlink*; "!!" also replaces a
            # real upstream file (used for deliberate restyles)
            force = alias.startswith("!")
            force_file = alias.startswith("!!")
            rel = alias.lstrip("!")
            p = os.path.join(dst, rel)
            if not os.path.exists(os.path.join(os.path.dirname(p), target)):
                al["missing"].append(f"{rel} -> {target}")
            elif os.path.lexists(p) and not force_file and not (force and os.path.islink(p)):
                pass
            else:
                if os.path.lexists(p):
                    os.remove(p)
                os.symlink(target, p)
                al["added"] += 1
            continue
        hit = False
        for dp, dn, fn in os.walk(dst):
            if os.path.islink(dp):
                continue
            for a_name, t_name in ((alias, target), (alias + "-symbolic", target + "-symbolic")):
                if t_name + ".svg" in fn and not os.path.lexists(os.path.join(dp, a_name + ".svg")):
                    os.symlink(t_name + ".svg", os.path.join(dp, a_name + ".svg"))
                    al["added"] += 1
                    hit = True
                elif t_name + ".svg" in fn:
                    hit = True
        if not hit:
            al["missing"].append(f"{alias} -> {target}")

    build_app_tiles(dst, rep)
    build_device_tiles(dst, rep)
    build_folder_colours(dst, rep)
    build_mime_pages(dst, rep)
    drop_app_shadows(dst)
    desktop_folder(dst)
    build_app_icons(dst, "mocha", rep)
    build_system_icons(dst, "mocha")
    build_tray_icons(dst, "mocha")
    normalise_sizes(dst)
    pin_classes(dst)
    follow_text(dst, PALETTES["mocha"])
    apps_22(dst)
    qt_safe(dst)

    # index.theme
    head, secs = read_index(os.path.join(dst, "index.theme"))
    main = next(s for s in secs if s[0] == "Icon Theme")[1]
    set_key(main, "Name", f"{DISPLAY} Base")
    set_key(main, "Comment", f"Shared icons for the {DISPLAY} accents (not meant to be picked directly)")
    set_key(main, "Inherits", "Papirus-Dark,breeze-dark,hicolor")
    set_key(main, "Hidden", "true")
    # Upstream says FollowsColorScheme=true, which makes Plasma repaint every
    # icon using class="ColorScheme-Text" in the panel/window text colour (white),
    # so the accent only showed on icons with a hard-coded fill. Keep the accent.
    set_key(main, "FollowsColorScheme", "false")
    # upstream lists some intl/* folders that do not exist; drop them
    dirs = [d for d in get_key(main, "Directories").split(",") if os.path.isdir(os.path.join(dst, d))]
    if "mimetypes/symbolic" not in dirs and os.path.isdir(os.path.join(dst, "mimetypes/symbolic")):
        dirs.append("mimetypes/symbolic")
        secs.append(["mimetypes/symbolic", ["Context=MimeTypes", "Size=16", "MinSize=16",
                                            "MaxSize=512", "Type=Scalable"]])
    set_key(main, "Directories", ",".join(dirs))
    # HiDPI tray fix: let the 24px mono panel icons serve 24..47px requests so the
    # grey full-colour status/48 icons (MinSize 48) stop winning at 1.5x scale.
    for name, lines in secs:
        if name in ("panel/24", "panel/24@2x"):
            set_key(lines, "Type", "Scalable")
            set_key(lines, "MinSize", "24")
            set_key(lines, "MaxSize", "47")
    write_index(os.path.join(dst, "index.theme"), head, secs)

    log(f"extra icons added: {len(rep['added'])}  (skipped, already existed: {len(rep['skipped'])})")
    for s in rep["skipped"]:
        log("   exists:", s)
    log(f"alias links added: {al['added']}")
    for m in al["missing"]:
        log("   alias target not found:", m)


# -------------------------------------------------------------- variants

# ------------------------------------------------- selection-aware glyphs
# KDE only recolours icons of a theme with FollowsColorScheme=true, and only
# elements with a ColorScheme-* class inside a <style id="current-color-scheme">
# file. Measured with KIconLoader: ColorScheme-Highlight -> the colour scheme's
# selection colour normally and its selected-text colour (dark) on a selected
# row; ColorScheme-Text -> the text colour (the old "everything white" bug).
# So: Base pins every class (renamed, no recolouring at all), and variants turn
# icons whose ONLY colour is the accent into live ColorScheme-Highlight glyphs.
# Off by default: with it on, glyphs take the colour scheme's *selection* colour
# (so a selection colour that differs from the accent would recolour every icon),
# and Kirigami lists ignore it anyway. Fixed accent colours + a selection colour
# that differs from the accent (see README) works everywhere instead.
FOLLOW_SCHEME = False
PIN = (b"ColorScheme-", b"CS-fixed-", b'id="current-color-scheme"', b'id="cs-fixed"')
TAG_RE = re.compile(r"<(?!/|\?|!|style\b|svg\b|defs\b|stop\b)([A-Za-z][\w:.-]*)\b[^>]*>")
CLASS_RE = re.compile(r"(ColorScheme|CS-fixed)-[A-Za-z]+")


def pin_classes(dst):
    n = 0
    for dp, dn, fn in os.walk(dst):
        for name in fn:
            p = os.path.join(dp, name)
            if os.path.islink(p) or not name.endswith(".svg"):
                continue
            b = open(p, "rb").read()
            if PIN[0] in b or PIN[2] in b:
                open(p, "wb").write(b.replace(PIN[0], PIN[1]).replace(PIN[2], PIN[3]))
                n += 1
    log(f"pinned colour-scheme classes in {n} files")


def follow_scheme(b, acc):
    """bytes of a recoloured accent file -> live ColorScheme-Highlight version,
    or None when it is not a plain one-colour accent glyph (left pinned)."""
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError:
        return None
    low = acc.lower()
    # oomox style blocks define every ColorScheme class; drop rules no element uses
    used = set(re.findall(r'class="[^"]*?((?:ColorScheme|CS-fixed)-[A-Za-z]+)', s))
    used |= {c for cl in re.findall(r'class="([^"]*)"', s) for c in cl.split()}
    s = re.sub(r"\.((?:ColorScheme|CS-fixed)-[A-Za-z]+)\s*\{[^}]*\}",
               lambda m: m.group(0) if m.group(1) in used else "", s)
    # oomox 16px glyphs carry a palette of unused gradients; drop unreferenced ones
    refs = set(re.findall(r"url\(\s*#([^)\s]+)\s*\)", s)) | set(re.findall(r'href="#([^"]+)"', s))
    s = re.sub(r'<(linearGradient|radialGradient)\b[^>]*\bid="([^"]+)"[^>]*?(?:/>|>.*?</\1>)',
               lambda m: m.group(0) if m.group(2) in refs else "", s, flags=re.S)
    cols = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", s)}
    if cols != {low} or "<image" in s or "<svg:" in s or "stop-color" in s or re.search(r"#[0-9a-fA-F]{3}\b", s):
        return None
    s = CLASS_RE.sub("ColorScheme-Highlight", s).replace('id="cs-fixed"', 'id="current-color-scheme"')
    acc_rx = re.escape(low)

    def fix(m):
        t = m.group(0)
        if not re.search(acc_rx, t, re.I):
            return t
        t = re.sub(r"(fill|stroke)\s*:\s*" + acc_rx, r"\1:currentColor", t, flags=re.I)
        t = re.sub(r'(fill|stroke)\s*=\s*"' + acc_rx + '"', r'\1="currentColor"', t, flags=re.I)
        t = re.sub(r"(?<![-\w])color\s*:\s*" + acc_rx + r"\s*;?", "", t, flags=re.I)
        t = re.sub(r'(?<![-\w])color\s*=\s*"' + acc_rx + '"', "", t, flags=re.I)
        if "class=" in t:
            if "ColorScheme-Highlight" not in t:
                t = re.sub(r'class="', 'class="ColorScheme-Highlight ', t, count=1)
        else:
            t = re.sub(r"^<([A-Za-z][\w:.-]*)", r'<\1 class="ColorScheme-Highlight"', t)
        return t
    s = TAG_RE.sub(fix, s)
    rule = f".ColorScheme-Highlight {{ color:{low}; }}"
    if 'id="current-color-scheme"' in s:
        if ".ColorScheme-Highlight" not in s.split('id="current-color-scheme"', 1)[1].split("</style>", 1)[0]:
            s = re.sub(r'(<style[^>]*id="current-color-scheme"[^>]*>)', r"\1" + rule + " ", s, count=1)
    else:
        s = re.sub(r"(<svg\b[^>]*>)", r'\1<defs><style id="current-color-scheme" type="text/css">'
                   + rule + "</style></defs>", s, count=1)
    # every remaining accent must be a ColorScheme-Highlight colour definition
    rest = re.sub(r"\.ColorScheme-Highlight\s*\{\s*color\s*:\s*" + acc_rx + r"\s*;?\s*\}", "", s, flags=re.I)
    if re.search(acc_rx, rest, re.I) or 'id="current-color-scheme"' not in s:
        return None
    return s.encode("utf-8")

def build_flavour_base(flavour):
    """Cocoa-<Flavour>-Base: Mocha Base with every Catppuccin palette colour swapped
    for the flavour's. Files without palette colours link into Cocoa-Base. The
    upstream accent and the Base highlight are kept as markers for build_variant."""
    src = os.path.join(OUT, BASE)
    if not os.path.isdir(src):
        sys.exit("build the base first: ./build.py base")
    pal_from, pal_to = PALETTES["mocha"], PALETTES[flavour]
    keep = {UPSTREAM_ACCENT.lower(), BASE_HIGHLIGHT.lower()}
    swap = {pal_from[k].lower(): pal_to[k] for k in pal_from if pal_from[k].lower() not in keep}
    # one-step nudges used for fixed Mauve/Blue (folder colours, file types)
    swap[nudge(MOCHA["mauve"]).lower()] = pal_to["mauve"]
    swap[nudge(MOCHA["blue"]).lower()] = pal_to["blue"]
    top, bottom = TILE_FLAVOUR[flavour]
    swap[TILE_BG[0].lower()], swap[TILE_BG[1].lower()] = pal_to[top], pal_to[bottom]
    find = hex_re(*swap, *keep)
    sub_rx = hex_re(*swap)
    fswap = dict(swap)
    if flavour in FOLDER_BODY:
        fswap[pal_from["base"].lower()] = pal_to[FOLDER_BODY[flavour]]
    dst = os.path.join(OUT, theme_name("Base", flavour))
    safe_rmtree(dst)
    os.makedirs(dst)
    open(os.path.join(dst, MARK), "w").write(f"flavour base {flavour}\n")
    n_rec = n_ref = n_lnk = 0
    for dp, dn, fn in os.walk(src):
        rd = os.path.relpath(dp, src)
        od = os.path.normpath(os.path.join(dst, rd))
        os.makedirs(od, exist_ok=True)
        for name in dn + fn:
            p, out = os.path.join(dp, name), os.path.join(od, name)
            if name == MARK or (rd == "." and name == "index.theme"):
                continue
            if os.path.islink(p):
                os.symlink(os.readlink(p), out)
                n_lnk += 1
            elif os.path.isdir(p):
                continue
            else:
                b = open(p, "rb").read() if name.endswith(".svg") else b""
                if b and find.search(b):
                    sw = fswap if rd.split(os.sep)[0] == "places" else swap
                    open(out, "wb").write(sub_rx.sub(lambda m: sw[m.group(0).decode().lower()].encode(), b))
                    n_rec += 1
                else:
                    os.symlink(os.path.relpath(p, od), out)
                    n_ref += 1
        dn[:] = [d for d in dn if not os.path.islink(os.path.join(dp, d))]
    build_app_icons(dst, flavour)
    build_system_icons(dst, flavour)
    build_tray_icons(dst, flavour)
    follow_text(dst, PALETTES[flavour])
    head, secs = read_index(os.path.join(src, "index.theme"))
    main = next(x for x in secs if x[0] == "Icon Theme")[1]
    set_key(main, "Name", f"{DISPLAY} {FLAVOUR_TITLES[flavour]} Base")
    write_index(os.path.join(dst, "index.theme"), head, secs)
    log(f"{theme_name('Base', flavour)}: {n_rec} recoloured to {FLAVOUR_TITLES[flavour]}, "
        f"{n_ref} shared from {BASE}, {n_lnk} links")


def build_variant(accent, flavour="mocha"):
    base = os.path.join(OUT, theme_name("Base", flavour))
    if not os.path.isdir(base):
        sys.exit("build the base first: ./build.py base")
    acc = PALETTES[flavour][accent]
    hl = highlight_for(accent, flavour)
    title = accent.capitalize()
    dst = os.path.join(OUT, theme_name(title, flavour))
    safe_rmtree(dst)
    os.makedirs(dst)
    open(os.path.join(dst, MARK), "w").write(f"variant {accent} {acc}\n")

    swap = {UPSTREAM_ACCENT.lower(): acc, BASE_HIGHLIGHT.lower(): hl}
    want = [UPSTREAM_ACCENT] + ([BASE_HIGHLIGHT] if hl.lower() != BASE_HIGHLIGHT.lower() else [])
    find = hex_re(*want)
    sub_rx = hex_re(*swap)

    # The variant is a complete tree with the same layout as Base, so icon lookup
    # behaves exactly like the upstream theme (a thin overlay would make GTK/KDE
    # pick a small mono accent glyph over Base's full-colour large icon).
    #   accent-coloured file -> real recoloured copy
    #   any other file       -> relative link into ../Cocoa-Base
    #   symlinks (aliases, dir links like 22 -> 16) -> copied verbatim
    n_acc = n_ref = n_lnk = n_live = 0
    for dp, dn, fn in os.walk(base):
        rd = os.path.relpath(dp, base)
        od = os.path.normpath(os.path.join(dst, rd))
        os.makedirs(od, exist_ok=True)
        for name in dn + fn:
            p = os.path.join(dp, name)
            out = os.path.join(od, name)
            if name == MARK or (rd == "." and name == "index.theme"):
                continue
            if os.path.islink(p):
                os.symlink(os.readlink(p), out)
                n_lnk += 1
            elif os.path.isdir(p):
                continue
            else:
                b = open(p, "rb").read() if name.endswith(".svg") else b""
                if b and find.search(b):
                    rb = sub_rx.sub(lambda m: swap[m.group(0).decode().lower()].encode(), b)
                    live = follow_scheme(rb, acc) if FOLLOW_SCHEME else None
                    if live is not None:
                        rb = live
                        n_live += 1
                    open(out, "wb").write(rb)
                    n_acc += 1
                else:
                    os.symlink(os.path.relpath(p, od), out)
                    n_ref += 1
        dn[:] = [d for d in dn if not os.path.islink(os.path.join(dp, d))]

    head, secs = read_index(os.path.join(base, "index.theme"))
    main = next(s for s in secs if s[0] == "Icon Theme")[1]
    fl = FLAVOUR_TITLES[flavour]
    set_key(main, "Name", f"{DISPLAY} {title}" if flavour == "mocha" else f"{DISPLAY} {fl} {title}")
    needs = BASE if flavour == "mocha" else f"{theme_name('Base', flavour)} and {BASE}"
    set_key(main, "Comment", f"Catppuccin {fl} icons with the {title} accent ({acc}); needs {needs} next to it")
    set_key(main, "Inherits", "Papirus-Dark,breeze-dark,hicolor")
    main[:] = [l for l in main if not l.startswith("Hidden=")]
    # true so Plasma restyles the panel/tray glyphs (follow_text); every other
    # icon is pinned (pin_classes) and carries no colour-scheme style sheet
    set_key(main, "FollowsColorScheme", "true")
    write_index(os.path.join(dst, "index.theme"), head, secs)
    log(f"{theme_name(title, flavour)}: accent {acc}, highlight {hl}: {n_acc} recoloured, "
        f"{n_ref} shared from Base, {n_lnk} aliases/dir links, {n_live} selection-aware")


def xcursor(images):
    """Xcursor file from [(nominal size, xhot, yhot, delay ms, PIL RGBA image)]."""
    import struct
    from PIL import Image
    chunks = []
    for size, xh, yh, delay, im in images:
        r, g, b_, a_ = im.convert("RGBa").split()           # premultiplied alpha
        px = Image.merge("RGBA", (b_, g, r, a_)).tobytes()   # little-endian ARGB
        chunks.append((size, struct.pack("<9I", 36, 0xFFFD0002, size, 1, im.width, im.height, xh, yh, delay) + px))
    head = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(chunks))
    pos = 16 + 12 * len(chunks)
    toc, body = b"", b""
    for size, c in chunks:
        toc += struct.pack("<III", 0xFFFD0002, size, pos + len(body))
        body += c
    return head + toc + body


CURSOR_SRC = os.path.join(ROOT, "upstream", "catppuccin-cursors")
CURSOR_SIZES = [24, 30, 32, 36, 37, 42, 48, 54, 60, 72, 96]   # nominal; 37 = 24 at 1.55 scale


def build_cursors(accent, flavour="mocha"):
    """Cocoa-<Accent>-Cursors: the Catppuccin cursors (upstream/catppuccin-cursors,
    GPL-2.0) recoloured to this accent and flavour, as SVG cursors (Plasma 6) and
    Xcursor files. Mauve -> accent, Mocha Base (outline) -> the flavour's Base."""
    import io, json, subprocess
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    pal = PALETTES[flavour]
    swap = {"#cba6f7": pal[accent], "#1e1e2e": pal["base"]}
    rx = re.compile("|".join(swap), re.I)
    recolour = lambda t: rx.sub(lambda m: swap[m.group(0).lower()], t)
    title = accent.capitalize()
    name = theme_name(title, flavour) + "-Cursors"
    dst = os.path.join(OUT, name)
    safe_rmtree(dst)
    os.makedirs(os.path.join(dst, "cursors"))
    open(os.path.join(dst, MARK), "w").write(f"cursors {accent} {flavour}\n")
    src = os.path.join(CURSOR_SRC, "cursors_scalable")
    sdst = os.path.join(dst, "cursors_scalable")
    os.makedirs(sdst)

    # SVG cursors, recoloured; alias links copied as they are
    real, links = [], []
    for n in sorted(os.listdir(src)):
        p = os.path.join(src, n)
        if os.path.islink(p):
            os.symlink(os.readlink(p), os.path.join(sdst, n))
            links.append((n, os.readlink(p)))
            continue
        os.makedirs(os.path.join(sdst, n))
        for f in os.listdir(p):
            t = open(os.path.join(p, f), encoding="utf-8").read()
            open(os.path.join(sdst, n, f), "w", encoding="utf-8").write(recolour(t) if f.endswith(".svg") else t)
        real.append(n)

    # Xcursor files rendered from the same SVGs: image = nominal * 4/3 (the SVGs
    # are 32 units for nominal 24), hotspots are in SVG units
    jobs = []
    for n in real:
        meta = json.load(open(os.path.join(sdst, n, "metadata.json")))
        for fr in meta:
            for size in CURSOR_SIZES:
                jobs.append((n, fr, size))

    def render(job):
        n, fr, size = job
        px = round(size * 4 / 3)
        png = subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), os.path.join(sdst, n, fr["filename"])],
                             capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(png)).convert("RGBA")

    with ThreadPoolExecutor(os.cpu_count() or 4) as ex:
        ims = list(ex.map(render, jobs))
    by = {}
    for (n, fr, size), im in zip(jobs, ims):
        k = im.width / 32
        hot = lambda v: min(im.width - 1, int(v * k))   # truncate, like upstream's own build
        by.setdefault(n, []).append((size, hot(fr["hotspot_x"]), hot(fr["hotspot_y"]), int(fr.get("delay", 0)), im))
    for n, images in by.items():
        open(os.path.join(dst, "cursors", n), "wb").write(xcursor(images))
    for n, target in links:
        os.symlink(target, os.path.join(dst, "cursors", n))
    for line in open(os.path.join(CURSOR_SRC, "xcursor-links.tsv"), encoding="utf-8"):
        n, target = line.rstrip("\n").split("\t")
        if not os.path.lexists(os.path.join(dst, "cursors", n)):
            os.symlink(target, os.path.join(dst, "cursors", n))
    for f in ("LICENSE", "AUTHORS"):
        shutil.copy(os.path.join(CURSOR_SRC, f), dst)
    fl = FLAVOUR_TITLES[flavour]
    disp = f"{DISPLAY} {title} Cursors" if flavour == "mocha" else f"{DISPLAY} {fl} {title} Cursors"
    open(os.path.join(dst, "index.theme"), "w").write(
        f"[Icon Theme]\nName={disp}\nComment=Catppuccin cursors (based on Volantes Cursors, GPL-2.0) in "
        f"{fl} {title} ({pal[accent]})\nInherits=breeze_cursors\n")
    n_links = len(os.listdir(os.path.join(dst, "cursors"))) - len(by)
    log(f"{name}: {len(by)} cursors x {len(CURSOR_SIZES)} sizes, {n_links} name links")


def build_decoration(flavour="mocha"):
    """Cocoa(-<Flavour>)-Decoration: the Aurorae window decoration (src/decoration.py),
    one per flavour; it uses no accent colour."""
    import decoration
    pal = PALETTES[flavour]
    name = theme_name("Decoration", flavour)
    dst = os.path.join(OUT, name)
    safe_rmtree(dst)
    os.makedirs(dst)
    open(os.path.join(dst, MARK), "w").write(f"decoration {flavour}\n")
    fl = FLAVOUR_TITLES[flavour]
    disp = DISPLAY if flavour == "mocha" else f"{DISPLAY} {fl}"
    for fn, text in decoration.files(pal, name, disp, f"Minimal Catppuccin {fl} window decoration").items():
        open(os.path.join(dst, fn), "w").write(text)
    log(f"{name}: Aurorae decoration")


def scheme_for(accent, flavour="mocha"):
    """(name, path, selection hex) of the matching extras/color-schemes file."""
    name = f"{DISPLAY}{FLAVOUR_DIRS[flavour]}{accent.capitalize()}"
    path = os.path.join(ROOT, "extras", "color-schemes", name + ".colors")
    sel = re.search(r"\[Colors:Selection\][^\[]*?BackgroundNormal=(\d+), (\d+), (\d+)", open(path).read())
    return name, path, "#%02x%02x%02x" % tuple(int(v) for v in sel.groups())


def build_plasma_style(accent, flavour="mocha"):
    """Cocoa(-<Flavour>)-<Accent>-Plasma: the Plasma Style (src/plasmastyle.py), with the
    matching colour scheme from extras/color-schemes as its `colors` file."""
    import gzip, plasmastyle
    pal = PALETTES[flavour]
    name = theme_name(f"{accent.capitalize()}-Plasma", flavour)
    dst = os.path.join(OUT, name)
    safe_rmtree(dst)
    os.makedirs(dst)
    open(os.path.join(dst, MARK), "w").write(f"plasma-style {flavour} {accent}\n")
    fl = FLAVOUR_TITLES[flavour]
    disp = f"{DISPLAY} {accent.capitalize()}" if flavour == "mocha" else f"{DISPLAY} {fl} {accent.capitalize()}"
    light = flavour == "latte"
    _, scheme, selection = scheme_for(accent, flavour)
    for rel, text in plasmastyle.files(pal, accent, light, selection).items():
        p = os.path.join(dst, rel + "z")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with gzip.GzipFile(p, "wb", mtime=0) as f:
            f.write(text.encode())
    # the same solid frames serve the translucent / opaque / solid lookups too,
    # so Plasma never reaches for Breeze's see-through versions
    for sub in ("translucent", "opaque", "solid"):
        for rel in ("dialogs/background", "widgets/panel-background", "widgets/tooltip", "widgets/background"):
            p = os.path.join(dst, sub, rel + ".svgz")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            os.symlink(os.path.relpath(os.path.join(dst, rel + ".svgz"), os.path.dirname(p)), p)
    shutil.copy(scheme, os.path.join(dst, "colors"))
    open(os.path.join(dst, "metadata.json"), "w").write(
        plasmastyle.metadata(name, disp, f"Catppuccin {fl} Plasma Style, {accent.capitalize()} accent", "1.0"))
    open(os.path.join(dst, "plasmarc"), "w").write("[AdaptiveTransparency]\nenabled=false\n")
    log(f"{name}: Plasma Style")


def build_global_theme(accent, flavour="mocha"):
    """Cocoa(-<Flavour>)-<Accent>-Global: the Global Theme (src/globaltheme.py) that sets
    the colour scheme, Plasma Style, decoration, icons, cursors and splash, plus the Cocoa panel."""
    import subprocess, globaltheme
    pal = PALETTES[flavour]
    A = accent.capitalize()
    name = theme_name(f"{A}-Global", flavour)
    dst = os.path.join(OUT, name)
    safe_rmtree(dst)
    os.makedirs(os.path.join(dst, "contents", "layouts"))
    os.makedirs(os.path.join(dst, "contents", "previews"))
    open(os.path.join(dst, MARK), "w").write(f"global-theme {flavour} {accent}\n")
    fl = FLAVOUR_TITLES[flavour]
    disp = f"{DISPLAY} {A}" if flavour == "mocha" else f"{DISPLAY} {fl} {A}"
    scheme, _, selection = scheme_for(accent, flavour)
    parts = dict(scheme=scheme, icons=theme_name(A, flavour), plasma=theme_name(f"{A}-Plasma", flavour),
                 cursors=theme_name(f"{A}-Cursors", flavour), decoration=theme_name("Decoration", flavour), splash=name)
    c = os.path.join(dst, "contents")
    os.makedirs(os.path.join(c, "splash", "images"))
    open(os.path.join(c, "splash", "Splash.qml"), "w").write(
        globaltheme.splash_qml(pal["base"], pal["surface0"], pal[accent]))
    open(os.path.join(c, "defaults"), "w").write(globaltheme.defaults(parts))
    open(os.path.join(c, "layouts", "org.kde.plasma.desktop-layout.js"), "w").write(globaltheme.LAYOUT)
    open(os.path.join(dst, "metadata.json"), "w").write(
        globaltheme.metadata(name, disp, f"Catppuccin {fl} with the {A} accent: colours, Plasma Style, "
                             "window decoration, icons and cursors"))
    svg = globaltheme.preview_svg(pal, accent, selection, flavour == "latte").encode()
    for fn, w in (("fullscreenpreview", 1920), ("preview", 600)):
        png = subprocess.run(["rsvg-convert", "-w", str(w), "-f", "png"], input=svg, capture_output=True, check=True).stdout
        out = os.path.join(c, "previews", fn + (".jpg" if fn == "fullscreenpreview" else ".png"))
        if out.endswith(".jpg"):
            try:
                import io
                from PIL import Image
                Image.open(io.BytesIO(png)).convert("RGB").save(out, quality=90)
                continue
            except ImportError:
                pass            # Qt reads the format from the content, so PNG bytes still load
        open(out, "wb").write(png)
    log(f"{name}: Global Theme")


def build_gtk(accent, flavour="mocha"):
    """Cocoa(-<Flavour>)-<Accent>-GTK: the GTK 3 theme and the libadwaita colours (src/gtk.py)."""
    import gtk
    pal = PALETTES[flavour]
    A = accent.capitalize()
    name = theme_name(f"{A}-GTK", flavour)
    dst = os.path.join(OUT, name)
    safe_rmtree(dst)
    for d in ("gtk-3.0", "gtk-4.0"):
        os.makedirs(os.path.join(dst, d))
    open(os.path.join(dst, MARK), "w").write(f"gtk {flavour} {accent}\n")
    _, _, selection = scheme_for(accent, flavour)
    dark = flavour != "latte"
    fl = FLAVOUR_TITLES[flavour]
    disp = f"{DISPLAY} {A}" if flavour == "mocha" else f"{DISPLAY} {fl} {A}"
    css = gtk.gtk3_css(pal, accent, selection, dark)
    for fn in ("gtk.css", "gtk-dark.css"):
        open(os.path.join(dst, "gtk-3.0", fn), "w").write(css)
    open(os.path.join(dst, "gtk-4.0", "libadwaita.css"), "w").write(gtk.libadwaita_css(pal, accent, selection, dark))
    open(os.path.join(dst, "index.theme"), "w").write(
        gtk.index_theme(name, disp, f"Catppuccin {fl} with the {A} accent, for GTK apps"))
    log(f"{name}: GTK theme")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["base", "variants", "all"])
    ap.add_argument("--source", help="upstream theme folder (default: the vendored upstream/ snapshot)")
    ap.add_argument("--accents", default=",".join(DEFAULT_ACCENTS),
                    help=f"comma list or 'all' (choices: {', '.join(MOCHA)})")
    ap.add_argument("--flavours", default="mocha",
                    help=f"comma list or 'all' (choices: {', '.join(PALETTES)}; default mocha)")
    ap.add_argument("--no-cursors", action="store_true", help="skip the cursor themes")
    ap.add_argument("--no-decoration", action="store_true", help="skip the window decorations")
    ap.add_argument("--no-plasma", action="store_true", help="skip the Plasma Styles")
    ap.add_argument("--no-global", action="store_true", help="skip the Global Themes")
    ap.add_argument("--no-gtk", action="store_true", help="skip the GTK themes")
    a = ap.parse_args()
    accents = list(MOCHA) if a.accents == "all" else [x.strip().lower() for x in a.accents.split(",")]
    flavours = list(PALETTES) if a.flavours == "all" else [x.strip().lower() for x in a.flavours.split(",")]
    for x in accents:
        if x not in MOCHA:
            ap.error(f"unknown accent {x}")
    for x in flavours:
        if x not in PALETTES:
            ap.error(f"unknown flavour {x}")
    if a.step in ("base", "all"):
        os.makedirs(OUT, exist_ok=True)
        build_base(a.source or unpack_upstream())
    if a.step in ("variants", "all"):
        for fl in flavours:
            if fl != "mocha":
                build_flavour_base(fl)
            if not a.no_decoration:
                build_decoration(fl)
            for x in accents:
                build_variant(x, fl)
                if not a.no_cursors:
                    build_cursors(x, fl)
                if not a.no_plasma:
                    build_plasma_style(x, fl)
                if not a.no_global:
                    build_global_theme(x, fl)
                if not a.no_gtk:
                    build_gtk(x, fl)


if __name__ == "__main__":
    main()
