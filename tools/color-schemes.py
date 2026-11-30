#!/usr/bin/env python3
"""Write a matching KDE colour scheme for every accent and flavour into extras/color-schemes.

  tools/color-schemes.py

Each scheme is src/color-scheme-template.colors (the Catppuccin Mocha KDE
scheme) with that accent, but the selection
colour is a deep version of the accent (mixed into Mocha Base) instead of the
accent itself, so accent-coloured icons stay visible on selected rows. The mix
is chosen per accent to give the same text contrast as Mauve (45% mix), and
at least 4.5:1, so bright accents and lighter flavours get a deeper selection.
The Plasma Style reads its selected-item colour from these files, so Plasma
and apps select in the same colour.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
import build  # noqa: E402

OUT = os.path.join(ROOT, "extras", "color-schemes")
MAUVE_MIX = 0.45
MIN_CONTRAST = 4.5     # selected-row text: WCAG AA for body text


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def deep(accent, pal):
    base, text = rgb(pal["base"]), rgb(pal["text"])
    target = max(contrast(text, mix(base, rgb(pal["mauve"]), MAUVE_MIX)), MIN_CONTRAST)
    t = MAUVE_MIX
    while t > 0.2 and contrast(text, mix(base, accent, t)) < target - 0.01:
        t -= 0.01
    return mix(base, accent, t)


def c(v):
    return ", ".join(str(x) for x in v)


def scheme(name, title, acc, sel, flavour):
    t = open(os.path.join(ROOT, "src", "color-scheme-template.colors"), encoding="utf-8").read()
    # the template is Mocha: swap every Mocha palette colour for the flavour's
    src, dst = build.PALETTES["mocha"], build.PALETTES[flavour]
    swap = {c(rgb(src[k])): c(rgb(dst[k])) for k in src}
    t = re.sub(r"\d+, \d+, \d+", lambda m: swap.get(m.group(0), m.group(0)), t)
    return t.replace("{ACCENT}", c(acc)).replace("{DEEP}", c(sel)).replace("{NAME}", name).replace("{TITLE}", title)


def main():
    os.makedirs(OUT, exist_ok=True)
    for flavour, pal in build.PALETTES.items():
        fd, ft = build.FLAVOUR_DIRS[flavour], build.FLAVOUR_TITLES[flavour]
        for accent in build.MOCHA:
            acc = rgb(pal[accent])
            sel = deep(acc, pal)
            name = f"{build.PREFIX}{fd}{accent.capitalize()}"
            title = f"{build.DISPLAY} {ft + ' ' if fd else ''}{accent.capitalize()}"
            open(os.path.join(OUT, name + ".colors"), "w").write(scheme(name, title, acc, sel, flavour))
            print(f"{name}.colors  selection {c(sel)}  contrast {contrast(rgb(pal['text']), sel):.2f}")


if __name__ == "__main__":
    main()
