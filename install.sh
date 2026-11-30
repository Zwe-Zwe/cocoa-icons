#!/usr/bin/env bash
# Install the built themes (./build/) into ~/.local/share/icons.
#   ./install.sh                        every built theme
#   ./install.sh pink blue              Mocha accents (plus Cocoa-Base)
#   ./install.sh frappe-mauve           a Frappe/Macchiato/Latte accent (plus its base and Cocoa-Base)
# Bases are always installed with the themes that link into them, and each
# accent's cursor theme (Cocoa-Mauve-Cursors, ...) and its flavour's window
# decoration (Cocoa-Decoration, Cocoa-Latte-Decoration, ...) and Plasma Style
# (Cocoa-Mauve-Plasma, ...) when they were built.
# An existing folder is only replaced if it carries this project's marker.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
build="$here/build"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
cdest="$HOME/.icons"      # cursor themes: Plasma's cursor list only reads ~/.icons and /usr/share/icons
ddest="${XDG_DATA_HOME:-$HOME/.local/share}/aurorae/themes"   # window decorations
pdest="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/desktoptheme"   # Plasma Styles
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
      [ -d "$build/$prefix-$fl-$ac-Cursors" ] && add "$prefix-$fl-$ac-Cursors"
      [ -d "$build/$prefix-$fl-Decoration" ] && add "$prefix-$fl-Decoration"
      [ -d "$build/$prefix-$fl-$ac-Plasma" ] && add "$prefix-$fl-$ac-Plasma"
    else
      add "$prefix-Base" "$prefix-$(cap "$a")"
      [ -d "$build/$prefix-$(cap "$a")-Cursors" ] && add "$prefix-$(cap "$a")-Cursors"
      [ -d "$build/$prefix-Decoration" ] && add "$prefix-Decoration"
      [ -d "$build/$prefix-$(cap "$a")-Plasma" ] && add "$prefix-$(cap "$a")-Plasma"
    fi
  done
fi

ours() { for m in "${markers[@]}"; do [ -e "$1/$m" ] && return 0; done; return 1; }

for t in "${themes[@]}"; do
  [ -d "$build/$t" ] || { echo "not built: $t (see ./build.py --help)"; exit 1; }
  d=$dest; [[ $t == *-Cursors ]] && d=$cdest; [[ $t == *-Decoration ]] && d=$ddest; [[ $t == *-Plasma ]] && d=$pdest
  mkdir -p "$d"
  if [ -e "$d/$t" ]; then
    ours "$d/$t" || { echo "$d/$t exists and is not ours; leaving it"; exit 1; }
    rm -rf "${d:?}/${t:?}"
  fi
  cp -a "$build/$t" "$d/"      # -a keeps the symlinks (aliases and links into the bases)
  echo "installed $t -> $d"
done

pick=$(printf '%s\n' "${themes[@]}" | grep -v -e '-Base$' -e '-Cursors$' -e '-Decoration$' -e '-Plasma$' | head -n1)
cur=$(printf '%s\n' "${themes[@]}" | grep -- '-Cursors$' | head -n1)
echo
echo "Pick it in System Settings > Colors & Themes > Icons, or run e.g.:"
echo "  /usr/lib/plasma-changeicons ${pick:-$prefix-Mauve}"
[ -n "$cur" ] && echo "  plasma-apply-cursortheme $cur"
deco=$(printf '%s\n' "${themes[@]}" | grep -- '-Decoration$' | head -n1)
[ -n "$deco" ] && echo "Window decoration: System Settings > Colors & Themes > Window Decorations (listed as Cocoa, or Cocoa <Flavour>)"
plasma=$(printf '%s\n' "${themes[@]}" | grep -- '-Plasma$' | head -n1)
[ -n "$plasma" ] && echo "Plasma Style: System Settings > Colors & Themes > Plasma Style, or: plasma-apply-desktoptheme $plasma"
true
