#!/bin/bash
# Copia la skill a Claude. Úsalo desde la carpeta del repositorio:  bash instalar.sh
set -e
origen="$(cd "$(dirname "$0")" && pwd)/plugins/editor-video/skills/editor-video"; destino="$HOME/.claude/skills/editor-video"
mkdir -p "$HOME/.claude/skills"
if [ -d "$destino" ]; then mkdir -p "$HOME/.claude/respaldos"; mv "$destino" "$HOME/.claude/respaldos/editor-video-$(date +%Y%m%d%H%M%S)"; echo "La versión anterior quedó en ~/.claude/respaldos"; fi
cp -R "$origen" "$destino"
echo "Listo. Abre una conversación nueva en Claude y escribe: edita este video"
command -v uv >/dev/null || [ -x "$HOME/.local/bin/uv" ] || echo "Falta uv. Instálalo con:  curl -LsSf https://astral.sh/uv/install.sh | sh"
