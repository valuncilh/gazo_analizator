#!/usr/bin/env bash
# Install user-owned font files from a directory supplied as first argument.
set -euo pipefail
src=${1:?Usage: bash tools/install_local_fonts.sh /path/to/your/fonts}
for name in 'ГОСТ тип А.ttf' 'ГОСТ тип А наклонный.ttf'; do
  test -f "$src/$name" || { echo "Missing: $src/$name" >&2; exit 1; }
done
install -d "$HOME/.local/share/fonts/gost"
for name in 'ГОСТ тип А.ttf' 'ГОСТ тип А наклонный.ttf'; do
  install -m 644 "$src/$name" "$HOME/.local/share/fonts/gost/$name"
done
mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/fontconfig/conf.d"
config="${XDG_CONFIG_HOME:-$HOME/.config}/fontconfig/conf.d/60-gazo-gost-alias.conf"
if [ -e "$config" ]; then
  echo "Existing font alias preserved: $config"
else
  cat > "$config" <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <alias>
    <family>GOSTRUS</family>
    <prefer><family>ГОСТ тип А</family></prefer>
  </alias>
</fontconfig>
XML
fi
fc-cache -f
fc-match 'ГОСТ тип А'
fc-match GOSTRUS
