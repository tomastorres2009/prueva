#!/bin/sh
# Si la PC se apago a mitad de una actualizacion, la termina antes de abrir el escritorio.
# Se mira solo lo que quedo a medias: `dpkg --audit` tambien avisa de cosas viejas que esto no arregla
# y entonces cada encendido seria mas lento.
amedias() { dpkg-query -W -f='${db:Status-Status}\n' 2>/dev/null | grep -qE '^(unpacked|half-configured|half-installed|triggers-awaited|triggers-pending)$'; }
amedias || [ -n "$(ls -A /var/lib/dpkg/updates 2>/dev/null)" ] || exit 0
export DEBIAN_FRONTEND=noninteractive
plymouth display-message --text="Terminando una actualización que quedó a medias…" 2>/dev/null
dpkg --force-confdef --force-confold --configure -a
# --no-remove: antes de quitar un programa para "arreglar", mejor dejarlo y avisar.
amedias && apt-get -y -f --no-download --no-remove -o Dpkg::Options::=--force-confold install
if amedias; then echo "Quedaron paquetes a medias"; exit 1; fi
exit 0
