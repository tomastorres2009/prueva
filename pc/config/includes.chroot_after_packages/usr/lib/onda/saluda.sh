#!/bin/sh
# Abre la Bienvenida la primera vez que la persona entra. Va aparte del acceso: ahi systemd cambia los signos $ y dejaba un archivo llamado «$f» en la carpeta personal.
f="${XDG_CONFIG_HOME:-$HOME/.config}/onda-bienvenida-vista"; viejo="$HOME/\$f"
if [ -f "$viejo" ] && [ ! -s "$viejo" ]; then rm -f -- "$viejo"; mkdir -p "${f%/*}"; touch "$f"; fi
[ -e "$f" ] && exit 0
sleep 6; mkdir -p "${f%/*}"; touch "$f"; exec onda-bienvenida
