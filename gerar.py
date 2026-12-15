#!/usr/bin/env python3
"""Gera o index.html "duas caras" de cada link curto (kaykecms.github.io/<app>):
- no navegador: vai direto pro site do app;
- no terminal: `wget -qO- kaykecms.github.io/<app> | bash` instala o app no computador
  (atalho no menu e na área de trabalho que abre o site numa janela própria, sem barra do navegador).
Uso: python3 gerar.py <slug> "<Nome>" <url-do-site> <pasta-de-saida>
"""
import sys
from pathlib import Path

slug, nome, url, saida = sys.argv[1:5]

MOLDE = r'''#!/bin/sh
: <<'FIM'
<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>__NOME__</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="0; url=__URL__">
<script>location.replace("__URL__"+location.search+location.hash)</script>
<style>html,body{background:#000;margin:0}body{font-size:0;color:#000}a{position:fixed;inset:0;display:grid;place-items:center;font:16px sans-serif;color:#fff}</style>
</head><body><a href="__URL__">Abrir o __NOME__</a></body></html>
<!--
FIM
set -e
N='__SLUG__'
NOME='__NOME__'
URL='__URL__'
D="$HOME/.local/share"
mkdir -p "$D/applications" "$D/icons"
baixa() { if command -v curl >/dev/null 2>&1; then curl -fsSL "$1" -o "$2"; else wget -qO "$2" "$1"; fi; }
baixa "https://kaykecms.github.io/$N/icone.png" "$D/icons/$N.png" || true
NAV=''
for b in google-chrome google-chrome-stable chromium chromium-browser brave-browser brave microsoft-edge microsoft-edge-stable; do
  if command -v "$b" >/dev/null 2>&1; then NAV="$b"; break; fi
done
if [ -n "$NAV" ]; then EX="$NAV --app=$URL"; else EX="xdg-open $URL"; fi
ATALHO="$D/applications/$N.desktop"
cat >"$ATALHO" <<EOF
[Desktop Entry]
Type=Application
Name=$NOME
Exec=$EX
Icon=$D/icons/$N.png
Terminal=false
Categories=Utility;
EOF
chmod +x "$ATALHO"
update-desktop-database "$D/applications" >/dev/null 2>&1 || true
MESA="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -d "$MESA" ]; then
  cp "$ATALHO" "$MESA/$N.desktop"
  chmod +x "$MESA/$N.desktop"
  gio set "$MESA/$N.desktop" metadata::trusted true >/dev/null 2>&1 || true
fi
echo "Pronto: o $NOME está no menu de aplicativos e na área de trabalho."
if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then (setsid $EX >/dev/null 2>&1 &) ; fi
exit 0
: '-->'
'''

html = MOLDE.replace('__SLUG__', slug).replace('__NOME__', nome).replace('__URL__', url)
p = Path(saida)
p.mkdir(parents=True, exist_ok=True)
(p / 'index.html').write_text(html)
print(p / 'index.html')
