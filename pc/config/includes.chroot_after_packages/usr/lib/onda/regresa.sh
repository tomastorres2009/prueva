#!/bin/sh
# Ultimo recurso: si ni con graficos basicos se llega al escritorio y hubo cambios despues del ultimo punto, vuelve solo a ese punto.
# Solo pasa en el quinto intento seguido sin escritorio; con uno solo que llegue, onda-llegue borra la marca.
M=/var/lib/onda/no-llego; mkdir -p /var/lib/onda
grep -q 'onda\.seguro=2' /proc/cmdline || exit 0
[ -e "$M" ] || { touch "$M"; sync -f "$M"; exit 0; }
[ ! -e /var/lib/onda/ya-volvi ] || exit 0       # una sola vez: si volver no lo arreglo, el problema es otro
p=$(ls -1 /timeshift/snapshots 2>/dev/null | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}_[0-9-]{8}$' | tail -1); [ -n "$p" ] || exit 0
[ /var/lib/dpkg/status -nt "/timeshift/snapshots/$p/info.json" ] || exit 0
rm -f "$M"
plymouth display-message --text="Volviendo a como estaba antes de la última actualización" 2>/dev/null
/usr/lib/onda/puntos.py vuelve "$p"; r=$?
mkdir -p /var/lib/onda; echo "$p" > /var/lib/onda/ya-volvi       # despues: volver deja la carpeta como estaba en el punto
[ $r = 0 ] && { /usr/lib/onda/llegue.sh ya; sync; systemctl --no-block reboot; }
exit 0
