#!/bin/sh
# El escritorio llego y aguanto: el arranque salio bien. Si fue con el modo seguro, deja la cuenta en uno para que
# baste un solo tropiezo del modo normal, y no dos, para volver aqui.
[ "$1" = ya ] || /usr/lib/onda/cambia.sh firma-repite
G=/boot/grub/onda.env; [ "$(stat -c %s "$G" 2>/dev/null)" = 1024 ] || exit 0
[ "$1" = ya ] || while :; do
  p=$(pgrep -xo plasmashell) && sleep 25 && [ "$(pgrep -xo plasmashell)" = "$p" ] && break
  sleep 5
done
# Lo que quedo apartado de una reinstalacion se va cuando la nueva Onda ya lleva tres dias encendiendo bien
if [ -d /.onda-antes ] && [ ! -e /.onda-antes/.a-medias ] && [ -n "$(find /.onda-antes -maxdepth 0 -mtime +3)" ]; then nice -n 19 ionice -c 3 rm -rf --one-file-system /.onda-antes & fi
rm -f /var/lib/onda/no-llego; find /var/lib/onda -maxdepth 1 -name ya-volvi -mmin +1440 -delete 2>/dev/null
T=$(mktemp) || exit 1; trap 'rm -f "$T"' EXIT; cp "$G" "$T"
if grep -q 'onda\.seguro=' /proc/cmdline; then grub-editenv "$T" set onda_intentos=1; else grub-editenv "$T" unset onda_intentos; fi
# En su mismo lugar del disco: grub-editenv lo escribiria en otro y GRUB podria leer el viejo tras un corte (ver 06_onda).
[ "$(stat -c %s "$T")" = 1024 ] && dd if="$T" of="$G" bs=1024 count=1 conv=notrunc,fsync status=none
