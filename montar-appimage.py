#!/usr/bin/env python3
"""Monta o AppImage de um link curto: kaykecms.github.io/<app>/app (o site continua em kaykecms.github.io/<app>).
`wget kaykecms.github.io/<app>/app` baixa; dois cliques instala o atalho no menu e abre o app numa janela
própria (Chrome/Chromium/Brave/Edge --app, senão o navegador padrão).
Uso: python3 montar-appimage.py <slug> "<Nome>" <url-do-site> <icone.png> <saida>
Precisa de: runtime-x86_64 (type2-runtime do AppImage, nesta pasta) e mksquashfs.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

slug, nome, url, icone, saida = sys.argv[1:6]
RUNTIME = Path(os.environ.get('RUNTIME', Path(__file__).with_name('runtime-x86_64')))

rt = RUNTIME.read_bytes()
assert rt[:4] == b'\x7fELF' and rt[8:11] == b'AI\x02', 'runtime inválido'

APPRUN = f'''#!/bin/sh
# Instala o atalho do {nome} e abre o app numa janela própria.
N='{slug}'
NOME='{nome}'
URL='{url}'
AQUI="$(dirname "$(readlink -f "$0")")"
D="$HOME/.local/share"
mkdir -p "$D/applications" "$D/icons"
cp "$AQUI/$N.png" "$D/icons/$N.png" 2>/dev/null || true
NAV=''
for b in google-chrome google-chrome-stable chromium chromium-browser brave-browser brave microsoft-edge microsoft-edge-stable; do
  if command -v "$b" >/dev/null 2>&1; then NAV="$b"; break; fi
done
if [ -n "$NAV" ]; then EX="$NAV --app=$URL"; else EX="xdg-open $URL"; fi
cat >"$D/applications/$N.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=$NOME
Exec=$EX
Icon=$D/icons/$N.png
Terminal=false
Categories=Utility;
EOF
chmod +x "$D/applications/$N.desktop"
update-desktop-database "$D/applications" >/dev/null 2>&1 || true
[ -n "$VUKA_SO_INSTALA" ] && exit 0
exec $EX >/dev/null 2>&1
'''

with tempfile.TemporaryDirectory() as t:
    ad = Path(t) / 'AppDir'
    ad.mkdir()
    (ad / 'AppRun').write_text(APPRUN)
    (ad / 'AppRun').chmod(0o755)
    shutil.copy(icone, ad / f'{slug}.png')
    shutil.copy(icone, ad / '.DirIcon')
    (ad / f'{slug}.desktop').write_text(
        f'[Desktop Entry]\nType=Application\nName={nome}\nExec=AppRun\nIcon={slug}\nTerminal=false\nCategories=Utility;\n'
    )
    fs = Path(t) / 'fs.sqfs'
    subprocess.run(
        ['mksquashfs', str(ad), str(fs), '-root-owned', '-noappend', '-comp', 'zstd', '-quiet'],
        check=True, stdout=subprocess.DEVNULL,
    )
    out = Path(saida)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(rt + fs.read_bytes())
    out.chmod(0o755)
print(saida, Path(saida).stat().st_size, 'bytes')
