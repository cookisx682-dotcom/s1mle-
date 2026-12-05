#!/usr/bin/env bash
cd "$(dirname "$0")"
command -v node >/dev/null || { echo "Chýba Node.js. Nainštaluj: sudo apt install nodejs  (alebo sudo pacman -S nodejs / sudo dnf install nodejs)"; exit 1; }
exec node server.js "$@"
