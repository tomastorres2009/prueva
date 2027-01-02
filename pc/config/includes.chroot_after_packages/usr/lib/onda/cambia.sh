#!/bin/sh
# Cambios de sistema que pide la Bienvenida, con clave (pkexec). Solo acepta estas palabras fijas.
# Imprime «fase: texto» para que la ventana cuente lo que pasa.
set -u
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8 PATH=/usr/sbin:/usr/bin:/sbin:/bin
apt() { apt-get -y -o DPkg::Lock::Timeout=120 "$@"; }
falla() { echo "error: $1"; exit 1; }
# Un nucleo sin el driver de NVIDIA dejaria la pantalla en negro.
sin_nvidia() { { dpkg -s nvidia-open || dpkg -s nvidia-kernel-dkms; } >/dev/null 2>&1 && ! find "/lib/modules/$1" \( -name 'nvidia.ko*' -o -name 'nvidia-current.ko*' \) 2>/dev/null | grep -q .; }
# Le pide a la placa que acepte la llave de esta PC, con el numero que la persona va a escribir en la pantalla azul. Esa pantalla dura
# diez segundos de fabrica y, si nadie toca nada, el pedido se pierde: aca espera lo que haga falta.
pide_llave() {
  t=$(mktemp) || return 1; mokutil --generate-hash="$1" > "$t" 2>/dev/null && mokutil --import /var/lib/dkms/mok.pub --hash-file "$t" >/dev/null 2>&1; r=$?; rm -f "$t"
  mokutil --timeout -1 >/dev/null 2>&1; return $r
}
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
  /usr/lib/onda/nucleo.sh usa juegos >/dev/null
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
  apt-mark manual "linux-image-$viejo" >/dev/null 2>&1; /usr/lib/onda/nucleo.sh usa nuevo >/dev/null || falla "Quedó instalado, pero no pude ponerlo de primero"
  echo "listo: Núcleo $v instalado. Se usa la próxima vez que enciendas" ;;
usa-estable|usa-nuevo|usa-juegos)
  echo "fase: Cambiando el menú de encendido"; v=$(/usr/lib/onda/nucleo.sh usa "${1#usa-}") || falla "Ese núcleo no está instalado"
  echo "listo: Se usa el núcleo $v la próxima vez que enciendas" ;;
brillo-otro)
  # Quien maneja la luz de la pantalla lo decide el nucleo. Cada vez se pasa al siguiente modo; despues del ultimo, como venia.
  [ -d /run/live ] && falla "Primero instala Onda"; F=/etc/default/grub.d/zy-onda-brillo.cfg; echo "fase: Cambiando quién maneja la luz"
  case "$(sed -n 's/.*acpi_backlight=\([a-z_]*\).*/\1/p' "$F" 2>/dev/null)" in "") n=native; k=1;; native) n=nvidia_wmi_ec; k=2;; nvidia_wmi_ec) n=video; k=3;; video) n=vendor; k=4;; *) n=;; esac
  if [ -n "$n" ]; then mkdir -p /etc/default/grub.d; printf '# Onda: «El brillo no cambia». Se puede borrar.\nGRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT acpi_backlight=%s"\n' "$n" > "$F"; else rm -f "$F"; fi
  update-grub >/dev/null 2>&1 || { rm -f "$F"; falla "No pude cambiar el menú de encendido"; }
  if [ -n "$n" ]; then echo "listo: Reinicia para probar la forma $k de 4"; else echo "listo: Probé las cuatro. Al reiniciar queda como venía"; fi ;;
nvidia-anterior)
  # GTX 900, GTX 10 y MX: NVIDIA las dejo fuera de sus controladores nuevos. El ultimo que Debian prepara para ellas es el 550, y va con el nucleo estable.
  [ -d /run/live ] && falla "Primero instala Onda"; [ "$(/usr/lib/onda/grafica.py familia)" = media ] || falla "Tu gráfica no necesita ese controlador"
  L=/var/log/onda-nvidia.log; S=/etc/apt/sources.list.d; F=$S/onda-nvidia-anterior.list; Q=/etc/apt/preferences.d/onda-nvidia-anterior; k=$(ls /lib/modules | grep '^6\.12\.' | sort -V | tail -1)
  [ -n "$k" ] && [ -d "/lib/modules/$k/build" ] || falla "Falta el núcleo estable"; [ "$(df --output=avail -m / | tail -1)" -gt 3000 ] || falla "Falta espacio: hacen falta 3 GB"
  deshaz() { rm -f "$F" "$Q"; [ -e $S/nvidia.list.onda ] && mv $S/nvidia.list.onda $S/nvidia.list; apt update >/dev/null 2>&1; }
  echo "fase: Buscando el controlador"; echo "deb https://deb.debian.org/debian trixie contrib non-free" > "$F"; [ -e $S/nvidia.list ] && mv $S/nvidia.list $S/nvidia.list.onda
  # Sin «:any» la regla no alcanza a las de 32 bits, que son las de Steam
  printf 'Package: *nvidia*:any libxnvctrl0:any libcuda*:any libnvcuvid1:any libnvoptix1:any\nPin: release o=Debian\nPin-Priority: 1001\n\nPackage: firmware-nvidia-graphics\nPin: release n=trixie-backports\nPin-Priority: 1002\n' > "$Q"; apt update >"$L" 2>&1 || { deshaz; falla "No hay internet"; }
  P="nvidia-driver nvidia-kernel-dkms nvidia-driver-libs:i386 nvidia-vulkan-icd nvidia-settings libnvidia-encode1 libnvcuvid1 nvidia-opencl-icd"
  # Primero se baja todo: si se corta internet, no se ha tocado nada
  # shellcheck disable=SC2086
  echo "fase: Bajando el controlador 550"; apt install --allow-downgrades --download-only $P >>"$L" 2>&1 || { deshaz; falla "No se pudo bajar. No cambié nada"; }
  echo "fase: Quitando el que trae Onda"; v=$(dpkg-query -W -f '${db:Status-Abbrev} ${binary:Package}\n' '*nvidia*' 2>/dev/null | awk '$1!="un" && $2!~/^firmware-nvidia-graphics/{print $2}')
  # shellcheck disable=SC2086
  [ -n "$v" ] && apt purge $v >>"$L" 2>&1
  # Solo para el nucleo estable: con el nuevo no compila, y un nucleo que falla deja a medias todo el paquete
  mkdir -p /etc/dkms; echo 'BUILD_EXCLUSIVE_KERNEL="^6\.12\."' > /etc/dkms/nvidia-current.conf
  # shellcheck disable=SC2086
  echo "fase: Armando el controlador, tarda unos minutos"; apt install --allow-downgrades $P >>"$L" 2>&1
  case "$(modinfo -k "$k" -F version nvidia-current 2>/dev/null)" in 550.*) r=0;; *) r=1;; esac      # Debian lo llama asi
  dpkg-query -W -f '${Status}' nvidia-driver 2>/dev/null | grep -q 'ok installed' || r=1
  # A medias no se deja: en cada encendido lo volveria a armar antes de mostrar la entrada, y eso son minutos en negro
  [ $r -eq 0 ] || { apt purge nvidia-kernel-dkms nvidia-kernel-support nvidia-driver >>"$L" 2>&1; rm -f /etc/dkms/nvidia-current.conf; deshaz; falla "No se pudo armar. Sigues con el controlador libre, que ya funciona"; }
  printf 'options nvidia-drm modeset=1 fbdev=1\noptions nvidia-current-drm modeset=1 fbdev=1\n' > /etc/modprobe.d/onda-nvidia.conf; /usr/lib/onda/nucleo.sh usa estable >/dev/null 2>&1; update-initramfs -u -k "$k" >>"$L" 2>&1
  echo "listo: Controlador 550 instalado. Reinicia para usarlo" ;;
firma-nvidia)
  # Secure Boot solo deja entrar drivers firmados. Se crea una llave propia de esta PC (la que venia es igual en todas las copias de Onda),
  # se firman con ella y se pide a la placa que la acepte. La persona lo confirma al encender, con el numero que sale aca.
  command -v mokutil >/dev/null || falla "Falta mokutil"; [ -d /run/live ] && falla "Primero instala Onda"
  L=/var/log/onda-firma.log; echo "fase: Creando la llave de esta PC"; cd /var/lib/dkms || falla "No encontré los drivers"
  [ -e .onda-propia ] || { mv -f mok.key mok.key.vieja 2>/dev/null; mv -f mok.pub mok.pub.vieja 2>/dev/null; dkms generate_mok >"$L" 2>&1 && [ -s mok.key ] || { mv -f mok.key.vieja mok.key; mv -f mok.pub.vieja mok.pub; falla "No pude crear la llave"; }; rm -f mok.key.vieja mok.pub.vieja; chmod 600 mok.key; : > .onda-propia; }
  for k in $(ls /lib/modules); do [ -e "/boot/vmlinuz-$k" ] || continue; echo "fase: Firmando los drivers del núcleo ${k%%+*}, tarda unos minutos"
    dkms status 2>/dev/null | sed -n 's#^\([^/]*\)/\([^,]*\), .*#\1/\2#p' | sort -u | while read -r m; do dkms build "$m" -k "$k" --force >>"$L" 2>&1 && dkms install "$m" -k "$k" --force >>"$L" 2>&1; done
    f=$(modinfo -k "$k" -n nvidia 2>/dev/null || modinfo -k "$k" -n nvidia-current 2>/dev/null) && [ -n "$(modinfo -F sig_id "$f" 2>/dev/null)" ] || falla "No se pudieron firmar. No cambié la placa"
    update-initramfs -u -k "$k" >>"$L" 2>&1; done
  P=$(tr -dc 1-9 < /dev/urandom | head -c 8); pide_llave "$P" || falla "La placa no aceptó la llave. Apaga Secure Boot en la BIOS"
  mkdir -p /etc/onda; printf '%s\n' "$P" > /etc/onda/numero-firma; chmod 644 /etc/onda/numero-firma; rm -f /var/lib/onda/firma-veces
  echo "listo: Anota este número: $P. Reinicia y en la pantalla azul elige Enroll MOK, Continue, Yes, y escríbelo" ;;
firma-repite)
  # En cada encendido, si quedo un numero sin usar: o la placa ya acepto la llave, y se olvida; o se siguio de largo, y se vuelve a pedir.
  N=/etc/onda/numero-firma; K=/var/lib/dkms/mok.pub; [ -s "$N" ] && [ -s "$K" ] && command -v mokutil >/dev/null || exit 0
  case "$(mokutil --test-key "$K" 2>/dev/null)" in *"already enrolled"*) rm -f "$N";; *"not enrolled"*)
    # Con Secure Boot apagado ya no hace falta, y tampoco se insiste mas de dos veces: cada pedido frena el encendido en la pantalla azul.
    v=$(cat /var/lib/onda/firma-veces 2>/dev/null || echo 0); mkdir -p /var/lib/onda
    if [ "$v" -lt 2 ] && mokutil --sb-state 2>/dev/null | grep -q enabled; then pide_llave "$(cat "$N")" && echo $((v + 1)) > /var/lib/onda/firma-veces; else rm -f "$N"; fi ;;
  esac; exit 0 ;;
quita-oficina) apt purge 'libreoffice-*' >/dev/null 2>&1 || falla "No se pudo quitar"; echo "listo: LibreOffice quitado" ;;
quita-programar) apt purge docker.io docker-cli docker-compose openjdk-21-jdk-headless esptool postgresql-client code >/dev/null 2>&1 || falla "No se pudo quitar"; echo "listo: Herramientas de programar quitadas" ;;
quita-firefox) apt purge firefox-esr 'firefox-esr-l10n-*' >/dev/null 2>&1 || falla "No se pudo quitar"; echo "listo: Firefox quitado" ;;
quita-voz) rm -rf /usr/share/onda/voz /usr/lib/onda/voz; echo "listo: Voz de Esparki quitada" ;;
*) falla "Orden desconocida" ;;
esac
