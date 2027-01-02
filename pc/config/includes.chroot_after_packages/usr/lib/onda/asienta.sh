#!/bin/sh
# Pone en su sitio lo que Onda cambia de otros programas. Lo corren el armado de la imagen y cada actualizacion: se puede repetir sin daño.
set -e
V=$(cat /usr/share/onda/version)
sed -i "s/^PRETTY_NAME=.*/PRETTY_NAME=\"Onda $V (basado en Debian 13)\"/; s/^VERSION=.*/VERSION=\"$V (trixie)\"/" /usr/lib/os-release
# Pantalla de bloqueo propia. El original queda al lado y KDE lo usa si la nuestra fallara al cargar.
K=/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen/LockScreenUi.qml
[ -e "$K.kde" ] || dpkg-divert --quiet --local --rename --divert "$K.kde" --add "$K"
cp /usr/share/onda/bloqueo/*.qml "${K%/*}/"
# Lo copiado lo maneja el Portapapeles de Onda; el de KDE haría lo mismo dos veces (y con el mismo atajo).
C=/usr/share/plasma/plasmoids/org.kde.plasma.clipboard/metadata.json
[ ! -e "$C" ] || dpkg-divert --quiet --local --rename --divert /usr/share/onda/clipboard.json.kde --add "$C"
# Windows + E, Windows + Esc y Windows + punto son de Archivos, Tareas y Emojis: los programas de KDE que hacen lo mismo no los agarran
for k in org.kde.dolphin org.kde.plasma-systemmonitor org.kde.plasma.emojier; do
  A=/usr/share/kglobalaccel/$k.desktop; [ ! -e "$A" ] && [ ! -L "$A" ] || dpkg-divert --list "$A" | grep -q . || dpkg-divert --quiet --local --rename --divert "/usr/share/onda/atajos-kde/$k.desktop" --add "$A"
done
# Frecuencia: su acceso es onda-frecuencia.desktop; el que trae el paquete se aparta para que no salga dos veces.
F=/usr/share/applications/frecuencia.desktop
dpkg-divert --list "$F" | grep -q . || dpkg-divert --quiet --local --rename --divert /usr/share/onda/frecuencia.desktop.paquete --add "$F"
# Nombres claros. La copia va en /usr/local, así las actualizaciones no la pisan.
python3 /usr/share/onda/nombres.py
# El dock: una copia de la barra de tareas con los cambios de Onda.
python3 -I /usr/lib/onda/dock.py pon
[ -f /usr/local/share/plasma/plasmoids/org.kde.plasma.taskmanager/contents/ui/OndaDock.qml ] || { echo "falta el dock"; exit 1; }
[ -f /usr/local/share/plasma/plasmoids/org.kde.plasma.private.systemtray/onda ] || { echo "falta la bandeja"; exit 1; }
# Las piezas de la barra y los menus, listas para claro y oscuro (las apps ya vienen convertidas)
python3 -I /usr/lib/onda/colores_claro.py /usr/share/plasma/plasmoids/org.onda.cajon /usr/share/plasma/plasmoids/org.onda.estado /usr/share/plasma/plasmoids/org.onda.hora /usr/share/plasma/plasmoids/org.onda.clima
# Los comandos de Windows en la terminal, tambien para quien ya tenia su propia configuracion
for f in /etc/zsh/zshrc /etc/bash.bashrc; do [ ! -f $f ] || grep -q onda/terminal $f || printf '\n# Onda: los comandos de Windows\n[ ! -r /usr/share/onda/terminal/dos.sh ] || . /usr/share/onda/terminal/dos.sh\n' >> $f; done
# Traductor sin internet
sh /usr/lib/onda/traductor.sh /
# Fotos: quitar fondos, borrar cosas y escanear
sh /usr/lib/onda/fotos_ia.sh /
gtk-update-icon-cache -qf /usr/share/icons/hicolor || true
# Steam: su instalador, con la ventana de Onda que cuenta cuanto falta
[ ! -e /usr/games/steam.distrib ] || install -m 755 /usr/lib/onda/steam-en-espanol /usr/games/steam
# La pantalla de entrada: acepta el PIN, y avisa a la sesion si la persona ya escribio su clave (ver entra.sh)
P=/etc/pam.d/sddm; if [ -f $P ]; then
  grep -q onda/entro.env $P || printf '\n# Onda: la sesion nace abierta, porque la clave ya se escribio aca\nsession optional        pam_env.so envfile=/etc/onda/entro.env\n' >> $P
  grep -q onda/pin.py $P || sed -i '0,/^@include common-auth/s//# Onda: el PIN o el patron\nauth    sufficient      pam_exec.so quiet expose_authtok \/usr\/bin\/python3 -I \/usr\/lib\/onda\/pin.py pam\n@include common-auth/' $P
fi
P=/etc/pam.d/passwd; [ ! -f $P ] || grep -q onda/codigos.py $P || sed -i '0,/^[^#]/s//# Onda: con la proteccion con codigos puesta, tambien por aqui hace falta el codigo y la hora\npassword        requisite       pam_exec.so quiet stdout \/usr\/bin\/python3 -I \/usr\/lib\/onda\/codigos.py pam\n&/' $P
P=/etc/pam.d/sddm-autologin; [ ! -f $P ] || grep -q onda/solo.env $P || printf '\n# Onda: solo si la persona pidio entrar sin clave\nsession optional        pam_env.so envfile=/run/onda/solo.env\n' >> $P
for u in onda-entra onda-quieta onda-pin.socket onda-guardia onda-primera onda-llegue onda-arregla onda-basico onda-puntos.timer onda-notebook onda-duerme onda-nueva.timer onda-android; do systemctl enable -q $u; done
for g in 10_linux 30_os-prober 30_uefi-firmware; do [ ! -f /usr/lib/onda/grub/$g.original ] || install -m 755 /usr/lib/onda/grub/en-espanol /etc/grub.d/$g; done
# La pantalla de carga viaja dentro del arranque: si cambio, hay que meterla de nuevo. Solo entonces, porque tarda.
if [ -d /run/systemd/system ] && [ ! -d /run/live ] && [ -x /usr/sbin/update-initramfs ]; then
  /usr/lib/onda/encendido.py rehace >/dev/null 2>&1 || true      # lo que la persona eligio va encima de lo que trae la version
  h=$(cat /usr/share/plymouth/themes/onda/* | sha256sum | cut -c1-32)
  [ "$(cat /var/lib/onda/carga 2>/dev/null)" = "$h" ] || { update-initramfs -u -k all >/dev/null 2>&1 && mkdir -p /var/lib/onda && echo "$h" > /var/lib/onda/carga; } || true
fi
[ ! -d /run/systemd/system ] || { systemctl daemon-reload; [ ! -x /usr/sbin/update-grub ] || update-grub >/dev/null 2>&1 || true; }
# Android: su red pasa por el cortafuegos solo desde su propia puerta
if [ -x /usr/bin/waydroid ]; then
  ufw allow in on waydroid0 to any port 53 >/dev/null 2>&1 || true; ufw allow in on waydroid0 to any port 67 proto udp >/dev/null 2>&1 || true
  ufw route allow in on waydroid0 >/dev/null 2>&1 || true
fi
# Ver la PC en el celular: su puerta, solo para la red de la casa (y solo contesta mientras este prendido)
for r in 10.0.0.0/8 172.16.0.0/12 192.168.0.0/16; do ufw allow proto tcp from $r to any port 47801 >/dev/null 2>&1 || true; done
# Al conectar una memoria avisa la isla: el cuadro de discos de KDE sigue en la bandeja, pero no se abre solo encima de todo
D=/usr/share/plasma/plasmoids/org.kde.plasma.devicenotifier/contents/config/main.xml
[ ! -f $D ] || sed -i '/name="popupOnNewDevice"/,/<\/entry>/s/<default>true/<default>false/' $D
# El antivirus duerme hasta que haya algo que revisar. Con este renglon, cada lista nueva de virus lo despertaba para nada (1 GB de memoria).
[ ! -f /etc/clamav/freshclam.conf ] || sed -i 's/^NotifyClamd/# Onda: &/' /etc/clamav/freshclam.conf
# Al entrar no prende lo que casi nadie usa: cuida.py llama al del celular si hay uno enlazado, y al de accesibilidad si esta puesto. Juntos eran 160 MB.
for u in app-org.kde.xwaylandvideobridge@autostart app-org.kde.kdeconnect.daemon@autostart app-kaccess@autostart plasma-kaccess; do systemctl --global mask "$u.service" >/dev/null 2>&1 || true; done
# El icono del celular de KDE en la bandeja tambien lo prendia, y el celular ya esta en el menu de inicio de Onda. La bandeja guarda los iconos que una vez tuvo
# y los vuelve a cargar aunque ya no se ofrezcan: por eso queda uno vacio, que no llama a nadie.
D=/usr/local/share/plasma/plasmoids/org.kde.kdeconnect
if [ -f /usr/share/plasma/plasmoids/org.kde.kdeconnect/metadata.json ]; then
  rm -rf $D; mkdir -p $D/contents/ui; sed '/"X-Plasma-NotificationArea":/d;/"EnabledByDefault":/d' /usr/share/plasma/plasmoids/org.kde.kdeconnect/metadata.json > $D/metadata.json
  printf 'import QtQuick\nimport org.kde.plasma.plasmoid\nimport org.kde.plasma.core as PlasmaCore\nPlasmoidItem { Plasmoid.status: PlasmaCore.Types.HiddenStatus }\n' > $D/contents/ui/main.qml
fi
# Backports estaba anotado dos veces (en la lista principal y en las de Android y firmware): apt avisaba con 120 renglones en cada actualizacion
L=/etc/apt/sources.list.d; [ ! -f /etc/apt/sources.list ] || [ ! -f $L/onda-android.list ] || [ ! -f $L/onda-firmware.list ] || sed -i '/^deb [^ ]* trixie-backports main non-free-firmware$/d' /etc/apt/sources.list
