"""Cocoa app icons: each app is drawn on its own original icon.

Rules: keep the original's silhouette (circle, square, shield, bubble, or no plate
at all when the original has none); keep what makes it recognisable; map its
brand hue to the nearest Catppuccin colour; flat fills, two or three colours, one
64-unit grid; marks dark on pastel shapes. Dark plates (terminals, Zen, Zed, ...)
stay dark in Latte, paper (envelopes, pages) stays light in every flavour.

Logos come from Simple Icons (upstream/simple-icons, CC0) where it has the exact
mark; the rest are drawn here after the original.

icons(pal, night) -> {key: svg}; NAMES maps each key to the icon names it serves.
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SI = os.path.join(ROOT, "upstream", "simple-icons")

# key -> icon names (first is the main one; .desktop files ask for these)
NAMES = {
    "kitty": ["kitty"],
    "org.kde.dolphin": ["org.kde.dolphin", "system-file-manager"],
    "systemsettings": ["preferences-system", "systemsettings"],
    "org.mozilla.Thunderbird": ["org.mozilla.Thunderbird", "thunderbird"],
    "helium-browser": ["helium-browser", "helium"],
    "zen-browser": ["zen-browser", "zen", "app.zen_browser.zen"],
    "org.kde.konsole": ["utilities-terminal", "org.kde.konsole", "konsole"],
    "org.telegram.desktop": ["org.telegram.desktop", "telegram", "telegram-desktop"],
    "viber": ["viber", "Viber"],
    "com.github.wwmm.easyeffects": ["com.github.wwmm.easyeffects", "easyeffects"],
    "rocks.koreader.KOReader": ["rocks.koreader.KOReader", "koreader"],
    "cider": ["cider", "sh.cider.Cider"],
    "spotify-client": ["spotify-client", "spotify", "com.spotify.Client"],
    "zed": ["zed", "dev.zed.Zed"],
    "bitwarden": ["bitwarden", "com.bitwarden.desktop"],
    "steam": ["steam", "com.valvesoftware.Steam"],
    "com.heroicgameslauncher.hgl": ["com.heroicgameslauncher.hgl", "heroic"],
    "kate": ["kate", "org.kde.kate"],
    "okular": ["okular", "org.kde.okular"],
    "gwenview": ["gwenview", "org.kde.gwenview"],
    "spectacle": ["spectacle", "org.kde.spectacle"],
    "ark": ["ark", "org.kde.ark", "utilities-file-archiver"],
    "kcalc": ["accessories-calculator", "org.kde.kcalc", "kcalc"],
    "discover": ["plasmadiscover", "org.kde.discover"],
    "systemmonitor": ["utilities-system-monitor", "org.kde.plasma-systemmonitor"],
    "elisa": ["elisa", "org.kde.elisa"],
    "kwrite": ["kwrite", "org.kde.kwrite", "accessories-text-editor"],
}


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def stroke(c, w, extra=""):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}'


def si(name):
    """path data of a Simple Icons mark (24-unit grid)."""
    return re.search(r' d="([^"]+)"', open(os.path.join(SI, f"{name}.svg"), encoding="utf-8").read()).group(1)


def mark(name, fill, size=52, extra=""):
    """a Simple Icons mark centred on the 64 grid at `size` units."""
    k = size / 24; o = (64 - size) / 2
    return f'<path d="{si(name)}" fill="{fill}" transform="translate({o:g} {o:g}) scale({k:.4f})" {extra}/>'


def icons(c, night):
    """c: the flavour palette; night: the Mocha palette (dark plates in Latte)."""
    deep = lambda k, t=.32: mix(c[k], c["crust"], t)
    light = int(c["base"][1:3], 16) > 0x80
    N = night if light else c                    # night tones: dark plates stay dark in Latte
    paper = c["base"] if light else c["text"]    # envelopes, pages: always light
    ink = lambda t: mix(paper, N["crust"], t)    # marks on paper
    # a page on the light desktop would vanish: give it a hairline edge in Latte
    edge = f' stroke="{c["surface2"]}" stroke-width="1"' if light else ""
    I = {}
    # kitty: the cat peeking over a terminal, no plate
    I["kitty"] = (
        f'<path d="M15,26L13.5,7.5L26,14.5Q32,13 38,14.5L50.5,7.5L49,26Z" fill="{c["peach"]}"/>'
        f'<path d="M17.5,13L22.5,16 18.5,20Z M46.5,13L41.5,16 45.5,20Z" fill="{deep("peach", .35)}"/>'
        f'<ellipse cx="25" cy="22" rx="3.4" ry="3.6" fill="{c["yellow"]}"/><ellipse cx="39" cy="22" rx="3.4" ry="3.6" fill="{c["yellow"]}"/>'
        f'<rect x="24.2" y="19.4" width="1.6" height="5.2" rx=".8" fill="{N["crust"]}"/><rect x="38.2" y="19.4" width="1.6" height="5.2" rx=".8" fill="{N["crust"]}"/>'
        f'<rect x="12" y="27" width="40" height="31" rx="7" fill="{N["crust"]}"/>'
        f'<ellipse cx="21" cy="27.5" rx="4.6" ry="2.6" fill="{c["peach"]}"/><ellipse cx="43" cy="27.5" rx="4.6" ry="2.6" fill="{c["peach"]}"/>'
        f'<path d="M20,38.5L26.5,43.5L20,48.5" {stroke(N["text"], 3.2)}/><path d="M31,49H42" {stroke(N["text"], 3.2)}/>')
    # Dolphin: the blue folder with its paper and dolphin, no plate
    I["org.kde.dolphin"] = (
        f'<path d="M6,14Q6,10 10,10H24L29,15H54Q58,15 58,19V50Q58,54 54,54H10Q6,54 6,50Z" fill="{deep("blue", .38)}"/>'
        f'<rect x="11" y="19" width="42" height="14" rx="2" fill="{paper}"/>'
        f'<path d="M6,26Q6,23 9,23H55Q58,23 58,26V50Q58,54 54,54H10Q6,54 6,50Z" fill="{c["blue"]}"/>'
        f'<path d="M17,49Q22,36 37,34Q44,33.5 49,37L52,33.5L51.5,39.5Q53.5,41.5 51,42.5Q46,40 41,41.5Q31,44 24,50Z" fill="{mix(c["blue"], paper, .45)}"/>')
    # System Settings: Breeze's dark square with two sliders
    I["systemsettings"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{N["surface0"]}"/>'
        f'<path d="M16,25H48M16,39H48" {stroke(N["surface2"], 3.4)}/><path d="M16,25H40M16,39H26" {stroke(c["blue"], 3.4)}/>'
        f'<circle cx="40" cy="25" r="4.6" fill="{N["text"]}"/><circle cx="26" cy="39" r="4.6" fill="{N["text"]}"/>')
    # Thunderbird: the bird wrapped round the light envelope (Simple Icons mark)
    I["org.mozilla.Thunderbird"] = (f'<circle cx="32" cy="35" r="13" fill="{paper}"/>' + mark("thunderbird", c["blue"], 54))
    # Helium: the blue square with its asterisk
    I["helium-browser"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="13" fill="{c["blue"]}"/>'
        + "".join(f'<path d="M32,17V47" {stroke(c["base"], 7, f"transform=\'rotate({a} 32 32)\'")}/>' for a in (0, 60, 120)))
    # Zen: the dark square with concentric rings
    I["zen-browser"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="13" fill="{N["crust"]}"/>'
        f'<circle cx="32" cy="32" r="18.5" {stroke(N["rosewater"], 4.2)}/><circle cx="32" cy="32" r="11.5" {stroke(N["rosewater"], 3.4)}/>'
        f'<circle cx="32" cy="32" r="5" {stroke(N["rosewater"], 2.8)}/>')
    # Konsole: Breeze's dark square with the prompt chevron
    I["org.kde.konsole"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{N["surface0"]}"/>'
        f'<path d="M6,30L28,58H46Q58,58 58,46V30Z" fill="{N["mantle"]}" fill-opacity=".45"/>'
        f'<path d="M24,20L36,32L24,44" {stroke(N["text"], 4)}/>')
    # Telegram: the circle with its paper plane
    I["org.telegram.desktop"] = (f'<circle cx="32" cy="32" r="25" fill="{c["base"]}"/>' + mark("telegram", c["sapphire"], 54))
    # Viber: the filled bubble with Viber's handset and waves (the mark's outline ring clipped off)
    bub = "M32,6C48,6 58,12.5 58,29C58,45 48,51 32,51H27L19.5,58.5V49.5C10.5,46.5 6,40 6,29C6,12.5 16,6 32,6Z"
    I["viber"] = (f'<clipPath id="vb"><circle cx="32" cy="28.5" r="17"/></clipPath>'
                  f'<path d="{bub}" fill="{c["mauve"]}"/><g clip-path="url(#vb)">' + mark("viber", c["base"], 56) + '</g>')
    # EasyEffects: the circle with three sliders
    I["com.github.wwmm.easyeffects"] = (
        f'<circle cx="32" cy="32" r="26" fill="{c["sapphire"]}"/>'
        f'<path d="M22,18V46M32,18V46M42,18V46" {stroke(c["base"], 3.2)}/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="4.8" fill="{c["base"]}"/><circle cx="{x}" cy="{y}" r="1.8" fill="{c["sapphire"]}"/>'
                  for x, y in ((22, 37), (32, 25), (42, 39))))
    # KOReader: the teal cover with the K and the rising O
    I["rocks.koreader.KOReader"] = (
        f'<clipPath id="ko"><rect x="10" y="6" width="44" height="52" rx="8"/></clipPath>'
        f'<rect x="10" y="6" width="44" height="52" rx="8" fill="{c["teal"]}"/>'
        f'<g clip-path="url(#ko)"><path d="M19.5,12V33" {stroke(c["base"], 6.5)}/><path d="M44,12L27,23.5L44,34" {stroke(c["base"], 6.5)}/>'
        f'<circle cx="32" cy="58" r="13" {stroke(c["base"], 6.5)}/></g>')
    # Cider: the red square with the ring and play button
    I["cider"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="13" fill="{c["red"]}"/>'
        f'<circle cx="32" cy="32" r="15.5" {stroke(c["base"], 4.4)}/><circle cx="32" cy="32" r="9" fill="{c["base"]}"/>'
        f'<path d="M29.6,27.8L36.4,32L29.6,36.2Z" fill="{c["red"]}" stroke="{c["red"]}" stroke-width="1.4" stroke-linejoin="round"/>')
    # Spotify: the green circle with three arcs
    I["spotify-client"] = (f'<circle cx="32" cy="32" r="25" fill="{c["base"]}"/>' + mark("spotify", c["green"], 54))
    # Zed: the dark square with Zed's own line mark
    I["zed"] = (f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{N["crust"]}"/>' + mark("zedindustries", N["text"], 36))
    # Bitwarden: the blue square with the half-filled shield
    I["bitwarden"] = (f'<rect x="10" y="10" width="44" height="44" rx="4" fill="{c["base"]}"/>' + mark("bitwarden", c["blue"]))
    # Steam: the real valve mark on its navy disc; the mark's cut-outs show the light ink
    navy = mix(c["blue"], N["crust"], .58)
    I["steam"] = (f'<circle cx="32" cy="32" r="26" fill="{N["text"]}"/>' + mark("steam", navy, 54))
    # Heroic: the blue shield with the sword
    I["com.heroicgameslauncher.hgl"] = (
        f'<path d="M32,5L52,12.5Q53,36 32,59Q11,36 12,12.5Z" fill="{c["sapphire"]}"/>'
        f'<path d="M32,13L35,19L34,41H30L29,19Z" fill="{N["crust"]}"/>'
        f'<path d="M24,43H40" {stroke(N["crust"], 4)}/><circle cx="32" cy="50" r="3.2" fill="{N["crust"]}"/>')
    # Kate: the blue disc with the white swift
    I["kate"] = (
        f'<circle cx="32" cy="32" r="27" fill="{c["blue"]}"/>'
        f'<path d="M13,30C21,26.5 29,24.5 35.5,24.5L49,13C47,21 45,25.5 41,28.5C47,29.5 51,33.5 53,40'
        f'C47,36.5 41,35.5 35.5,36.5C32.5,42.5 26.5,47.5 17.5,50.5C22,44.5 25,39.5 27,35C21.5,34 17,32.5 13,30Z" fill="{c["base"]}"/>')
    # Okular: the page with the blue stroke and the reading glasses
    I["okular"] = (
        f'<rect x="13.5" y="6.5" width="37" height="51" rx="4" fill="{paper}"{edge}/>'
        f'<path d="M39,11Q25,27 30,52" {stroke(c["blue"], 5)}/>'
        f'<g transform="rotate(-14 32 41)"><ellipse cx="22" cy="41" rx="7.5" ry="5.2" fill="{c["sapphire"]}" fill-opacity=".45" stroke="{N['crust']}" stroke-width="2.4"/>'
        f'<ellipse cx="42" cy="41" rx="7.5" ry="5.2" fill="{c["sapphire"]}" fill-opacity=".45" stroke="{N['crust']}" stroke-width="2.4"/>'
        f'<path d="M29.5,40Q32,38 34.5,40M14.5,40L8,37M49.5,40L56,37" {stroke(N["crust"], 2.4)}/></g>')
    # Gwenview: the pink eye with the photo inside
    I["gwenview"] = (
        f'<clipPath id="gw"><circle cx="32" cy="32" r="13"/></clipPath>'
        f'<path d="M5,32Q32,4 59,32Q32,60 5,32Z" fill="{c["pink"]}"/>'
        f'<circle cx="32" cy="32" r="14.5" fill="{paper}"/>'
        f'<path d="M18,44L27,33L32,38L36,34L46,44Z" fill="{ink(.3)}" clip-path="url(#gw)"/>'
        f'<circle cx="37.5" cy="26.5" r="2.8" fill="{ink(.3)}"/>')
    # Spectacle: the monitor with the split screen, frame corners and camera
    I["spectacle"] = (
        f'<rect x="6" y="9" width="52" height="38" rx="4" fill="{N["surface0"]}"/>'
        f'<rect x="9" y="12" width="46" height="32" rx="1.5" fill="{c["teal"]}"/>'
        f'<path d="M40,12H53.5Q55,12 55,13.5V42.5Q55,44 53.5,44H24Z" fill="{c["pink"]}"/>'
        f'<path d="M13,20V16H17M47,16H51V20M51,36V40H47M17,40H13V36" {stroke(c["base"], 2)}/>'
        f'<rect x="22" y="22" width="20" height="14" rx="3" fill="{paper}"/><rect x="27.5" y="19.5" width="9" height="4" rx="1.5" fill="{paper}"/>'
        f'<circle cx="32" cy="29" r="4" {stroke(c["pink"], 2.2)}/>'
        f'<path d="M28,47H36V51H28Z" fill="{N["surface1"]}"/><rect x="20" y="51" width="24" height="4" rx="2" fill="{N["surface1"]}"/>')
    # Ark: the light box with the zip
    box = mix(paper, N["overlay0"], .3)
    I["ark"] = (
        f'<rect x="12" y="6" width="40" height="52" rx="4" fill="{box}"/>'
        f'<path d="M12,10Q12,6 16,6H30V58H16Q12,58 12,54Z" fill="{mix(box, N["crust"], .08)}"/>'
        f'<rect x="29" y="6" width="6" height="34" fill="{N["crust"]}"/>'
        + "".join(f'<rect x="{26.5 if i % 2 else 35}" y="{8 + i * 4}" width="2.5" height="2.4" rx=".6" fill="{N["crust"]}"/>' for i in range(8))
        + f'<rect x="27.5" y="39" width="9" height="12" rx="2" {stroke(N["crust"], 2.4)}/><path d="M32,43V47" {stroke(N["crust"], 2.4)}/>')
    # KCalc: the dark calculator with the display and the blue equals key
    I["kcalc"] = (
        f'<rect x="12" y="6" width="40" height="52" rx="5" fill="{N["surface0"]}"/>'
        f'<rect x="16" y="10" width="32" height="11" rx="2" fill="{N["rosewater"]}"/>'
        f'<rect x="40" y="12.5" width="4.5" height="6" rx="2.2" {stroke(N["crust"], 1.6)}/>'
        f'<rect x="16" y="25" width="10" height="13" rx="2" fill="{N["surface1"]}"/><rect x="28" y="25" width="10" height="13" rx="2" fill="{N["surface1"]}"/>'
        f'<rect x="16" y="41" width="10" height="13" rx="2" fill="{N["surface1"]}"/><rect x="28" y="41" width="10" height="13" rx="2" fill="{N["surface1"]}"/>'
        f'<rect x="40" y="25" width="8" height="29" rx="2" fill="{c["blue"]}"/>'
        f'<path d="M21,28.5V34.5M18,31.5H24M30,31.5H36M18.5,44.5L23.5,49.5M23.5,44.5L18.5,49.5M30,47.5H36" {stroke(N["text"], 1.8)}/>'
        f'<circle cx="33" cy="44.6" r="1" fill="{N["text"]}"/><circle cx="33" cy="50.4" r="1" fill="{N["text"]}"/>'
        f'<path d="M42,38H46M42,41.5H46" {stroke(c["base"], 1.8)}/>')
    # Discover: the blue bag with the arrow
    I["discover"] = (
        f'<path d="M23,24V18A9,9 0 0 1 41,18V24" {stroke(c["sapphire"], 3)}/>'
        f'<rect x="10" y="20" width="44" height="37" rx="5" fill="{c["blue"]}"/>'
        f'<path d="M10,25Q10,20 15,20H49Q54,20 54,25V27H10Z" fill="{deep("blue", .2)}"/>'
        f'<circle cx="23" cy="24" r="2" fill="{c["base"]}"/><circle cx="41" cy="24" r="2" fill="{c["base"]}"/>'
        f'<path d="M34,33L42,41L34,49" {stroke(c["base"], 4)}/>'
        f'<circle cx="27" cy="36" r="2.2" fill="{c["base"]}"/><circle cx="24" cy="46" r="2.8" fill="{c["base"]}"/><circle cx="30" cy="42" r="1.6" fill="{c["base"]}"/>')
    # System Monitor: the dark square with the green graph and the frame corners
    I["systemmonitor"] = (
        f'<clipPath id="sm"><rect x="6" y="6" width="52" height="52" rx="12"/></clipPath>'
        f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{N["surface0"]}"/>'
        f'<path d="M6,46C13,32 19,24 25,28C31,32 33,43 39,41C45,39 49,30 58,33V58H6Z" fill="{c["green"]}" clip-path="url(#sm)"/>'
        f'<path d="M17,21V17H21M29,17H33V21M43,31V27H47M51,27H55V31" {stroke(N["text"], 2)}/>')
    # Elisa: the cassette with the teal label
    I["elisa"] = (
        f'<rect x="6" y="12" width="52" height="41" rx="6" fill="{N["crust"]}"/>'
        f'<rect x="11" y="16" width="42" height="22" rx="4" fill="{c["teal"]}"/>'
        f'<rect x="18" y="22" width="28" height="10" rx="5" fill="{N["crust"]}"/>'
        f'<rect x="28" y="24" width="8" height="6" rx="1" fill="{paper}"/><rect x="28" y="24" width="3" height="6" fill="{c["red"]}"/>'
        f'<circle cx="23" cy="27" r="2.6" fill="{c["teal"]}"/><circle cx="41" cy="27" r="2.6" fill="{c["teal"]}"/>'
        f'<path d="M15,53L19,43H45L49,53" fill="{N["surface1"]}"/>'
        f'<circle cx="24" cy="48" r="2.2" fill="{N["crust"]}"/><circle cx="40" cy="48" r="2.2" fill="{N["crust"]}"/>')
    # KWrite: the page of text
    I["kwrite"] = (
        f'<rect x="12.5" y="6.5" width="39" height="51" rx="4" fill="{paper}"{edge}/>'
        f'<path d="M19,15H34M19,22H45M19,27H42M19,32H45M19,40H40M19,45H45M19,50H33" {stroke(ink(.45), 2.2)}/>')

    return {k: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{v}</svg>' for k, v in I.items()}
