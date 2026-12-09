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
import math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SI = os.path.join(ROOT, "upstream", "simple-icons")
CACHY = os.path.join(ROOT, "upstream", "cachyos")
STORY = os.path.join(ROOT, "upstream", "storyteller")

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
    # batch 2
    "chatgpt": ["chatgpt", "com.openai.chatgpt"],
    "strawberry": ["strawberry", "org.strawberrymusicplayer.strawberry"],
    "zlibrary": ["Z-Library", "z-library"],
    "xdm": ["xdm-app", "xdman"],
    "tauon": ["tauonmb", "com.github.taiko2k.tauonmb"],
    "amnezia": ["AmneziaVPN", "amnezia-vpn"],
    "fooyin": ["org.fooyin.fooyin", "fooyin"],
    "winboat": ["winboat"],
    "disks": ["org.gnome.DiskUtility", "gnome-disks"],
    "waydroid": ["waydroid", "Waydroid"],
    "brave": ["brave-desktop", "brave-browser", "brave", "com.brave.Browser"],
    "chromium": ["chromium", "chromium-browser", "org.chromium.Chromium"],
    "mullvad": ["mullvad-vpn", "mullvad"],
    "filelight": ["filelight", "org.kde.filelight"],
    "qbittorrent": ["qbittorrent", "org.qbittorrent.qBittorrent"],
    "librewolf": ["librewolf", "io.gitlab.librewolf-community"],
    "missioncenter": ["io.missioncenter.MissionCenter", "missioncenter"],
    "kdenlive": ["kdenlive", "org.kde.kdenlive"],
    "obs": ["com.obsproject.Studio", "obs", "obs-studio"],
    "kodi": ["tv.kodi.Kodi", "kodi"],
    "ente": ["io.ente.auth", "enteauth", "ente-auth"],
    "firefox": ["firefox", "org.mozilla.firefox"],
    "calibre": ["calibre-gui", "calibre"],
    "virtmanager": ["virt-manager", "org.virt_manager.virt-manager"],
    # batch 3: the rest of the apps installed here
    "outline": ["@outlineserver_manager", "outline-manager"],
    "gitkraken": ["gitkraken", "com.axosoft.GitKraken"],
    "vim": ["gvim", "vim"],
    "neovim": ["nvim", "neovim"],
    "helix": ["helix", "com.helix_editor.Helix"],
    "lo-start": ["libreoffice-startcenter", "libreoffice-main", "libreoffice", "org.libreoffice.LibreOffice"],
    "lo-writer": ["libreoffice-writer"],
    "lo-calc": ["libreoffice-calc"],
    "lo-impress": ["libreoffice-impress"],
    "lo-draw": ["libreoffice-draw"],
    "lo-base": ["libreoffice-base"],
    "lo-math": ["libreoffice-math"],
    "mpv": ["mpv", "io.mpv.Mpv"],
    "nvidia": ["nvidia-settings"],
    "onlyoffice": ["onlyoffice-desktopeditors", "org.onlyoffice.desktopeditors", "asc-de-main"],
    "signal": ["signal-desktop", "org.signal.Signal", "signal"],
    "stremio": ["smartcode-stremio", "com.stremio.Stremio", "stremio"],
    "zotero": ["zotero", "org.zotero.Zotero"],
    "jetbrains": ["jetbrains-toolbox"],
    # JetBrains Toolbox names its Android Studio launcher by install ID
    "androidstudio": ["android-studio", "androidstudio", "com.google.AndroidStudio",
                      "jetbrains-studio-e7bbc59c-f691-4b54-b02a-df06baf6567b"],
    "qt": ["designer", "linguist", "assistant", "qdbusviewer", "QtProject-designer", "QtProject-linguist", "QtProject-assistant"],
    "kdeconnect": ["kdeconnect", "org.kde.kdeconnect.app", "org.kde.kdeconnect"],
    "vscode": ["vscode", "code", "com.visualstudio.code", "visual-studio-code"],
    # batch 4: popular apps
    "discord": ["discord", "com.discordapp.Discord"],
    "gimp": ["gimp", "org.gimp.GIMP"],
    "krita": ["krita", "org.kde.krita"],
    "blender": ["blender", "org.blender.Blender"],
    "vlc": ["vlc", "org.videolan.VLC"],
    "obsidian": ["obsidian", "md.obsidian.Obsidian"],
    "claude-desktop": ["claude-desktop", "claude", "com.anthropic.Claude"],
    "inkscape": ["inkscape", "org.inkscape.Inkscape"],
    "chrome": ["google-chrome", "com.google.Chrome", "google-chrome-stable"],
    "slack": ["slack", "com.slack.Slack"],
    "zoom": ["Zoom", "zoom", "us.zoom.Zoom"],
    "audacity": ["audacity", "org.audacityteam.Audacity"],
    "element": ["element-desktop", "im.riot.Riot", "element"],
    "godot": ["godot", "org.godotengine.Godot"],
    "keepassxc": ["keepassxc", "org.keepassxc.KeePassXC"],
    "protonvpn": ["proton-vpn-logo", "protonvpn", "com.protonvpn.www"],
    "nextcloud": ["Nextcloud", "nextcloud", "com.nextcloud.desktopclient.nextcloud"],
    "syncthing": ["syncthing", "syncthing-gtk", "me.kozec.syncthingtk"],
    "lutris": ["lutris", "net.lutris.Lutris"],
    "whatsapp": ["com.rtosta.zapzap", "zapzap", "whatsapp", "whatsapp-desktop"],
    "notion": ["notion", "notion-app", "notion-desktop"],
    "postman": ["postman", "com.getpostman.Postman"],
    "joplin": ["joplin", "net.cozic.joplin_desktop"],
    "anki": ["anki", "net.ankiweb.Anki"],
    "retroarch": ["retroarch", "org.libretro.RetroArch"],
    "vivaldi": ["vivaldi", "vivaldi-stable", "com.vivaldi.Vivaldi"],
    "opera": ["opera", "com.opera.Opera"],
    "torbrowser": ["torbrowser", "org.torproject.torbrowser-launcher", "tor-browser"],
    # batch 3b: the smaller apps installed here
    "artcraft": ["ai.storyteller.artcraft-launcher"],
    "craft-anything": ["ai.storyteller.craft-anything", "craft-anything"],
    "deckcraft": ["ai.storyteller.deckcraft", "deckcraft"],
    "gridcraft": ["ai.storyteller.gridcraft", "gridcraft"],
    "pdfcraft": ["ai.storyteller.pdfcraft", "pdfcraft"],
    "wordcraft": ["ai.storyteller.wordcraft", "wordcraft"],
    "mailcraft": ["io.github.billsecond.mailcraft", "mailcraft"],
    "exodus": ["exodus"],
    "calibre-ebook-edit": ["calibre-ebook-edit"],
    "calibre-viewer": ["calibre-viewer"],
    "camera": ["camera-photo", "org.kde.plasma.camera"],
    "nvtop": ["nvtop"],
    "emojier": ["preferences-desktop-emoticons", "org.kde.plasma.emojier"],
    "qv4l2": ["qv4l2"],
    "qvidcap": ["qvidcap"],
    "kingdomcome": ["steam_icon_379430"],
    "geteduroam": ["app.eduroam.geteduroam"],
    "btop": ["btop"],
    "btrfs-assistant": ["btrfs-assistant"],
    "cachy-update": ["cachy-update-blue", "cachy-update", "arch-update"],
    "cachyos-pi": ["cachyos-pi"],
    "cachyos-hello": ["org.cachyos.hello", "cachyos-hello"],
    "cachyos-kernel": ["org.cachyos.KernelManager"],
    "cachyos-scx": ["org.cachyos.scx-manager"],
    "cmake": ["CMakeSetup", "cmake-gui"],
    "pdfarranger": ["com.github.jeromerobert.pdfarranger", "pdfarranger"],
    "foliate": ["com.github.johnfactotum.Foliate", "foliate"],
    "haruna": ["haruna", "org.kde.haruna"],
    "hwinfo": ["hwinfo"],
    "amberol": ["io.bassi.Amberol", "amberol"],
    "resonance": ["io.github.db_mobile.resonance"],
    "bazaar": ["io.github.kolunmi.Bazaar"],
    "hightide": ["io.github.nokse22.high-tide"],
    "strata": ["io.github.zwezwe.Strata"],
    "java": ["java27-openjdk", "java", "openjdk"],
    "kmenuedit": ["kmenuedit", "org.kde.kmenuedit"],
    "kwalletmanager": ["kwalletmanager", "org.kde.kwalletmanager", "kwalletmanager2"],
    "partitionmanager": ["partitionmanager", "org.kde.partitionmanager"],
    "librepods": ["librepods"],
    "localsend": ["localsend", "org.localsend.localsend_app"],
    "micro": ["micro"],
    "mkvtoolnix": ["mkvtoolnix-gui", "org.bunkus.mkvtoolnix-gui"],
    "meld": ["org.gnome.Meld", "meld"],
    "nicotine": ["org.nicotine_plus.Nicotine", "nicotine-plus"],
    "pavucontrol": ["org.pulseaudio.pavucontrol", "pavucontrol", "multimedia-volume-control"],
    "qutebrowser": ["qutebrowser", "org.qutebrowser.qutebrowser"],
    "qwertea": ["qwertea"],
    "shelly": ["shelly"],
    "spek": ["spek"],
    "virt-viewer": ["virt-viewer"],
    "webapp-manager": ["webapp-manager"],
    "yazi": ["yazi"],
    "antigravity": ["antigravity", "google-antigravity"],
    "wechat": ["wechat-universal", "wechat", "com.tencent.WeChat", "com.qq.weixin"],
}


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def stroke(c, w, extra=""):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}'


def si(name):
    """path data of a Simple Icons mark (24-unit grid)."""
    return re.search(r' d="([^"]+)"', open(os.path.join(SI, f"{name}.svg"), encoding="utf-8").read()).group(1)


def original(name, prefix, folder=CACHY):
    """An upstream SVG embedded unchanged on the 64 grid: its own shapes, colours,
    gradients and framing. Editor metadata is dropped and ids are prefixed so two
    originals can't clash."""
    s = open(os.path.join(folder, name), encoding="utf-8").read()
    root = re.search(r"<svg\b[^>]*>", s)
    vb = re.search(r'viewBox="([^"]+)"', root.group(0)).group(1)
    inner = s[root.end():s.rindex("</svg>")]
    inner = re.sub(r"<sodipodi:namedview\b.*?(?:/>|</sodipodi:namedview>)|<metadata\b.*?</metadata>|<!--.*?-->", "", inner, flags=re.S)
    inner = re.sub(r'\s(?:inkscape|sodipodi):[\w-]+="[^"]*"', "", inner)
    inner = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', inner)
    # Qt's SVG renderer (Plasma, Dolphin) only follows xlink:href and ignores nested
    # <svg> elements: keep xlink:href and map the viewBox with a plain transform
    inner = re.sub(r'(?<![:\w])href=', "xlink:href=", inner)
    x, y, w, h = (float(v) for v in vb.replace(",", " ").split())
    k = 64 / max(w, h)
    dx, dy = (64 - w * k) / 2 - x * k, (64 - h * k) / 2 - y * k
    return f'<g transform="translate({dx:.4f} {dy:.4f}) scale({k:.6f})">{inner}</g>'


def mark(name, fill, size=52, extra=""):
    """a Simple Icons mark centred on the 64 grid at `size` units."""
    k = size / 24; o = (64 - size) / 2
    return f'<path d="{si(name)}" fill="{fill}" transform="translate({o:g} {o:g}) scale({k:.4f})" {extra}/>'


def _bbox(sub, start):
    """Bounding box of one subpath's points (control points included) and the
    current point after it; start is the current point before it."""
    x, y = start
    sx, sy = start
    pts = []
    for cmd, args in re.findall(r"([MmLlHhVvCcSsQqTtZz])([^MmLlHhVvCcSsQqTtZzAa]*)", sub):
        a = [float(v) for v in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", args)]
        rel, C = cmd.islower(), cmd.upper()
        if C == "Z":
            x, y = sx, sy
            continue
        if C in "HV":
            for v in a:
                if C == "H":
                    x = x + v if rel else v
                else:
                    y = y + v if rel else v
                pts.append((x, y))
            continue
        step = {"M": 2, "L": 2, "T": 2, "C": 6, "S": 4, "Q": 4}[C]
        for i in range(0, len(a) - step + 1, step):
            seg = a[i:i + step]
            for j in range(0, step, 2):
                pts.append((x + seg[j], y + seg[j + 1]) if rel else (seg[j], seg[j + 1]))
            x, y = pts[-1]
            if C == "M" and i == 0:
                sx, sy = x, y
    xs, ys = [q[0] for q in pts] or [x], [q[1] for q in pts] or [y]
    return (min(xs), min(ys), max(xs), max(ys)), (x, y)


def split_long_paths(svg, limit=200000):
    """Qt's SVG renderer (Plasma) silently draws nothing for a path whose data runs
    past roughly 300,000 characters; PdfCraft's engraved lion is 450,000. Split such
    a path into several, keeping every subpath together with the ones its box
    contains, so the even-odd holes stay with the shape they cut into."""
    def one(m):
        attrs, d = m.group(1) + " ", m.group(2)
        if len(d) <= limit:
            return m.group(0)
        parts = [q for q in re.split(r"(?=[Mm])", d) if q.strip()]
        if any(q.startswith("m") for q in parts[1:]):
            return m.group(0)          # relative moves chain the subpaths: leave whole
        boxes, cur = [], (0, 0)
        for q in parts:
            b, cur = _bbox(q, cur)
            boxes.append(b)
        area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
        inside = lambda a, b: a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]
        order = sorted(range(len(parts)), key=lambda i: -area(boxes[i]))
        parent = {}
        for k, i in enumerate(order):
            parent[i] = None
            for j in order[:k]:
                if inside(boxes[i], boxes[j]):
                    parent[i] = j
        def root(i):
            while parent[i] is not None:
                i = parent[i]
            return i
        groups = {}
        for i in range(len(parts)):
            groups.setdefault(root(i), []).append(i)
        chunks, cur_d = [], ""
        for r in sorted(groups):
            g = "".join(parts[i] for i in groups[r])
            if cur_d and len(cur_d) + len(g) > limit:
                chunks.append(cur_d)
                cur_d = ""
            cur_d += g
        chunks.append(cur_d)
        return "".join(f'<path{attrs}d="{c}"/>' for c in chunks)
    return re.sub(r'<path\b([^>]*?)\sd="([^"]*)"\s*/>', one, svg, flags=re.S)


def recoloured(name, prefix, colours, fit=1.0, folder=STORY):
    """An upstream SVG on its own geometry with its colours swapped for palette
    ones (`colours`: original hex -> palette hex), scaled by `fit` about the centre
    so its square matches the 52-unit plates the other apps use."""
    g = split_long_paths(original(name, prefix, folder))
    for k, v in colours.items():
        g = re.sub(re.escape(k), v, g, flags=re.I)
    return g if fit == 1 else f'<g transform="translate(32 32) scale({fit}) translate(-32 -32)">{g}</g>'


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

    # ---------------------------------------------------------------- batch 2
    # ChatGPT: the light square with the knot
    I["chatgpt"] = (f'<rect x="6.5" y="6.5" width="51" height="51" rx="13" fill="{paper}"{edge}/>' + mark("openai", N["crust"], 34))
    # Strawberry: the berry, no plate
    seeds = ((22, 28), (32, 27), (42, 28), (17.5, 37), (27, 36), (37, 36), (46.5, 37), (22.5, 45), (32, 45), (41.5, 45), (28, 52), (36, 52))
    I["strawberry"] = (
        f'<path d="M32,58C18,52 10,38 12,26C14,18 24,16 32,18C40,16 50,18 52,26C54,38 46,52 32,58Z" fill="{c["red"]}"/>'
        + "".join(f'<ellipse cx="{x}" cy="{y}" rx="1.2" ry="1.7" fill="{c["yellow"]}"/>' for x, y in seeds)
        + f'<path d="M32,21L18,17L26,14.5L32,6L38,14.5L46,17Z" fill="{c["green"]}"/>'
        f'<path d="M32,20L27,24M32,20L37,24" {stroke(c["green"], 3)}/><path d="M32,8L35,3" {stroke(deep("green", .35), 2.4)}/>')
    # Z-Library: the light square with the V and the blue bookmark
    I["zlibrary"] = (
        f'<rect x="6.5" y="6.5" width="51" height="51" rx="13" fill="{paper}"{edge}/>'
        f'<path d="M19,15H29L32,38L35,15H45L36,44H28Z" fill="{ink(.5)}"/>'
        f'<path d="M29.5,41H34.5V52L32,49.5L29.5,52Z" fill="{c["blue"]}"/>')
    # XDM: the blue square with the down arrow
    I["xdm"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{c["blue"]}"/>'
        f'<path d="M6,32H58V46Q58,58 46,58H18Q6,58 6,46Z" fill="{deep("blue", .18)}"/>'
        f'<path d="M27,13H37V29H45L32,46L19,29H27Z" fill="{c["base"]}"/>')
    # Tauon: the record with its two coloured quarters
    I["tauon"] = (
        f'<circle cx="32" cy="32" r="26" fill="{N["crust"]}"/>'
        f'<path d="M32,32H6A26,26 0 0 1 32,6Z" fill="{c["peach"]}"/><path d="M32,32H58A26,26 0 0 1 32,58Z" fill="{c["teal"]}"/>'
        f'<circle cx="32" cy="32" r="19" {stroke(N["surface0"], 1)}/><circle cx="32" cy="32" r="13.5" fill="{N["crust"]}"/>'
        f'<circle cx="32" cy="32" r="7" {stroke(c["mauve"], 1.6)}/><circle cx="32" cy="32" r="1.6" fill="{c["red"]}"/>')
    # AmneziaVPN: the dark disc with the orange A
    I["amnezia"] = (
        f'<circle cx="32" cy="32" r="26" fill="{N["crust"]}"/>'
        f'<path d="M20,48L32,13L44,48" {stroke(c["peach"], 5)}/>'
        f'<path d="M17,30A15,15 0 1 0 47,30" {stroke(c["peach"], 3.4)}/><path d="M24,36H40" {stroke(c["peach"], 3.4)}/>')
    # fooyin: the pale spiked mask
    I["fooyin"] = (
        f'<path d="M32,7L36,16L44,8L44,18L54,14L50,24L58,28L50,32L52,40L44,40L40,52L32,58L24,52L20,40L12,40L14,32L6,28L14,24L10,14L20,18L20,8L28,16Z" fill="{paper}"{edge}/>'
        f'<path d="M19,29L29,33.5L22,36.5Z M45,29L35,33.5L42,36.5Z" fill="{N["crust"]}"/>'
        f'<path d="M27,44L32,48.5L37,44" {stroke(N["crust"], 2.4)}/>')
    # WinBoat: the four-panel sail on the boat and the waves
    I["winboat"] = (
        f'<rect x="21" y="7" width="10" height="11" rx="1.5" fill="{c["lavender"]}"/><rect x="33" y="5" width="11" height="13" rx="1.5" fill="{c["blue"]}"/>'
        f'<rect x="19" y="20" width="12" height="11" rx="1.5" fill="{c["blue"]}"/><rect x="33" y="20" width="13" height="11" rx="1.5" fill="{c["lavender"]}"/>'
        f'<path d="M9,34H55L48,44H16Z" fill="{deep("blue", .15)}"/>'
        f'<path d="M8,50Q12,47 16,50T24,50T32,50T40,50T48,50T56,50M8,57Q12,54 16,57T24,57T32,57T40,57T48,57T56,57" {stroke(c["sapphire"], 2.6)}/>')
    # Disks: the drive with the wrench
    drv = mix(paper, N["overlay0"], .3)
    I["disks"] = (
        f'<rect x="12" y="6" width="40" height="52" rx="5" fill="{drv}"/>'
        f'<circle cx="32" cy="29" r="15" fill="{mix(drv, N["crust"], .12)}"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="{mix(drv, N["crust"], .3)}"/>' for x, y in ((17, 11), (47, 11), (17, 53), (47, 53)))
        + f'<path d="M20,46L35.5,30.5" {stroke(N["surface1"], 6)}/>'
        f'<path d="M37,18.5A7.5,7.5 0 1 0 46.5,28" {stroke(N["surface1"], 5)}/>')
    # Waydroid: the green dome and yellow base with the W and the antennas
    I["waydroid"] = (
        f'<clipPath id="wd"><circle cx="32" cy="36" r="23"/></clipPath>'
        f'<path d="M24,18L19,9M40,18L45,9" {stroke(c["green"], 3)}/>'
        f'<g clip-path="url(#wd)"><rect x="9" y="13" width="46" height="21" fill="{c["green"]}"/><rect x="9" y="34" width="46" height="25" fill="{c["yellow"]}"/></g>'
        f'<path d="M19,38L25,51L32,42L39,51L45,38" {stroke(c["base"], 4.6)}/>')
    # Brave: the orange lion shield (Simple Icons mark)
    I["brave"] = (f'<path d="M19,13H45L52,22L48,44L32,56L16,44L12,22Z" fill="{c["base"]}"/>' + mark("brave", c["peach"], 54))
    # Chromium: the blue wheel (Chrome's geometry, Simple Icons mark)
    I["chromium"] = (f'<circle cx="32" cy="32" r="26" fill="{c["base"]}"/>' + mark("googlechrome", c["blue"], 54))
    # Mullvad VPN: the dark square with the yellow mole (Simple Icons mark)
    I["mullvad"] = (f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{N["surface0"]}"/>'
                    f'<circle cx="32" cy="32" r="18.5" fill="{c["peach"]}"/>' + mark("mullvad", N["surface0"], 40))
    # Filelight: the teal ring with the grey segments around it
    I["filelight"] = (
        f'<path d="M32,8A24,24 0 0 1 56,32M53,44A24,24 0 0 1 40.5,54.5M15,49A24,24 0 0 1 8.3,35" fill="none" stroke="{N['overlay0']}" stroke-width="5"/>'
        f'<path d="M14,22A20.5,20.5 0 0 1 24,13" fill="none" stroke="{N['surface2']}" stroke-width="5"/>'
        f'<circle cx="32" cy="32" r="14" {stroke(c["teal"], 8)}/>')
    # qBittorrent: the blue disc with qb (Simple Icons mark)
    I["qbittorrent"] = (f'<circle cx="32" cy="32" r="25" fill="{c["base"]}"/>' + mark("qbittorrent", c["blue"], 54))
    # LibreWolf: the blue disc with the ring and the howling wolf (Simple Icons mark)
    I["librewolf"] = (f'<circle cx="32" cy="32" r="25" fill="{c["base"]}"/>' + mark("librewolf", c["sapphire"], 54))
    # Mission Center: the window with the graphs
    I["missioncenter"] = (
        f'<rect x="7.5" y="10.5" width="49" height="43" rx="5" fill="{paper}"{edge}/>'
        f'<rect x="12" y="15" width="11" height="34" rx="2" fill="{N["crust"]}"/><rect x="26" y="15" width="26" height="20" rx="2" fill="{N["crust"]}"/>'
        f'<path d="M14,21H21M14,28H21M14,35H21M14,42H21" {stroke(c["sapphire"], 1.4)}/>'
        f'<path d="M28,27H34L36,21L39,31L41,25H50" {stroke(c["sapphire"], 1.8)}/>'
        f'<path d="M27,40H51M27,45H44" {stroke(ink(.55), 2.2)}/>')
    # Kdenlive: the timeline lines, needle and play mark (Simple Icons mark)
    I["kdenlive"] = mark("kdenlive", c["blue"], 54)
    # OBS: the dark disc with the light ring and the three blades (Simple Icons mark)
    I["obs"] = (f'<circle cx="32" cy="32" r="24" fill="{N["crust"]}"/>' + mark("obsstudio", N["text"], 54))
    # Kodi: the blue diamond pieces (Simple Icons mark)
    I["kodi"] = mark("kodi", c["sapphire"], 52)
    # Ente Auth: the purple square with the e and the small shield
    I["ente"] = (
        f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{c["mauve"]}"/>'
        f'<path d="M21,35H43A11,11 0 1 0 39.5,43.5" {stroke(c["base"], 6)}/>'
        f'<path d="M14,13H24V19Q24,25 19,28Q14,25 14,19Z" fill="{c["lavender"]}" stroke="{c["base"]}" stroke-width="1.6"/>')
    # Firefox: the orange fox round the purple globe (Simple Icons mark)
    I["firefox"] = (f'<circle cx="33" cy="34" r="17" fill="{c["mauve"]}"/>' + mark("firefoxbrowser", c["peach"], 54))
    # Calibre: the row of books
    I["calibre"] = (
        f'<rect x="10" y="8" width="13" height="50" rx="1.5" fill="{deep("peach", .55)}"/>'
        f'<path d="M12.5,14H20.5M12.5,51H20.5" {stroke(c["yellow"], 1.6)}/><path d="M16.5,20V44" {stroke(c["yellow"], 2.2)}/>'
        f'<rect x="24.5" y="14" width="9" height="44" rx="1.5" fill="{N["overlay1"]}"/>'
        f'<rect x="35" y="11" width="8" height="46" rx="1.5" fill="{c["yellow"]}" transform="rotate(-8 39 57)"/>'
        f'<rect x="45" y="17" width="8" height="40" rx="1.5" fill="{c["blue"]}" transform="rotate(-14 49 57)"/>'
        f'<path d="M47.5,19V30L49.5,28L51.5,30V19" fill="{deep("blue", .3)}" transform="rotate(-14 49 57)"/>')
    # Virtual Machine Manager: the red V and the grey M
    I["virtmanager"] = (
        f'<path d="M6,20H14L20,39L26,20H34L24,47H16Z" fill="{c["maroon"]}"/>'
        f'<path d="M29,47L35,20H42L46,34L50,20H58V47H52V32L47.5,44H44.5L40,32L36,47Z" fill="{N["overlay2"] if "overlay2" in N else N["overlay1"]}"/>')
    # ---------------------------------------------------------------- batches 3 and 4
    # patterns: a Simple Icons mark alone, on a dark under-disc (its cut-outs read dark,
    # like the originals' white marks on pastel), or on a plate in the brand colour
    under = lambda r=25: f'<circle cx="32" cy="32" r="{r}" fill="{c["base"]}"/>'
    sq = lambda col, rx=12: f'<rect x="6" y="6" width="52" height="52" rx="{rx}" fill="{col}"/>'
    def bands(name, cols, size=54):
        """one mark in horizontal colour bands [(y_top, colour), ...]"""
        out, ys = "", [y for y, _ in cols] + [64]
        for i, (y, col) in enumerate(cols):
            cid = f"b{name}{i}"
            out += (f'<clipPath id="{cid}"><rect x="0" y="{y}" width="64" height="{ys[i + 1] - y}"/></clipPath>'
                    f'<g clip-path="url(#{cid})">{mark(name, col, size)}</g>')
        return out
    def wedges(name, parts, size=54, pre=""):
        """one mark coloured by polygons [(points, colour), ...]"""
        out = ""
        for i, (pts, col) in enumerate(parts):
            cid = f"w{name}{i}"
            out += f'<clipPath id="{cid}"><path d="{pts}"/></clipPath><g clip-path="url(#{cid})">{mark(name, col, size)}</g>'
        return pre + out
    I["outline"] = sq(c["teal"]) + mark("outline", c["base"], 34)
    I["gitkraken"] = f'<circle cx="32" cy="32" r="26" fill="{N["crust"]}"/>' + mark("gitkraken", c["teal"], 42)
    I["vim"] = mark("vim", c["green"], 54)
    I["neovim"] = mark("neovim", c["green"], 52)
    I["helix"] = mark("helix", c["mauve"], 50)
    doc = f'<rect x="17" y="15" width="29" height="40" fill="{c["base"]}"/>'
    I["lo-start"] = f'<rect x="17" y="15" width="29" height="40" fill="{paper}"/>' + mark("libreoffice", c["text"] if not light else N["surface2"], 54)
    I["lo-writer"] = doc + mark("libreofficewriter", c["blue"], 54)
    I["lo-calc"] = doc + mark("libreofficecalc", c["green"], 54)
    I["lo-impress"] = doc + mark("libreofficeimpress", c["peach"], 54)
    I["lo-draw"] = doc + mark("libreofficedraw", c["yellow"], 54)
    I["lo-base"] = doc + mark("libreofficebase", c["mauve"], 54)
    I["lo-math"] = doc + mark("libreofficemath", c["red"], 54)
    I["mpv"] = under() + mark("mpv", c["mauve"], 54)
    I["nvidia"] = mark("nvidia", c["green"], 54)
    I["onlyoffice"] = bands("onlyoffice", [(0, c["sapphire"]), (27, c["green"]), (37, c["red"])], 50)
    I["signal"] = sq(c["blue"], 13) + mark("signal", c["base"], 38)
    I["stremio"] = f'<path d="M32,18L46,32L32,46L18,32Z" fill="{c["base"]}"/>' + mark("stremio", c["mauve"], 54)
    I["zotero"] = sq(c["red"]) + mark("zotero", c["base"], 30)
    I["jetbrains"] = f'<rect x="11" y="11" width="42" height="42" fill="{paper}"/>' + mark("jetbrains", N["crust"], 46)
    I["androidstudio"] = mark("androidstudio", c["green"], 54)
    I["qt"] = f'<rect x="12" y="16" width="40" height="30" fill="{c["base"]}"/>' + mark("qt", c["green"], 52)
    I["kdeconnect"] = (
        sq(c["blue"]) + f'<rect x="23" y="14" width="18" height="34" rx="4" fill="{c["base"]}"/>'
        f'<rect x="26" y="18" width="12" height="22" rx="1.5" fill="{c["blue"]}"/><circle cx="32" cy="44" r="1.8" fill="{c["blue"]}"/>'
        f'<path d="M17,24A14,14 0 0 0 17,38M47,24A14,14 0 0 1 47,38" {stroke(c["base"], 2.6)}/>')
    I["vscode"] = (
        f'<path d="M45,6L57,12V52L45,58L20,36L10,44L6,41V23L10,20L20,28Z M45,21L32,32L45,43Z" fill="{c["blue"]}" fill-rule="evenodd"/>'
        f'<path d="M45,6L57,12V52L45,58Z" fill="{deep("blue", .22)}"/>')
    I["discord"] = sq(c["lavender"], 14) + mark("discord", c["base"], 36)
    I["gimp"] = mark("gimp", c["peach"], 54)
    I["krita"] = under(24) + mark("krita", c["pink"], 54)
    I["blender"] = f'<circle cx="38" cy="35" r="6" fill="{c["sapphire"]}"/>' + mark("blender", c["peach"], 54)
    I["vlc"] = f'<path d="M24,22L40,22L47,52L17,52Z" fill="{paper}"/>' + mark("vlcmediaplayer", c["peach"], 54)
    I["obsidian"] = mark("obsidian", c["mauve"], 54)
    # Claude: the cream mark on its terracotta square (Simple Icons mark)
    I["claude-desktop"] = sq(mix(c["peach"], N["crust"], .15), 13) + mark("claude", N["rosewater"], 38)
    I["inkscape"] = f'<path d="M24,18L40,18L50,32L14,32Z" fill="{c["base"]}"/>' + mark("inkscape", c["text"], 54)
    I["chrome"] = wedges("googlechrome", [("M32,32L-20,2L-20,-30L84,-30L84,2Z", c["red"]), ("M32,32L84,2L84,92L32,92Z", c["yellow"]),
                                          ("M32,32L32,92L-20,92L-20,2Z", c["green"])], 54, under()) + f'<circle cx="32" cy="32" r="9.6" fill="{c["blue"]}"/>'
    I["slack"] = wedges("slack", [("M0,0H32V32H0Z", c["sky"]), ("M32,0H64V32H32Z", c["green"]),
                                  ("M32,32H64V64H32Z", c["yellow"]), ("M0,32H32V64H0Z", c["red"])], 50)
    I["zoom"] = (sq(c["blue"], 14) + f'<rect x="15" y="23" width="25" height="18" rx="4" fill="{c["base"]}"/>'
                 f'<path d="M42,29L50,24V40L42,35Z" fill="{c["base"]}" stroke="{c["base"]}" stroke-width="1.5" stroke-linejoin="round"/>')
    I["audacity"] = mark("audacity", c["blue"], 54)
    I["element"] = under() + mark("element", c["green"], 54)
    I["godot"] = f'<rect x="16" y="22" width="32" height="26" fill="{c["base"]}"/>' + mark("godotengine", c["blue"], 54)
    I["keepassxc"] = under() + mark("keepassxc", c["green"], 54)
    I["protonvpn"] = mark("protonvpn", c["mauve"], 52)
    I["nextcloud"] = f'<circle cx="32" cy="32" r="27" fill="{c["blue"]}"/>' + mark("nextcloud", c["base"], 40)
    I["syncthing"] = under() + mark("syncthing", c["sapphire"], 54)
    I["lutris"] = under(24) + mark("lutris", c["peach"], 54)
    I["whatsapp"] = under(22) + mark("whatsapp", c["green"], 54)
    I["notion"] = f'<rect x="12" y="11" width="40" height="42" fill="{paper}"/>' + mark("notion", N["crust"], 50)
    I["postman"] = under() + mark("postman", c["peach"], 54)
    I["joplin"] = sq(c["blue"]) + mark("joplin", c["base"], 32)
    I["anki"] = sq(c["sapphire"]) + mark("anki", c["base"], 38)
    I["retroarch"] = sq(N["crust"]) + mark("retroarch", N["text"], 40)
    I["vivaldi"] = f'<rect x="10" y="10" width="44" height="44" rx="10" fill="{c["base"]}"/>' + mark("vivaldi", c["red"], 54)
    I["opera"] = mark("opera", c["red"], 54)
    I["torbrowser"] = under() + mark("torbrowser", c["mauve"], 54)
    # ---------------------------------------------------------------- batch 3b
    # the Craft apps: the coloured squares with their own pictures
    cream, ink0 = paper, N["crust"]
    I["artcraft"] = recoloured("ai.storyteller.artcraft-launcher.svg", "art-", {"#4e7bfb": c["blue"]})
    I["craft-anything"] = recoloured("ai.storyteller.craft-anything.svg", "cra-",
        {"#4e7bfb": c["blue"], "#101014": ink0, "#f2f1ee": cream}, 52 / 64)
    I["deckcraft"] = recoloured("ai.storyteller.deckcraft.svg", "dec-",
        {"#f26b1d": c["peach"], "#0b0b0c": ink0, "#efe9dc": cream}, 52 / 60)
    I["gridcraft"] = recoloured("ai.storyteller.gridcraft.svg", "gri-",
        {"#1f9d55": c["green"], "#0b0b0c": ink0, "#efe9dc": cream}, 52 / 64)
    I["pdfcraft"] = recoloured("ai.storyteller.pdfcraft.svg", "pdf-",
        {"#b70228": c["red"], "#0b0b0c": ink0, "#efe9dc": cream}, 52 / 64)
    I["wordcraft"] = recoloured("ai.storyteller.wordcraft.svg", "wor-",
        {"#3b5bdb": c["blue"], "#0b0b0c": ink0, "#efe9dc": cream}, 52 / 64)
    # MailCraft: its stacked pages and the calendar page with the envelope, flat
    lt = lambda t: mix(c["blue"], cream, t)
    I["mailcraft"] = (
        '<clipPath id="mcp"><rect x="675" y="525" width="990" height="820" rx="52"/></clipPath>'
        f'<g transform="translate(6 6) scale({52 / 1730:.6f}) translate(-102.5 -95)">'
        f'<rect x="105" y="95" width="1725" height="1730" rx="360" fill="{c["blue"]}"/>'
        f'<path d="M291.6 546.0 Q278 452 372.0 438.2 L1406.0 285.8 Q1500 272 1515.4 365.7 L1674.6 1336.3 Q1690 1430 1596.4 1446.2 L543.6 1628.8 Q450 1645 436.4 1551.0 Z" fill="{lt(.55)}"/>'
        f'<path d="M606.9 453.4 Q625 355 722.6 377.0 L1437.4 538.0 Q1535 560 1556.4 657.7 L1683.6 1237.3 Q1705 1335 1606.7 1353.5 L498.3 1561.5 Q400 1580 418.1 1481.6 Z" fill="{lt(.25)}"/>'
        f'<path d="M596.8 403.3 Q615 305 712.3 328.0 L1427.7 497.0 Q1525 520 1547.0 617.6 L1673.0 1177.4 Q1695 1275 1596.7 1293.5 L488.3 1501.5 Q390 1520 408.2 1421.7 Z" fill="{lt(.7)}"/>'
        f'<rect x="675" y="525" width="990" height="820" rx="52" fill="{deep("blue", .45)}"/>'
        f'<g clip-path="url(#mcp)" stroke="{lt(.85)}" stroke-width="9" stroke-linejoin="round">'
        f'<rect x="690" y="540" width="960" height="125" rx="40" fill="{c["sapphire"]}"/>'
        f'<rect x="690" y="610" width="960" height="55" fill="{c["sapphire"]}" stroke="none"/>'
        f'<path d="M775 735 L1565 735 L1170 1043 Z" fill="{mix(c["sapphire"], cream, .4)}"/>'
        f'<path d="M688 752 L1003 997 L688 1243 Z" fill="{c["sapphire"]}"/>'
        f'<path d="M1652 752 L1337 997 L1652 1243 Z" fill="{c["sapphire"]}"/>'
        f'<path d="M712 1332 L1058 1052 L1170 1137 L1282 1052 L1628 1332 Z" fill="{c["sapphire"]}"/></g>'
        f'<circle cx="907" cy="572" r="68" fill="{deep("blue", .45)}"/><circle cx="1430" cy="572" r="68" fill="{deep("blue", .45)}"/>'
        f'<rect x="872" y="446" width="70" height="156" rx="35" fill="{lt(.85)}"/>'
        f'<rect x="1395" y="446" width="70" height="156" rx="35" fill="{lt(.85)}"/></g>')
    # Exodus: the X of four chevrons, sky blue to violet
    I["exodus"] = (
        f'<defs><linearGradient id="exg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["sapphire"]}"/>'
        f'<stop offset="1" stop-color="{c["mauve"]}"/></linearGradient></defs>'
        f'<path transform="translate(6 6) scale({52 / 264:.6f})" fill="url(#exg)" d="M185.06,132 L264,210.86 L236.2,210.86 '
        'C231.42,210.87 226.84,208.97 223.46,205.6 L149.82,132 L223.46,58.34 C226.84,54.97 231.42,53.07 236.2,53.08 L264,53.08 Z '
        'M40.52,58.34 C37.14,54.97 32.57,53.08 27.8,53.08 L0,53.08 L78.92,132 L0,210.86 L27.8,210.86 C32.57,210.86 37.14,208.97 40.52,205.6 '
        'L114.18,132 Z M132,149.82 L58.34,223.48 C54.97,226.86 53.08,231.43 53.08,236.2 L53.08,264 L132,185.08 L210.92,264 L210.92,236.2 '
        'C210.92,231.43 209.02,226.85 205.64,223.48 Z M132,114.18 L205.64,40.52 C209.02,37.15 210.92,32.57 210.92,27.8 L210.92,0 L132,78.92 '
        'L53.08,0 L53.08,27.8 C53.08,32.57 54.97,37.14 58.34,40.52 Z"/>')
    # calibre's editor and viewer: its book with a wrench / a magnifier
    book = (f'<g transform="translate(-4 2) scale(.9)">{I["calibre"]}</g>')
    I["calibre-ebook-edit"] = (book +
        f'<path d="M30,54L48,30" {stroke(N["overlay2"], 6)}/>'
        f'<path d="M45,16A9,9 0 1,0 57,29L52,28L50,26L49,21Z" fill="{N["overlay2"]}"/>')
    I["calibre-viewer"] = (book +
        f'<circle cx="43" cy="36" r="11" fill="{c["sapphire"]}" fill-opacity=".45"/>'
        f'<circle cx="43" cy="36" r="11" {stroke(N["overlay2"], 4)}/>'
        f'<path d="M51,44L58,52" {stroke(N["overlay2"], 6)}/>')
    # Camera: the light body with the big blue lens
    I["camera"] = (
        f'<rect x="7" y="18" width="50" height="34" rx="5" fill="{cream}"/>'
        f'<rect x="7" y="18" width="50" height="7" rx="3" fill="{N["surface1"]}"/><rect x="45" y="14" width="8" height="5" rx="1.5" fill="{N["surface1"]}"/>'
        f'<circle cx="28" cy="36" r="13" fill="{N["crust"]}"/><circle cx="28" cy="36" r="9" fill="{c["blue"]}"/>'
        f'<circle cx="28" cy="36" r="4.5" fill="{deep("blue", .6)}"/><circle cx="25" cy="33" r="1.8" fill="{cream}" fill-opacity=".8"/>'
        f'<circle cx="50" cy="31" r="2.2" fill="{c["red"]}"/>')
    # nvtop: the white box with NVTOP, the N in violet
    I["nvtop"] = (
        f'<rect x="6" y="14" width="52" height="36" rx="5" fill="{cream}"{edge}/>'
        f'<path d="M10,40V24L17,40V24" {stroke(c["mauve"], 2.6)}/>'
        f'<path d="M19,24L22.5,40L26,24M28,24H35M31.5,24V40M46,40V24H49.5A3.8,3.8 0 0 1 49.5,31.6H46" {stroke(N["crust"], 2.6)}/>'
        f'<rect x="37" y="24" width="6.4" height="16" rx="3.2" {stroke(N["crust"], 2.6)}/>')
    # Emoji Selector: the yellow smiley
    I["emojier"] = (
        f'<circle cx="32" cy="32" r="25" fill="{c["yellow"]}"/>'
        f'<ellipse cx="24" cy="26" rx="3" ry="4" fill="{N["crust"]}"/><ellipse cx="40" cy="26" rx="3" ry="4" fill="{N["crust"]}"/>'
        f'<path d="M20,38Q32,49 44,38" {stroke(N["crust"], 3.4)}/>')
    # the V4L2 test and capture tools: the beige box with its light screen
    box = (f'<rect x="7" y="12" width="50" height="38" rx="6" fill="{mix(mix(c["yellow"], c["peach"], .35), N["crust"], .35)}"/>'
           f'<rect x="13" y="18" width="38" height="26" rx="3" fill="{cream}"/>'
           f'<rect x="13" y="50" width="7" height="4" rx="1" fill="{N["crust"]}"/><rect x="44" y="50" width="7" height="4" rx="1" fill="{N["crust"]}"/>')
    I["qv4l2"] = box
    I["qvidcap"] = box
    # Kingdom Come: Deliverance: the red seal with the crowned sword in gold
    gold = c["yellow"]
    I["kingdomcome"] = (
        f'<circle cx="32" cy="32" r="26" fill="{deep("red", .45)}"/><circle cx="32" cy="32" r="22.5" {stroke(gold, 1.8)}/>'
        f'<path d="M23,21L23,14L27.5,18L32,12L36.5,18L41,14L41,21Z" fill="{gold}"/>'
        f'<rect x="30" y="24" width="4" height="27" rx="1" fill="{gold}"/><rect x="22" y="28" width="20" height="3.2" rx="1.2" fill="{gold}"/>'
        f'<path d="M30,51L32,55L34,51Z" fill="{gold}"/>')
    I["geteduroam"] = "".join(
        f'<path d="M32,{54 - i * 3}C{14 + i * 3},{40 - i},{8 + i * 3},{30 - i},{8 + i * 3},{22}A{10 - i * 1.4},{10 - i * 1.4} 0 0 1 32,{17 + i * 2}'
        f'A{10 - i * 1.4},{10 - i * 1.4} 0 0 1 {56 - i * 3},22C{56 - i * 3},{30 - i} {50 - i * 3},{40 - i} 32,{54 - i * 3}Z" {stroke(c["overlay2"], 2.4)}/>'
        for i in range(4))
    I["btop"] = (f'<path d="M14,8H40Q50,8 50,18V22Q50,28 45,31Q52,34 52,42V46Q52,56 42,56H14Z M24,17V27H38V17Z M24,36V47H40V36Z" fill="{c["red"]}" fill-rule="evenodd"/>')
    gear = "".join(f'<rect x="28.5" y="6" width="7" height="12" rx="1.5" fill="{c["peach"]}" transform="rotate({a} 32 32)"/>' for a in range(0, 360, 45))
    I["btrfs-assistant"] = (gear + f'<circle cx="32" cy="32" r="19" fill="{c["peach"]}"/><circle cx="32" cy="32" r="12" fill="{c["base"]}"/>'
        f'<path d="M29,25V39M29,32H35M35,28V36" {stroke(c["peach"], 2.4)}/>')
    # CachyOS: the original artwork from CachyOS itself, not redrawn (upstream/cachyos)
    I["cachyos-hello"] = original("org.cachyos.hello.svg", "cachy-")
    I["cachy-update"] = original("cachy-update-blue.svg", "cupd-")
    I["cachyos-kernel"] = (f'<path d="M16,10H24V54H16Z" fill="{c["green"]}"/><path d="M42,12L28,31L42,50" {stroke(c["green"], 7)}/>'
                           f'<circle cx="45" cy="31" r="4.5" fill="{c["teal"]}"/>')
    I["cachyos-scx"] = (f'<path d="M24,10H40V20Q46,14 52,20Q58,26 52,32L44,40H54V54H40V46Q34,52 28,46Q22,40 28,34L34,28H24Z" fill="{c["blue"]}"/>'
                        f'<path d="M24,10H40V20Q46,14 52,20L44,28H34L28,34H24Z" fill="{c["mauve"]}"/><circle cx="38" cy="36" r="4" fill="{c["base"]}"/>')
    I["cachyos-pi"] = (f'<path d="M32,8L50,18L32,28L14,18Z" fill="{c["green"]}"/><path d="M12,24L28,33V52L12,43Z" fill="{deep("green", .25)}"/>'
                       f'<path d="M52,24L36,33V52L52,43Z" fill="{deep("green", .45)}"/>')
    I["cmake"] = wedges(
        "cmake", [("M32,0L32,40L0,64L0,0Z", c["blue"]), ("M32,0L64,0L64,64L32,40Z", c["red"]), ("M0,64L32,40L64,64Z", c["green"])], 52)
    I["pdfarranger"] = (f'<rect x="10" y="12" width="26" height="36" rx="2" fill="{c["blue"]}" transform="rotate(-12 23 30)"/>'
        f'<rect x="20" y="10" width="28" height="40" rx="2" fill="{c["green"]}" transform="rotate(-4 34 30)"/>'
        f'<rect x="25" y="17" width="20" height="28" rx="1" fill="{paper}" transform="rotate(-4 34 30)"/>'
        f'<path d="M28,23H41M28,28H41M28,33H38" {stroke(ink(.4), 1.6)} transform="rotate(-4 34 30)"/>')
    I["foliate"] = (f'<path d="M6,18Q18,14 31,20V54Q18,48 6,52Z" fill="{paper}"{edge}/><path d="M58,18Q46,14 33,20V54Q46,48 58,52Z" fill="{paper}"{edge}/>'
        f'<path d="M11,26Q19,24 26,27M11,32Q19,30 26,33M38,27Q45,24 53,26M38,33Q45,30 53,32" {stroke(ink(.35), 1.6)}/>'
        f'<path d="M30,22Q28,8 40,4Q42,16 32,24Z" fill="{c["teal"]}"/>')
    I["haruna"] = (sq(N["surface0"]) + f'<path d="M18,14H28V28H36V14H46V50H36V36H28V50H18Z" fill="{N["text"]}"/>'
        + "".join(f'<rect x="{x}" y="{y}" width="3" height="3" rx=".6" fill="{N["surface0"]}"/>' for x in (21.5, 39.5) for y in (17, 23, 39, 45)))
    I["hwinfo"] = (f'<rect x="8" y="10" width="48" height="44" rx="3" fill="{c["green"]}"/>'
        f'<circle cx="32" cy="32" r="15" fill="{c["sapphire"]}"/><circle cx="32" cy="32" r="12" {stroke(paper, 2)}/>'
        f'<circle cx="32" cy="25.5" r="2" fill="{paper}"/><path d="M32,30V39" {stroke(paper, 3.4)}/>')
    I["amberol"] = (f'<circle cx="32" cy="32" r="26" fill="{c["blue"]}"/><circle cx="32" cy="32" r="18" fill="{paper}"/>'
        f'<path d="M28,24L41,32L28,40Z" fill="{c["blue"]}" stroke="{c["blue"]}" stroke-width="2" stroke-linejoin="round"/>')
    I["resonance"] = (sq(deep("blue", .55), 13) + f'<path d="M22,40A12,12 0 1 1 42,40" {stroke(c["yellow"], 3.4)}/>'
        f'<path d="M27,36A6,6 0 1 1 37,36" {stroke(c["yellow"], 3.4)}/><circle cx="32" cy="32" r="2.4" fill="{c["yellow"]}"/>')
    I["bazaar"] = (f'<rect x="12" y="28" width="40" height="26" rx="3" fill="{deep("peach", .45)}"/>'
        f'<rect x="16" y="32" width="32" height="14" rx="2" fill="{N["surface0"]}"/>'
        f'<path d="M20,46L26,37L32,46Z" fill="{c["green"]}"/><circle cx="38" cy="41" r="5" fill="{c["mauve"]}"/>'
        + "".join(f'<path d="M{10 + i * 8.8},12H{18.8 + i * 8.8}V24Q{18.8 + i * 8.8},28 {14.4 + i * 8.8},28Q{10 + i * 8.8},28 {10 + i * 8.8},24Z" fill="{c["red"] if i % 2 == 0 else paper}"{"" if i % 2 == 0 else edge}/>' for i in range(5)))
    I["hightide"] = (f'<circle cx="32" cy="32" r="26" fill="{N["surface1"]}"/>'
        + "".join(f'<circle cx="32" cy="32" r="{r}" {stroke(N["surface2"], 1)}/>' for r in (22, 18, 14))
        + f'<circle cx="32" cy="32" r="9" fill="{c["teal"]}"/><circle cx="32" cy="32" r="2" fill="{N["crust"]}"/>')
    I["strata"] = (f'<rect x="6" y="6" width="52" height="52" rx="13" fill="{N["crust"]}"/>'
        f'<path d="M24,22H46M18,32H40M22,42H44" {stroke(c["yellow"], 6)}/><path d="M22,42H44" {stroke(N["text"], 6)}/>')
    I["java"] = mark("openjdk", c["peach"], 54)
    I["kmenuedit"] = (f'<rect x="10.5" y="14.5" width="34" height="42" rx="3" fill="{paper}"{edge}/>'
        f'<path d="M16,23H31M16,29H38M16,35H31M16,41H38M16,47H28" {stroke(c["blue"], 2.2)}/>'
        f'<path d="M54,6Q38,12 34,32L32,40L36,34Q50,28 54,6Z" fill="{c["red"]}"/>')
    I["kwalletmanager"] = (f'<rect x="12" y="10" width="42" height="28" rx="3" fill="{c["blue"]}" transform="rotate(-14 33 24)"/>'
        f'<rect x="8.5" y="24.5" width="44" height="30" rx="3" fill="{paper}"{edge} transform="rotate(-8 30 40)"/>'
        f'<g transform="rotate(-8 30 40)"><rect x="13" y="30" width="13" height="16" rx="2" fill="{c["peach"]}"/>'
        f'<circle cx="19.5" cy="35.5" r="3" fill="{paper}"/><path d="M15,45Q19.5,39 24,45Z" fill="{paper}"/>'
        f'<path d="M30,33H47M30,38H44M30,43H47" {stroke(ink(.45), 1.8)}/></g>')
    pie = lambda a0, a1, col: (f'<path d="M32,30L{32 + 13 * math.cos(math.radians(a0)):.2f},{30 + 13 * math.sin(math.radians(a0)):.2f}'
                               f'A13,13 0 {int(a1 - a0 > 180)} 1 {32 + 13 * math.cos(math.radians(a1)):.2f},{30 + 13 * math.sin(math.radians(a1)):.2f}Z" fill="{col}"/>')
    I["partitionmanager"] = (f'<rect x="12" y="6" width="40" height="52" rx="4" fill="{mix(paper, N["overlay0"], .3)}"/>'
        + pie(-90, 60, c["green"]) + pie(60, 170, c["blue"]) + pie(170, 230, c["yellow"]) + pie(230, 270, c["red"])
        + f'<rect x="17" y="48" width="30" height="4" rx="1" fill="{N["surface1"]}"/><rect x="38" y="48.5" width="7" height="3" rx="1" fill="{c["peach"]}"/>')
    I["librepods"] = (f'<path d="M24,10C34,8 42,14 42,22C42,30 36,34 32,34V52Q32,56 28,56Q24,56 24,52V32C18,30 16,24 16,20C16,14 19,11 24,10Z" fill="{paper}"{edge}/>'
        f'<circle cx="34" cy="22" r="3.4" fill="{mix(paper, N["overlay0"], .4)}"/>'
        f'<path d="M16,46Q8,36 14,24Q20,36 16,46Z" fill="{c["green"]}"/>')
    I["localsend"] = (f'<circle cx="32" cy="32" r="22" fill="none" stroke="{c["teal"]}" stroke-width="5.5" stroke-dasharray="9.5 5.5"/>'
                      f'<circle cx="32" cy="32" r="12" fill="{c["teal"]}"/>')
    I["micro"] = (f'<circle cx="32" cy="32" r="26" fill="{c["lavender"]}"/>'
        f'<path d="M24,20V50M24,30Q24,40 31,40Q38,40 38,32V20M38,36Q38,40.5 43,40.5" {stroke(c["base"], 4.4)}/>')
    I["mkvtoolnix"] = (sq(N["surface1"]) + f'<ellipse cx="32" cy="34" rx="22" ry="9" {stroke(paper, 2.6)} transform="rotate(-24 32 34)"/>'
        f'<circle cx="31" cy="34" r="8" fill="{c["blue"]}"/><circle cx="43" cy="20" r="5.5" fill="{c["red"]}"/>')
    I["meld"] = (f'<rect x="7" y="7" width="50" height="50" rx="13" fill="{c["sapphire"]}"/>'
        f'<path d="M7,32V20Q7,7 20,7H32V32Z" fill="{c["peach"]}"/>'
        f'<path d="M32,22A10,10 0 1 1 22,32A5,5 0 1 1 32,27" {stroke(c["base"], 4.5)}/>')
    I["nicotine"] = (f'<path d="M12,50V16H22L32,34V16" {stroke(c["yellow"], 7)}/>'
                     f'<path d="M45,24V44M35,34H55" {stroke(c["yellow"], 6)}/>')
    I["pavucontrol"] = (f'<circle cx="32" cy="33" r="21" fill="{mix(paper, N["overlay0"], .25)}"/>'
        f'<path d="M14,22A24,24 0 0 1 32,9" {stroke(c["blue"], 4)}/><path d="M32,9A24,24 0 0 1 53,27" {stroke(c["red"], 4)}/>'
        f'<path d="M32,33L41,22" {stroke(N["surface1"], 3)}/>')
    I["qutebrowser"] = (f'<circle cx="32" cy="32" r="26" fill="{c["sapphire"]}"/>'
        f'<circle cx="24" cy="30" r="7" {stroke(c["base"], 4.6)}/><path d="M31,24V48" {stroke(c["base"], 4.6)}/>'
        f'<circle cx="40" cy="34" r="7" {stroke(c["base"], 4.6)}/><path d="M33,16V40" {stroke(c["base"], 4.6)}/>')
    I["qwertea"] = (sq(c["green"], 13) + f'<circle cx="31" cy="38" r="9" {stroke(c["base"], 5)}/><path d="M40,30V54" {stroke(c["base"], 5)}/>'
        f'<path d="M27,22Q24,18 27,15Q30,12 27,8M35,22Q32,18 35,15Q38,12 35,8" {stroke(c["base"], 2.4)}/>')
    I["shelly"] = (f'<path d="M12,36L32,28L52,36V50L32,58L12,50Z" fill="{deep("peach", .35)}"/><path d="M12,36L32,44L52,36" {stroke(deep("peach", .55), 2)}/>'
        + "".join(f'<path d="M32,34L{32 + 20 * math.cos(math.radians(a)):.1f},{34 + 20 * math.sin(math.radians(a)):.1f}" {stroke(c["lavender"], 5)}/>' for a in range(-160, -15, 24))
        + f'<circle cx="32" cy="34" r="4" fill="{c["lavender"]}"/>')
    I["spek"] = (f'<path d="M14,30A18,18 0 0 1 50,30" {stroke(N["crust"], 4)}/><rect x="8" y="28" width="8" height="14" rx="3" fill="{N["crust"]}"/>'
        f'<rect x="48" y="28" width="8" height="14" rx="3" fill="{N["crust"]}"/><circle cx="32" cy="38" r="16" fill="{c["pink"]}"/>'
        f'<ellipse cx="32" cy="42" rx="6" ry="4.5" fill="{deep("pink", .2)}"/><circle cx="30" cy="42" r="1.2" fill="{N["crust"]}"/><circle cx="34" cy="42" r="1.2" fill="{N["crust"]}"/>'
        f'<circle cx="26" cy="34" r="1.6" fill="{N["crust"]}"/><circle cx="38" cy="34" r="1.6" fill="{N["crust"]}"/>')
    I["virt-viewer"] = (f'<rect x="6.5" y="10.5" width="51" height="35" rx="3" fill="{paper}"{edge}/><rect x="10" y="14" width="44" height="28" rx="1" fill="{c["blue"]}"/>'
        f'<path d="M28,46H36V51H28Z" fill="{mix(paper, N["overlay0"], .3)}"/><rect x="20" y="51" width="24" height="4" rx="2" fill="{mix(paper, N["overlay0"], .3)}"/>')
    I["webapp-manager"] = (sq(N["surface0"]) + f'<path d="M20,40Q13,40 13,34Q13,28 20,28Q21,20 29,20Q35,20 38,25Q41,23 44,25Q51,26 51,33Q51,40 44,40Z" fill="{N["text"]}"/>'
        + "".join(f'<rect x="{6 + i * 13}" y="50" width="13" height="4" fill="{col}"/>' for i, col in enumerate((c["red"], c["green"], c["blue"], c["yellow"]))))
    I["yazi"] = (f'<circle cx="32" cy="32" r="26" fill="{c["peach"]}"/>'
        f'<path d="M18,40Q18,30 28,30Q26,22 33,19Q41,17 42,25L48,27L42,30Q47,34 46,42Q44,49 32,49Q18,49 18,40Z" fill="{c["yellow"]}"/>'
        f'<circle cx="37" cy="24" r="1.6" fill="{N["crust"]}"/>')
    # Antigravity: the paper square with its flared arch, warm at the top to cool at
    # the feet; on Cocoa's lavender paper (dark flavours) the colours step deeper
    dk = lambda k, t: c[k] if light else mix(c[k], N["crust"], t)
    arch = ("M12.5,47.5C17.5,46 21.5,32 25.5,22C28.5,14.5 35.5,14.5 38.5,22C42.5,32 46.5,46 51.5,47.5"
            "C52.5,49.5 50,51 47,50C43.5,49 41.5,45.5 39.5,41C37,35.5 35,31.5 32,31.5C29,31.5 27,35.5 24.5,41"
            "C22.5,45.5 20.5,49 17,50C14,51 11.5,49.5 12.5,47.5Z")
    I["antigravity"] = (
        f'<defs><linearGradient id="agg" x1="0" y1="16" x2="0" y2="50" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{dk("red", .12)}"/><stop offset=".45" stop-color="{dk("mauve", .22)}"/>'
        f'<stop offset="1" stop-color="{dk("blue", .25)}"/></linearGradient></defs>'
        f'<rect x="6.5" y="6.5" width="51" height="51" rx="13" fill="{paper}"{edge}/><path d="{arch}" fill="url(#agg)"/>')
    # WeChat: the green square with two chat bubbles, the front one cut clear of the back
    wb = ("M27,14C17.6,14 10,20.4 10,28.3C10,32.8 12.5,36.8 16.4,39.4L15,44.2L20.6,41.4C22.6,42 24.7,42.4 27,42.4"
          "C36.4,42.4 44,36 44,28.2C44,20.4 36.4,14 27,14Z")
    ws = ("M41,30.5C33.3,30.5 27,35.7 27,42.1C27,48.5 33.3,53.7 41,53.7C42.8,53.7 44.5,53.4 46.1,52.9L50.6,55.2L49.5,51.2"
          "C52.9,49.1 55,45.8 55,42.1C55,35.7 48.7,30.5 41,30.5Z")
    I["wechat"] = (sq(c["green"], 13) + f'<path d="{wb}" fill="{c["base"]}"/>'
        f'<path d="{ws}" fill="{c["green"]}" stroke="{c["green"]}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="{ws}" fill="{c["base"]}"/>'
        f'<circle cx="21" cy="25" r="2.4" fill="{c["green"]}"/><circle cx="32.5" cy="25" r="2.4" fill="{c["green"]}"/>'
        f'<circle cx="36" cy="39.5" r="2" fill="{c["green"]}"/><circle cx="46" cy="39.5" r="2" fill="{c["green"]}"/>')
    return {k: f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 64 64" id="cocoa-app">{defs_first(v)}</svg>' for k, v in I.items()}


def defs_first(body):
    """Turn every <clipPath> into a <mask> in one leading <defs>. Qt's SVG renderer
    (Plasma) has no clipPath support: it drew a clipPath outside <defs> as a black
    shape and ignored clip-path="..." altogether, so tricolour logos came out one
    colour. It does support masks (Qt 6.7+), and librsvg draws both the same."""
    rx = re.compile(r'<clipPath id="([^"]+)"[^>]*>(.*?)</clipPath>', re.S)
    masks = []
    for cid, inner in rx.findall(body):
        inner = re.sub(r'\s(?:fill|style)="[^"]*"', "", inner)
        masks.append(f'<mask id="{cid}" maskUnits="userSpaceOnUse" x="-8192" y="-8192" '
                     f'width="16384" height="16384"><g fill="#fff">{inner}</g></mask>')
    if not masks:
        return body
    body = rx.sub("", body)
    body = re.sub(r'clip-path="url\(#([^)]+)\)"', r'mask="url(#\1)"', body)
    return "<defs>" + "".join(masks) + "</defs>" + body
