#!/bin/sh
# Lo que se ve al elegir «Onda para reparar» en el menu de encendido. Antes pedia la clave de root, que en Onda no existe, y ahi se acababa todo.
# Nada de esto borra archivos de la persona. La consola pide usuario y clave, como siempre.
export TERM=linux LC_ALL=C.UTF-8 PATH=/usr/sbin:/usr/bin:/sbin:/bin DEBIAN_FRONTEND=noninteractive
export NEWT_COLORS='root=white,magenta window=white,black border=brightmagenta,black title=brightmagenta,black textbox=white,black button=black,red actbutton=black,brightred compactbutton=white,black listbox=white,black actlistbox=black,brightmagenta sellistbox=brightmagenta,black actsellistbox=black,brightmagenta'
mount -o remount,rw / 2>/dev/null; plymouth quit 2>/dev/null; dmesg -n 1 2>/dev/null; chvt 1 2>/dev/null
setfont /usr/share/consolefonts/Lat15-TerminusBold28x14.psf.gz 2>/dev/null   # letra grande: en 1080p la de siempre no se lee
printf '\033]P52A1430\033]PDFF6A4D\033]P1FF6A4D\033]P9FF6A4D'; clear       # los colores de Onda
T="Reparar Onda"
elige() { whiptail --title "$T" "$@" 3>&1 1>&2 2>&3; }
dice() { whiptail --title "$T" --ok-button "Listo" --msgbox "$1" 12 70; }
espera() { whiptail --title "$T" --infobox "$1" 8 70; }
gente() { getent passwd | awk -F: '$3>=1000 && $3<60000 {print $1":"$6}'; }
while :; do
  q=$(elige --ok-button "Elegir" --cancel-button "Reiniciar" --menu "Tus archivos no se tocan. ¿Qué hacemos?" 19 74 9 \
    seguir "Encender Onda como siempre" terminar "Terminar una actualización que quedó a medias" volver "Volver el sistema a un día en que funcionaba" \
    ajustes "Dejar la pantalla y el escritorio como nuevos" menu "Rehacer el menú de encendido" disco "Revisar el disco al volver a encender" \
    fallas "Ver qué falló la última vez" consola "Abrir una consola (pide tu usuario y tu clave)" apagar "Apagar") || q=reiniciar
  case "$q" in
  seguir) clear; systemctl --no-block default; exit 0 ;;
  terminar) espera "Terminando. Puede tardar varios minutos, no apagues la PC."
    if dpkg --force-confdef --force-confold --configure -a >/var/log/onda-reparar.log 2>&1 && apt-get -y -f --no-download --no-remove install >>/var/log/onda-reparar.log 2>&1; then dice "Todo quedó completo."; else dice "No se pudo terminar. Prueba con «volver»."; fi ;;
  volver) set --; for p in $(ls -1 /timeshift/snapshots 2>/dev/null | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}_[0-9-]{8}$' | sort -r | head -8); do set -- "$@" "$p" "$(printf '%s' "$p" | sed 's/^\(....\)-\(..\)-\(..\)_\(..\)-\(..\).*/Día \3 del \2 de \1, a las \4:\5/')"; done
    if [ $# = 0 ]; then dice "Todavía no hay ningún punto guardado."; continue; fi
    p=$(elige --ok-button "Volver a este" --cancel-button "Mejor no" --menu "El sistema y las apps vuelven a ese día. Tus archivos se quedan como están." 18 70 8 "$@") || continue
    espera "Volviendo. No apagues la PC."; if /usr/lib/onda/puntos.py vuelve "$p" >/var/log/onda-reparar.log 2>&1; then dice "Listo. Ahora reinicia."; else dice "No se pudo volver a ese punto. Prueba con otro."; fi ;;
  ajustes) gente | while IFS=: read -r u c; do [ -d "$c" ] || continue; mkdir -p "$c/.config/onda"; echo nuevos > "$c/.config/onda/estreno"; chown "$u:" "$c/.config" "$c/.config/onda" "$c/.config/onda/estreno"; done; dice "Al entrar quedan como recién instalados. Los de antes se guardan, y se vuelve a ellos en Ajustes, General." ;;
  menu) espera "Un momento."; if update-grub >/var/log/onda-reparar.log 2>&1; then dice "El menú de encendido quedó rehecho."; else dice "No se pudo rehacer el menú."; fi ;;
  disco) r=$(findmnt -no SOURCE /); if tune2fs -C 100 -c 50 "$r" >/dev/null 2>&1; then dice "La próxima vez que enciendas se revisa el disco. Puede tardar unos minutos."; else dice "Este disco no se puede revisar así."; fi ;;
  fallas) journalctl -b -1 -p 3 -o cat --no-pager 2>/dev/null | tail -60 > /run/onda-fallas; [ -s /run/onda-fallas ] || echo "No hay fallas anotadas." > /run/onda-fallas; whiptail --title "$T" --ok-button "Listo" --scrolltext --textbox /run/onda-fallas 22 76 ;;
  consola) clear; /bin/login; clear ;;
  apagar) systemctl --no-block poweroff; exit 0 ;;
  *) systemctl --no-block reboot; exit 0 ;;
  esac
done
