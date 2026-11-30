#!/usr/bin/env bash
# Install the built themes (./build/) into ~/.local/share/icons.
#   ./install.sh                        every built theme
#   ./install.sh pink blue              Mocha accents (plus Cocoa-Base)
#   ./install.sh frappe-mauve           a Frappe/Macchiato/Latte accent (plus its base and Cocoa-Base)
# Bases are always installed with the themes that link into them.
# An existing folder is only replaced if it carries this project's marker.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
build="$here/build"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
markers=(.icon-theme-build .catppuccin-mocha-plus)   # current + legacy marker

# the Mocha base has the shortest *-Base name (Cocoa-Base vs Cocoa-Frappe-Base)
base=$(find "$build" -mindepth 1 -maxdepth 1 -type d -name '*-Base' -printf '%f\n' 2>/dev/null \
       | awk '{ print length, $0 }' | sort -n | head -n1 | cut -d' ' -f2)
[ -n "$base" ] || { echo "nothing built yet: run ./build.py all"; exit 1; }
prefix=${base%-Base}

cap() { local s=$1; echo "${s^}"; }
themes=()
add() { local t; for t in "$@"; do [[ " ${themes[*]} " == *" $t "* ]] || themes+=("$t"); done; }

if [ $# -eq 0 ]; then
  add "$prefix-Base"
  for d in "$build/$prefix"-*-Base/; do [ -d "$d" ] && add "$(basename "$d")"; done
  for d in "$build/$prefix"-*/; do add "$(basename "$d")"; done
else
  for a in "$@"; do
    if [[ $a == *-* ]]; then
      fl=$(cap "${a%%-*}"); ac=$(cap "${a#*-}")
      add "$prefix-Base" "$prefix-$fl-Base" "$prefix-$fl-$ac"
    else
      add "$prefix-Base" "$prefix-$(cap "$a")"
    fi
  done
fi

ours() { for m in "${markers[@]}"; do [ -e "$1/$m" ] && return 0; done; return 1; }

mkdir -p "$dest"
for t in "${themes[@]}"; do
  [ -d "$build/$t" ] || { echo "not built: $t (see ./build.py --help)"; exit 1; }
  if [ -e "$dest/$t" ]; then
    ours "$dest/$t" || { echo "$dest/$t exists and is not ours; leaving it"; exit 1; }
    rm -rf "${dest:?}/${t:?}"
  fi
  cp -a "$build/$t" "$dest/"      # -a keeps the symlinks (aliases and links into the bases)
  echo "installed $t"
done

pick=$(printf '%s\n' "${themes[@]}" | grep -v -- '-Base$' | head -n1)
echo
echo "Pick it in System Settings > Colors & Themes > Icons, or run e.g.:"
echo "  /usr/lib/plasma-changeicons ${pick:-$prefix-Mauve}"
