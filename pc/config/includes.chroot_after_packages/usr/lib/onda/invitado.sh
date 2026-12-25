#!/bin/sh
# Modo invitado: una cuenta sin clave cuya carpeta nace vacia en cada entrada y se borra al salir. invitado.sh si | no | limpia
set -u; U=invitado; C=/home/$U
limpia() {      # solo toca la carpeta del invitado, y nunca con su sesion abierta
  loginctl list-sessions --no-legend 2>/dev/null | awk '{print $3}' | grep -qx $U && [ "${1:-}" != ya ] && return 0
  [ -d "$C" ] && [ ! -L "$C" ] && find "$C" -xdev -mindepth 1 -delete 2>/dev/null
  cp -aT /etc/skel "$C" 2>/dev/null; touch "$C/.config/onda-bienvenida-vista"; chown -Rh $U:$U "$C"; chmod 700 "$C"; find /tmp /var/tmp -xdev -user $U -delete 2>/dev/null; return 0
}
case "${1:-}" in
si)
  if ! id $U >/dev/null 2>&1; then useradd -m -s /bin/bash -c Invitado -G audio,video,plugdev,netdev $U || exit 1; fi
  passwd -d $U >/dev/null; n=$(id -u $U)
  # Solo por la pantalla de entrada: sin clave no sirve por la red ni para ser administrador
  gpasswd -d $U sudo >/dev/null 2>&1
  d="/etc/systemd/system/user@$n.service.d"; mkdir -p "$d"
  printf '[Service]\nExecStartPre=+/usr/lib/onda/invitado.sh limpia ya\nExecStopPost=+/usr/lib/onda/invitado.sh limpia ya\n' > "$d/onda.conf"
  systemctl daemon-reload; limpia ;;
no)
  id $U >/dev/null 2>&1 || exit 0; n=$(id -u $U); loginctl terminate-user $U 2>/dev/null
  rm -f "/etc/systemd/system/user@$n.service.d/onda.conf"; rmdir "/etc/systemd/system/user@$n.service.d" 2>/dev/null
  systemctl daemon-reload; userdel -r $U 2>/dev/null; id $U >/dev/null 2>&1 && exit 1; exit 0 ;;
limpia) id $U >/dev/null 2>&1 && limpia "${2:-}" ;;
*) exit 2 ;;
esac
