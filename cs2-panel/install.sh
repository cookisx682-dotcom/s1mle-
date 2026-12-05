#!/usr/bin/env bash
# Copies the GSI config into CS2 so the game sends data to the panel.
set -e
cd "$(dirname "$0")"
CFG="gamestate_integration_cs2panel.cfg"
FOUND=""
for base in "$HOME/.local/share/Steam" "$HOME/.steam/steam" "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam" "$HOME/snap/steam/common/.local/share/Steam"; do
  dir="$base/steamapps/common/Counter-Strike Global Offensive/game/csgo/cfg"
  if [ -d "$dir" ]; then cp "$CFG" "$dir/" && FOUND="$dir" && break; fi
done
if [ -z "$FOUND" ]; then
  # CS2 can be in another Steam library folder
  dir=$(find "$HOME" /mnt /media -type d -path "*Counter-Strike Global Offensive/game/csgo/cfg" 2>/dev/null | head -n1 || true)
  [ -n "$dir" ] && cp "$CFG" "$dir/" && FOUND="$dir"
fi
if [ -z "$FOUND" ]; then
  echo "CS2 som nenašiel. Skopíruj $CFG ručne do:"
  echo "  .../steamapps/common/Counter-Strike Global Offensive/game/csgo/cfg/"
  exit 1
fi
echo "Hotovo: $CFG skopírovaný do"
echo "  $FOUND"
echo
echo "Ešte jedna vec (pre prepínanie kamery klikom):"
echo "  Steam -> CS2 -> Vlastnosti -> Možnosti spustenia:  -netconport 2121"
echo
echo "Potom reštartuj CS2 a spusti panel: ./start.sh"
