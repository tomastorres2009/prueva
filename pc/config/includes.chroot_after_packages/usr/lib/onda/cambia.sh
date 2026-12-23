#!/bin/sh
# Cambios de sistema que pide la Bienvenida, con clave (pkexec). Solo acepta estas palabras fijas.
# Imprime «fase: texto» para que la ventana cuente lo que pasa.
set -u
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8 PATH=/usr/sbin:/usr/bin:/sbin:/bin
apt() { apt-get -y -o DPkg::Lock::Timeout=120 "$@"; }
falla() { echo "error: $1"; exit 1; }
# Un nucleo sin el driver de NVIDIA dejaria la pantalla en negro.
sin_nvidia() { dpkg -s nvidia-open >/dev/null 2>&1 && ! find "/lib/modules/$1" -name 'nvidia.ko*' 2>/dev/null | grep -q .; }
case "${1:-}" in
nucleo-juegos)
  # Al deshacer, el repositorio se deja vacio (inactivo) en vez de borrarse.
  L=/var/log/onda-nucleo.log; F=/etc/apt/sources.list.d/onda-xanmod.list; C=/usr/share/keyrings/xanmod.asc
  lista() { dpkg-query -W -f '${db:Status-Abbrev} ${binary:Package}\n' | awk '$1=="ii"{print $2}'; }
  apaga() { : > "$F"; apt update >/dev/null 2>&1; }
  grep -qw avx2 /proc/cpuinfo || falla "Tu procesador no sirve para este núcleo"
  [ "$(df --output=avail -m /boot | tail -1)" -gt 600 ] || falla "Falta espacio en /boot"
  echo "fase: Buscando XanMod"; curl -fsSL -m 60 -o "$C" https://dl.xanmod.org/archive.key || falla "No hay internet"
  # Se confia en esta llave y en ninguna otra.
  [ "$(gpg --show-keys --with-colons "$C" 2>/dev/null | grep -c '^pub')" = 1 ] && gpg --show-keys --with-colons "$C" 2>/dev/null | grep -q "^fpr:.*D38D7D1DA1349567ADED882D86F7D09EE734E623" || falla "La firma de XanMod cambió. No instalé nada"
  chmod 644 "$C"; echo "deb [signed-by=$C] https://deb.xanmod.org trixie main" > "$F"; apt update >/dev/null 2>&1
  echo "fase: Instalando y armando los drivers"; antes=$(lista)
  # XanMod se compila con Clang y el driver de NVIDIA necesita el mismo compilador, asi que va antes.
  apt install clang lld llvm >"$L" 2>&1 || { apaga; falla "No se pudo bajar el compilador"; }
  apt install linux-xanmod-lts-x64v3 >>"$L" 2>&1; r=$?
  v=$(dpkg-query -W -f '${Depends}' linux-xanmod-lts-x64v3 2>/dev/null | grep -o 'linux-image-[0-9][^ ,]*' | head -1 | sed 's/linux-image-//')
  if [ $r -ne 0 ] || [ -z "$v" ] || sin_nvidia "$v"; then
    echo "fase: No va con tu driver, dejando todo como estaba"
    if [ -n "$v" ] && [ "$v" != "$(uname -r)" ]; then apt purge linux-xanmod-lts-x64v3 "linux-image-$v" "linux-headers-$v" >>"$L" 2>&1; fi
    # Se va exactamente lo que llego ahora, ni un paquete mas.
    nuevos=$(lista | grep -vxF "$antes"); if [ -n "$nuevos" ]; then apt purge $nuevos >>"$L" 2>&1; fi
    apaga; falla "XanMod todavía no va con tu driver de NVIDIA. No cambié nada"
  fi
  echo "listo: XanMod $v instalado. Se usa la próxima vez que enciendas" ;;
mesa-nueva)
  L=/var/log/onda-mesa.log; F=/etc/apt/sources.list.d/onda-mesa.list
  echo "deb https://deb.debian.org/debian trixie-backports main" > "$F"
  echo "fase: Buscando Mesa"; apt update >/dev/null 2>&1 || { rm -f "$F"; falla "No hay internet"; }
  l=$(dpkg-query -W -f '${source:Package} ${binary:Package}\n' | awk '$1=="mesa"{print $2}')
  echo "fase: Actualizando la gráfica AMD e Intel"
  # shellcheck disable=SC2086
  if ! apt install -t trixie-backports --no-remove $l >"$L" 2>&1; then rm -f "$F"; apt update >/dev/null 2>&1; apt -f install >>"$L" 2>&1; falla "No se pudo sin quitar otras cosas. No cambié nada"; fi
  echo "listo: Mesa al día. Reinicia cuando puedas" ;;
nucleo-nuevo)
  cual() { dpkg-query -W -f '${Depends}' linux-image-amd64 2>/dev/null | grep -o 'linux-image-[0-9][^ ,]*' | head -1 | sed 's/linux-image-//'; }
  viejo=$(cual); [ -n "$viejo" ] || falla "No reconocí el núcleo actual"
  libre=$(df --output=avail -m /boot | tail -1); [ "$libre" -gt 600 ] || falla "Falta espacio en /boot"
  echo "deb https://deb.debian.org/debian trixie-backports main non-free-firmware" > /etc/apt/sources.list.d/onda-nucleo.list
  # Sin esto, backports solo se usa para lo que se pida a mano: aca se permite que el nucleo siga al dia.
  printf 'Package: linux-image-amd64 linux-headers-amd64 linux-base-amd64 linux-modules-amd64\nPin: release n=trixie-backports\nPin-Priority: 500\n' > /etc/apt/preferences.d/onda-nucleo
  echo "fase: Buscando el núcleo"; apt update >/dev/null 2>&1 || falla "No hay internet"
  echo "fase: Instalando el núcleo y armando los drivers"
  apt install -t trixie-backports linux-image-amd64 linux-headers-amd64 >/var/log/onda-nucleo.log 2>&1; r=$?
  v=$(cual); [ "$v" != "$viejo" ] || r=1
  if sin_nvidia "$v"; then r=1; fi
  if [ $r -ne 0 ]; then
    echo "fase: No es compatible con tu driver, dejando todo como estaba"
    rm -f /etc/apt/sources.list.d/onda-nucleo.list /etc/apt/preferences.d/onda-nucleo
    # Solo se quita el nuevo; nunca el que habia ni el que esta corriendo.
    if [ "$v" != "$viejo" ] && [ "$v" != "$(uname -r)" ]; then
      apt purge "linux-image-$v" "linux-headers-$v" linux-image-amd64 linux-headers-amd64 >>/var/log/onda-nucleo.log 2>&1
      apt update >/dev/null 2>&1; apt install linux-image-amd64 linux-headers-amd64 >>/var/log/onda-nucleo.log 2>&1
    else apt update >/dev/null 2>&1; fi
    [ -e "/boot/vmlinuz-$viejo" ] || falla "Revisa el núcleo antes de reiniciar"
    [ "$v" = "$viejo" ] && falla "No se pudo bajar el núcleo. No cambié nada"
    falla "El núcleo nuevo todavía no va con tu driver de NVIDIA. No cambié nada"
  fi
  echo "listo: Núcleo $v instalado. Se usa la próxima vez que enciendas" ;;
quita-oficina) apt purge 'libreoffice-*' >/dev/null 2>&1 || falla "No se pudo quitar"; echo "listo: LibreOffice quitado" ;;
quita-programar) apt purge docker.io docker-cli docker-compose openjdk-21-jdk-headless esptool postgresql-client code >/dev/null 2>&1 || falla "No se pudo quitar"; echo "listo: Herramientas de programar quitadas" ;;
quita-firefox) apt purge firefox-esr firefox-esr-l10n-es-ar >/dev/null 2>&1 || falla "No se pudo quitar"; echo "listo: Firefox quitado" ;;
quita-voz) rm -rf /usr/share/onda/voz /usr/lib/onda/voz; echo "listo: Voz de Esparki quitada" ;;
*) falla "Orden desconocida" ;;
esac
