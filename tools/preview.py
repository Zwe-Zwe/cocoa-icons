#!/usr/bin/env python3
"""Render docs/preview.png from the built themes in ./build (needs rsvg-convert, Pillow)."""
import io, os, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build  # noqa: E402  (theme names live there)

OUT = os.path.join(ROOT, "docs", "preview.png")
BG, PANEL, TEXT, SUB = "#1e1e2e", "#181825", "#cdd6f4", "#a6adc8"

APPS = ["firefox", "helium-browser", "zen-browser", "org.mozilla.Thunderbird", "kitty",
        "com.mitchellh.ghostty", "nvim", "zed", "claude-desktop", "cider", "spotify-client",
        "steam", "org.telegram.desktop", "okular", "org.kde.dolphin", "preferences-system",
        "plasmadiscover", "qbittorrent", "org.cachyos.hello"]
TRAY = ["audio-volume-high", "network-wireless-60-locked", "bluetooth-active", "brightness-high",
        "battery-070", "battery-050-charging", "battery-020", "battery-010", "redshift-status-on",
        "cachy-update-blue", "com.github.wwmm.easyeffects", "system-shutdown", "system-reboot",
        "system-suspend", "emblem-music-symbolic", "media-playback-playing"]
ACCENTS = ["pink", "mauve", "peach", "blue"]
FOLDERS = ["red", "orange", "yellow", "green", "cyan", "blue", "violet", "brown", "grey"]
MIMES = ["x-office-document", "x-office-spreadsheet", "x-office-presentation", "application-pdf",
         "image-png", "audio-mpeg", "video-mp4", "application-zip", "text-x-python", "font-ttf"]
FLAVOURS = [("mocha", ""), ("macchiato", "Macchiato-"), ("frappe", "Frappe-")]


def font(size):
    for f in ("/usr/share/fonts/inter/Inter.ttc", "/usr/share/fonts/TTF/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def theme(accent):
    return os.path.join(build.OUT, f"{build.PREFIX}-{accent.capitalize()}")


def render(path, size):
    png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), os.path.realpath(path)],
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def find(th, name, dirs):
    for d in dirs:
        p = os.path.join(th, d, name + ".svg")
        if os.path.exists(p):
            return p
    sys.exit(f"missing {name} in {th}")


def main():
    if not os.path.isdir(theme("mauve")):
        sys.exit("build the themes first: ./build.py all")
    W, pad, tile, gap = 1400, 48, 56, 12
    img = Image.new("RGBA", (W, 1180), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, 36), build.DISPLAY, fill=TEXT, font=font(40))
    d.text((pad, 90), "One icon style for KDE Plasma: Catppuccin tiles, folders and file types, "
           "accent glyphs, themed tray.", fill=SUB, font=font(20))

    y = 150
    d.text((pad, y), "Apps", fill=SUB, font=font(18))
    for i, n in enumerate(APPS):
        img.alpha_composite(render(find(theme("mauve"), n, ["apps/64"]), tile),
                            (pad + i * (tile + gap) % (W - 2 * pad), y + 32 + (i * (tile + gap) // (W - 2 * pad)) * (tile + gap)))

    y = 330
    d.rounded_rectangle((pad, y, W - pad, y + 92), 16, fill=PANEL)
    d.text((pad + 20, y + 12), "Tray (38 px panel)", fill=SUB, font=font(18))
    for i, n in enumerate(TRAY):
        img.alpha_composite(render(find(theme("mauve"), n, ["panel/24", "status/symbolic", "apps/16",
                                                            "emblems/symbolic", "status/16"]), 32),
                            (pad + 20 + i * 52, y + 46))

    y = 450
    d.text((pad, y), "Folder colours and file types", fill=SUB, font=font(18))
    for i, n in enumerate(["folder"] + [f"folder-{c}" for c in FOLDERS]):
        img.alpha_composite(render(find(theme("mauve"), n, ["places/64"]), 64), (pad + i * 72, y + 32))
    for i, n in enumerate(MIMES):
        img.alpha_composite(render(find(theme("mauve"), n, ["mimetypes/64"]), 64), (pad + i * 72, y + 108))

    y = 650
    d.text((pad, y), "Accents (official Catppuccin palette; any of the 14 can be built)",
           fill=SUB, font=font(18))
    col = (W - 2 * pad) // len(ACCENTS)
    for i, a in enumerate(ACCENTS):
        th, x = theme(a), pad + i * col
        if not os.path.isdir(th):
            continue
        d.rounded_rectangle((x, y + 34, x + col - 16, y + 34 + 230), 16, fill=PANEL)
        d.text((x + 20, y + 48), a.capitalize(), fill=build.MOCHA[a], font=font(22))
        img.alpha_composite(render(find(th, "folder", ["places/64"]), 96), (x + 20, y + 90))
        img.alpha_composite(render(find(th, "helium-browser", ["apps/64"]), 64), (x + 130, y + 106))
        for j, n in enumerate(["battery-070-charging", "audio-volume-high", "bluetooth-active"]):
            img.alpha_composite(render(find(th, n, ["panel/24", "status/symbolic"]), 28),
                                (x + 22 + j * 44, y + 210))
    y = 930
    d.text((pad, y), "Flavours: Mocha, Macchiato, Frappé", fill=SUB, font=font(18))
    col = (W - 2 * pad) // 3
    for i, (fl, folder) in enumerate(FLAVOURS):
        th, x = os.path.join(build.OUT, f"{build.PREFIX}-{folder}Mauve"), pad + i * col
        if not os.path.isdir(th):
            continue
        d.rounded_rectangle((x, y + 34, x + col - 16, y + 34 + 180), 16, fill=build.PALETTES[fl]["base"],
                            outline=build.PALETTES[fl]["surface0"], width=2)
        d.text((x + 20, y + 48), build.FLAVOUR_TITLES[fl], fill=build.PALETTES[fl]["mauve"], font=font(22))
        for j, (dd, n) in enumerate([("places/64", "folder"), ("apps/64", "helium-browser"),
                                      ("apps/64", "code"), ("mimetypes/64", "application-pdf"),
                                      ("mimetypes/64", "image-png")]):
            img.alpha_composite(render(find(th, n, [dd]), 64), (x + 20 + j * 76, y + 96))
    img.convert("RGB").save(OUT, optimize=True)
    print("wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
