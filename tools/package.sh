#!/usr/bin/env bash
# Pack the built themes (./build) into release archives in ./dist.
#   tools/package.sh [VERSION]      VERSION defaults to `git describe`
# One archive per theme, each holding that theme plus the bases it links into
# (Cocoa-Base, and Cocoa-<Flavour>-Base for Macchiato/Frappe/Latte) and its
# cursor theme (Cocoa-Mauve-Cursors, ...) when built, one archive with
# every icon and cursor theme built, one with the window decorations, one with the Plasma Styles, one with the Global Themes, one with the GTK themes, and SHA256SUMS.
# Extract the icon archives into ~/.local/share/icons (cursor themes go to
# ~/.icons), the decorations into ~/.local/share/aurorae/themes and the GTK themes
# into ~/.local/share/themes.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
build="$here/build"
dist="$here/dist"
version="${1:-$(git -C "$here" describe --tags --always 2>/dev/null || echo dev)}"

# the Mocha base has the shortest *-Base name (Cocoa-Base vs Cocoa-Frappe-Base)
base=$(find "$build" -mindepth 1 -maxdepth 1 -type d -name '*-Base' -printf '%f\n' 2>/dev/null \
       | awk '{ print length, $0 }' | sort -n | head -n1 | cut -d' ' -f2)
[ -n "$base" ] || { echo "nothing built yet: run ./build.py all --accents all --flavours all"; exit 1; }
prefix=${base%-Base}

if [ -n "$(find "$build" -xtype l -print -quit)" ]; then
  echo "build/ has broken links; rebuild before packaging"; exit 1
fi

pack() {  # pack OUT.tar.xz DIR...
  local out=$1; shift
  tar -C "$build" --sort=name --owner=0 --group=0 --numeric-owner \
      --mtime=2026-01-01 -cf - "$@" | xz -9 -T0 > "$dist/$out"
  echo "  $out  $(du -h "$dist/$out" | cut -f1)"
}

rm -rf "$dist"; mkdir -p "$dist"
themes=() bases=() cursors=() decos=() plasmas=() globals=() gtks=()
for d in "$build/$prefix"-*/; do
  n=$(basename "$d")
  case "$n" in *-Base) [ "$n" = "$prefix-Base" ] || bases+=("$n") ;; *-Cursors) cursors+=("$n") ;; *-Decoration) decos+=("$n") ;; *-Plasma) plasmas+=("$n") ;; *-Global) globals+=("$n") ;; *-GTK) gtks+=("$n") ;; *) themes+=("$n") ;; esac
done
[ ${#themes[@]} -gt 0 ] || { echo "no accent themes built"; exit 1; }

deps() {  # bases a theme links into: Cocoa-Base, plus Cocoa-<Flavour>-Base for Macchiato/Frappe/Latte
  local n=$1 b
  echo "$prefix-Base"
  for b in "${bases[@]}"; do [[ $n == "${b%-Base}-"* ]] && echo "$b"; done
}

echo "packing $prefix $version into dist/"
for n in "${themes[@]}"; do
  mapfile -t need < <(deps "$n")
  [ -d "$build/$n-Cursors" ] && need+=("$n-Cursors")
  pack "$n-$version.tar.xz" "${need[@]}" "$n"
done
pack "$prefix-All-$version.tar.xz" "$prefix-Base" "${bases[@]}" "${themes[@]}" ${cursors[@]+"${cursors[@]}"}
[ ${#decos[@]} -gt 0 ] && pack "$prefix-Decorations-$version.tar.xz" "${decos[@]}"
[ ${#plasmas[@]} -gt 0 ] && pack "$prefix-Plasma-Styles-$version.tar.xz" "${plasmas[@]}"
[ ${#globals[@]} -gt 0 ] && pack "$prefix-Global-Themes-$version.tar.xz" "${globals[@]}"
[ ${#gtks[@]} -gt 0 ] && pack "$prefix-GTK-Themes-$version.tar.xz" "${gtks[@]}"
(cd "$dist" && sha256sum -- *.tar.xz > SHA256SUMS)
