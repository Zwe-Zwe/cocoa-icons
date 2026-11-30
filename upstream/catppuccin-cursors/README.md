# Catppuccin cursors (vendored)

The Cocoa cursor themes are the [Catppuccin cursors](https://github.com/catppuccin/cursors)
(Mocha Mauve), which are built on **Volantes Cursors** by Alexey Varfolomeev.
`./build.py` recolours them for every accent and flavour.

- `cursors_scalable/`: the SVG cursors with their `metadata.json` (hotspots,
  nominal size 24, animation delays) and alias links, as shipped in the
  Catppuccin Mocha Mauve cursor theme.
- `xcursor-links.tsv`: the extra Xcursor names (X11, CSS and Qt hash names)
  and the cursor each one points to.
- `LICENSE`: **GPL-2.0**, which applies to these cursors and to the cursor
  themes built from them. `AUTHORS` lists their authors.

The cursors stay a separate component under their own licence; the rest of
Cocoa is GPL-3.0.

Recolouring: `#cba6f7` (Mocha Mauve) becomes the accent and `#1e1e2e` (Mocha
Base, the outline) becomes the flavour's Base. Everything else is unchanged.
