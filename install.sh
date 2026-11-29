#!/usr/bin/env bash
# Install the built themes (./build/) into ~/.local/share/icons.
#   ./install.sh                 Base + every built accent
#   ./install.sh pink blue       Base + only those accents
# The Base folder is always installed: every accent links into it.
# An existing folder is only replaced if it carries this project's marker.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
build="$here/build"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
markers=(.icon-theme-build .catppuccin-mocha-plus)   # current + legacy marker

base=$(find "$build" -mindepth 1 -maxdepth 1 -type d -name '*-Base' 2>/dev/null | head -n1)
[ -n "$base" ] || { echo "nothing built yet: run ./build.py all"; exit 1; }
prefix=$(basename "$base"); prefix=${prefix%-Base}

themes=("$prefix-Base")
if [ $# -eq 0 ]; then
  for d in "$build/$prefix"-*/; do
    n=$(basename "$d"); [ "$n" = "$prefix-Base" ] || themes+=("$n")
  done
else
  for a in "$@"; do themes+=("$prefix-${a^}"); done
fi

ours() { for m in "${markers[@]}"; do [ -e "$1/$m" ] && return 0; done; return 1; }

mkdir -p "$dest"
for t in "${themes[@]}"; do
  [ -d "$build/$t" ] || { echo "not built: $t (run ./build.py variants --accents ...)"; exit 1; }
  if [ -e "$dest/$t" ]; then
    ours "$dest/$t" || { echo "$dest/$t exists and is not ours; leaving it"; exit 1; }
    rm -rf "${dest:?}/${t:?}"
  fi
  cp -a "$build/$t" "$dest/"      # -a keeps the symlinks (aliases and links into Base)
  echo "installed $t"
done

echo
echo "Pick it in System Settings > Colors & Themes > Icons, or run e.g.:"
echo "  /usr/lib/plasma-changeicons ${themes[1]:-$prefix-Mauve}"
