#!/usr/bin/env bash
# Install the built themes (./build/) into ~/.local/share/icons.
#   ./install.sh                        every built theme
#   ./install.sh pink blue              Mocha accents (plus Cocoa-Base)
#   ./install.sh frappe-mauve           a Frappe/Macchiato/Latte accent (plus its base and Cocoa-Base)
# Bases are always installed with the themes that link into them, and each
# accent's cursor theme (Cocoa-Mauve-Cursors, ...) and its flavour's window
# decoration (Cocoa-Decoration, Cocoa-Latte-Decoration, ...) and Plasma Style
# (Cocoa-Mauve-Plasma, ...) and Global Theme (Cocoa-Mauve-Global, with its colour
# scheme) when they were built.
# An existing folder is only replaced if it carries this project's marker.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
build="$here/build"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
cdest="$HOME/.icons"      # cursor themes: Plasma's cursor list only reads ~/.icons and /usr/share/icons
ddest="${XDG_DATA_HOME:-$HOME/.local/share}/aurorae/themes"   # window decorations
pdest="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/desktoptheme"   # Plasma Styles
gdest="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel"  # Global Themes
sdest="${XDG_DATA_HOME:-$HOME/.local/share}/color-schemes"         # colour schemes the Global Themes name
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
      [ -d "$build/$prefix-$fl-$ac-Global" ] && add "$prefix-$fl-$ac-Global"
    else
      add "$prefix-Base" "$prefix-$(cap "$a")"
      [ -d "$build/$prefix-$(cap "$a")-Cursors" ] && add "$prefix-$(cap "$a")-Cursors"
      [ -d "$build/$prefix-Decoration" ] && add "$prefix-Decoration"
      [ -d "$build/$prefix-$(cap "$a")-Plasma" ] && add "$prefix-$(cap "$a")-Plasma"
      [ -d "$build/$prefix-$(cap "$a")-Global" ] && add "$prefix-$(cap "$a")-Global"
    fi
  done
fi

ours() { for m in "${markers[@]}"; do [ -e "$1/$m" ] && return 0; done; return 1; }

for t in "${themes[@]}"; do
  [ -d "$build/$t" ] || { echo "not built: $t (see ./build.py --help)"; exit 1; }
  d=$dest; [[ $t == *-Cursors ]] && d=$cdest; [[ $t == *-Decoration ]] && d=$ddest; [[ $t == *-Plasma ]] && d=$pdest; [[ $t == *-Global ]] && d=$gdest
  mkdir -p "$d"
  if [ -e "$d/$t" ]; then
    ours "$d/$t" || { echo "$d/$t exists and is not ours; leaving it"; exit 1; }
    rm -rf "${d:?}/${t:?}"
  fi
  cp -a "$build/$t" "$d/"      # -a keeps the symlinks (aliases and links into the bases)
  echo "installed $t -> $d"
  if [[ $t == *-Global ]]; then      # the colour scheme it names
    s=$(sed -n 's/^ColorScheme=//p' "$build/$t/contents/defaults")
    mkdir -p "$sdest"; cp "$here/extras/color-schemes/$s.colors" "$sdest/"
    echo "installed $s.colors -> $sdest"
    # the splash shows this system's own logo: the icon named by LOGO= in os-release
    logo=$( . /etc/os-release 2>/dev/null; echo "${LOGO:-}" )
    if [ -n "$logo" ]; then
      for f in /usr/share/icons/hicolor/scalable/apps/"$logo".svg /usr/share/pixmaps/"$logo".svg /usr/share/icons/"$logo".svg \
               /usr/share/icons/hicolor/256x256/apps/"$logo".png /usr/share/pixmaps/"$logo".png /usr/share/icons/"$logo".png; do
        if [ -f "$f" ]; then
          cp "$f" "$d/$t/contents/splash/images/logo.${f##*.}"
          echo "splash logo: $f"
          break
        fi
      done
    fi
  fi
done

pick=$(printf '%s\n' "${themes[@]}" | grep -v -e '-Base$' -e '-Cursors$' -e '-Decoration$' -e '-Plasma$' -e '-Global$' | head -n1)
cur=$(printf '%s\n' "${themes[@]}" | grep -- '-Cursors$' | head -n1)
echo
echo "Pick it in System Settings > Colors & Themes > Icons, or run e.g.:"
echo "  /usr/lib/plasma-changeicons ${pick:-$prefix-Mauve}"
[ -n "$cur" ] && echo "  plasma-apply-cursortheme $cur"
deco=$(printf '%s\n' "${themes[@]}" | grep -- '-Decoration$' | head -n1)
[ -n "$deco" ] && echo "Window decoration: System Settings > Colors & Themes > Window Decorations (listed as Cocoa, or Cocoa <Flavour>)"
plasma=$(printf '%s\n' "${themes[@]}" | grep -- '-Plasma$' | head -n1)
[ -n "$plasma" ] && echo "Plasma Style: System Settings > Colors & Themes > Plasma Style, or: plasma-apply-desktoptheme $plasma"
glob=$(printf '%s\n' "${themes[@]}" | grep -- '-Global$' | head -n1)
[ -n "$glob" ] && echo "Global Theme (sets all of the above): System Settings > Colors & Themes > Global Theme, or: plasma-apply-lookandfeel -a $glob"
true
