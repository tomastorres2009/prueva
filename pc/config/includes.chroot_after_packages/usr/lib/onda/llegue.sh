#!/bin/sh
# El escritorio llego y aguanto: el arranque salio bien. Si fue con el modo seguro, deja la cuenta en uno para que
# baste un solo tropiezo del modo normal, y no dos, para volver aqui.
G=/boot/grub/grubenv; [ -s "$G" ] || exit 0
while :; do
  p=$(pgrep -xo plasmashell) && sleep 25 && [ "$(pgrep -xo plasmashell)" = "$p" ] && break
  sleep 5
done
if grep -q 'onda\.seguro=' /proc/cmdline; then grub-editenv "$G" set onda_intentos=1; else grub-editenv "$G" unset onda_intentos; fi
sync -f "$G"
