#!/usr/bin/env bash
# Pack the built themes (./build) into release archives in ./dist.
#   tools/package.sh [VERSION]      VERSION defaults to `git describe`
# One archive per accent, each holding <prefix>-Base plus that accent (every
# accent links into Base), one archive with all built accents, and SHA256SUMS.
# Extract any of them straight into ~/.local/share/icons.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
build="$here/build"
dist="$here/dist"
version="${1:-$(git -C "$here" describe --tags --always 2>/dev/null || echo dev)}"

base=$(find "$build" -mindepth 1 -maxdepth 1 -type d -name '*-Base' 2>/dev/null | head -n1)
[ -n "$base" ] || { echo "nothing built yet: run ./build.py all --accents all"; exit 1; }
prefix=$(basename "$base"); prefix=${prefix%-Base}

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
accents=()
for d in "$build/$prefix"-*/; do
  n=$(basename "$d"); [ "$n" = "$prefix-Base" ] || accents+=("$n")
done
[ ${#accents[@]} -gt 0 ] || { echo "no accent themes built"; exit 1; }

echo "packing $prefix $version into dist/"
for n in "${accents[@]}"; do
  pack "$n-$version.tar.xz" "$prefix-Base" "$n"
done
pack "$prefix-All-$version.tar.xz" "$prefix-Base" "${accents[@]}"
(cd "$dist" && sha256sum -- *.tar.xz > SHA256SUMS)
