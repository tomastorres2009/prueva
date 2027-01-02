#!/bin/bash
# Pone Onda de nuevo sin tocar los archivos de nadie. Corre desde la USB o desde el instalador sin USB, con la Onda del disco apagada.
#   reinstala.sh busca          las Onda que hay en los discos: particion, version, personas, GB de ellas y GB libres, separados por tabulador
#   reinstala.sh cifradas       las particiones con clave que siguen cerradas
#   reinstala.sh abre PARTICION la abre con la clave que llega por la entrada
#   reinstala.sh va PARTICION   la pone de nuevo. Va diciendo «porcentaje frase»; al final 100, o «MAL frase» y todo queda como estaba
# El sistema viejo no se borra: se aparta en /.onda-antes, y recien se va cuando la nueva Onda lleva dias encendiendo bien (llegue.sh).
# Si algo falla o se corta la luz, vuelve a su lugar. Casi todo son mudanzas dentro del mismo disco; lo unico que se borra son esas carpetas apartadas.
export PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive
readonly T=/tmp/calamares-root-onda          # con este nombre, los pasos del instalador (nucleo, arranque, tienda) la encuentran solos
readonly V=$T/.onda-antes F=$T/.onda-fallida REG=/var/log/onda-reinstala.log
GRUPOS='cdrom floppy sudo audio dip video plugdev netdev lpadmin scanner bluetooth docker kvm dialout'      # los mismos de instalador.py
N=; CUADRO=${ONDA_CUADRO:-/run/live/medium/live/filesystem.squashfs}
QUEDA=(home .onda-antes .onda-fallida lost+found timeshift swapfile swap crypto_keyfile.bin)      # lo unico que no se mueve
tipo() { blkid -o value -s TYPE "$1" 2>/dev/null; }
di() { echo "$1 $2"; echo "$(date +%T) $1 $2" >>"$REG"; }
esonda() { grep -qs '^NAME="Onda"' "$1/usr/lib/os-release"; }
monta() { local o=$1 t; t=$(tipo "$2"); mkdir -p "$T"; [ "$t" = btrfs ] && o="$o,subvol=@"; mount -o "$o" "$2" "$T" 2>>"$REG" && { [ "$t" != btrfs ] || mount -o "$1,subvol=@home" "$2" "$T/home" 2>>"$REG" || true; }; }
desmonta() { local d; findmnt -Rrno TARGET "$T" 2>/dev/null | sort -r | while read -r d; do case "$1:$d" in "dentro:$T"|"dentro:$T/home") ;; *) umount "$d" 2>>"$REG" || umount -l "$d" 2>>"$REG" ;; esac; done; }
suelta() { [ -n "$N" ] && { umount "$N"; rmdir "$N"; } 2>/dev/null; desmonta todo; rmdir "$T" 2>/dev/null; true; }
fijo() { local x; for x in "${QUEDA[@]}"; do [ "$1" = "$x" ] && return 0; done; return 1; }
muda() { # todo lo del sistema, de una carpeta a otra del mismo disco
  local f n; for f in "$1"/* "$1"/.[!.]*; do n=${f##*/}; [ -e "$f" ] || [ -L "$f" ] || continue; fijo "$n" || [ "$n" = .a-medias ] || mv "$f" "$2/" || return 1; done; }
# Vuelve todo a como estaba: lo nuevo se aparta, lo viejo regresa, y solo entonces se borra lo apartado
deshace() {
  [ -e "$V/.a-medias" ] || return 0
  desmonta dentro; findmnt -Rrno TARGET "$T" | grep -vqx -e "$T" -e "$T/home" && return 1      # con algo montado adentro no se mueve nada
  mkdir -p "$F" && muda "$T" "$F" && muda "$V" "$T" || return 1
  sync; rm -f /tmp/calamares-root-onda/.onda-antes/.a-medias; rmdir "$V" 2>/dev/null; rm -rf --one-file-system /tmp/calamares-root-onda/.onda-fallida; sync; }
mal() { trap - EXIT; if deshace; then suelta; echo "MAL $1"; else suelta; echo "MAL $1. El sistema quedó a medias, pero tus archivos están bien: vuelve a tocar Reinstalar"; fi; echo "MAL $1" >>"$REG"; exit 1; }

busca() {
  lsblk -lnpo NAME | sort -u | while read -r d; do
    case "$(tipo "$d")" in ext4|btrfs) ;; *) continue ;; esac; findmnt -S "$d" >/dev/null && continue
    monta ro "$d" || continue
    r=$T; [ -e "$V/.a-medias" ] && r=$V      # una reinstalacion que se corto: tambien sirve, vuelve a empezar
    if esonda "$r"; then
      g=$(awk -F: '$3>=1000 && $3<60000 {print $1}' "$r/etc/passwd" | paste -sd,); v=$(sed -n 's/^PRETTY_NAME="Onda \([0-9.]*\).*/\1/p' "$r/usr/lib/os-release")
      u=$(du -sx --block-size=1G "$T/home" 2>/dev/null | cut -f1); l=$(df --output=avail -BG "$T" | tail -1 | tr -dc 0-9); printf '%s\t%s\t%s\t%s\t%s\n' "$d" "${v:-?}" "$g" "${u:-0}" "$l"
    fi; suelta
  done; }

va() {
  local d=$1 pide hay x u e n i
  [ "$(id -u)" = 0 ] || { echo "MAL Hace falta ser administrador"; exit 1; }
  [ -b "$d" ] || { echo "MAL Esa partición no existe"; exit 1; }
  [ -e "$CUADRO" ] || { echo "MAL Esto se hace encendiendo desde el instalador de Onda"; exit 1; }
  : >"$REG"; di 1 "Revisando el disco"; findmnt -S "$d" >/dev/null && { echo "MAL Esa partición está en uso"; exit 1; }
  case "$(tipo "$d")" in ext4) e2fsck -fp "$d" >>"$REG" 2>&1; [ $? -lt 4 ] || { echo "MAL El disco tiene errores. Revísalo antes con «Onda para reparar»"; exit 1; } ;; esac
  monta rw,noatime "$d" || { echo "MAL No pude abrir esa partición"; exit 1; }
  trap 'mal "Se interrumpió"' EXIT; trap 'exit 1' INT TERM HUP
  deshace || mal "Quedó algo a medias de antes"
  esonda "$T" || mal "Ahí no hay una Onda"
  [ -d "$V" ] && mv "$V" "$F" && rm -rf --one-file-system /tmp/calamares-root-onda/.onda-fallida       # la de una reinstalacion vieja que ya salio bien
  N=$(mktemp -d); mount -o ro,loop "$CUADRO" "$N" 2>>"$REG" || mal "No pude abrir el sistema nuevo"; esonda "$N" || mal "El instalador no trae Onda"
  # Lo nuevo tiene que caber al lado de lo viejo
  pide=$(cat "${CUADRO%/*}/filesystem.size" 2>/dev/null || du -sxB1 "$N" | cut -f1); hay=$(df --output=avail -B1 "$T" | tail -1)
  [ "$hay" -gt $((pide + ${ONDA_SOBRA:-1500000000})) ] || mal "Hacen falta $(((pide + 1500000000) / 1000000000)) GB libres y hay $((hay / 1000000000)). Libera espacio y prueba otra vez"

  di 3 "Apartando el sistema viejo"; mkdir "$V" && : >"$V/.a-medias" && sync || mal "No pude escribir en el disco"
  muda "$T" "$V" || mal "No pude apartar el sistema viejo"; sync
  di 5 "Copiando Onda"
  rsync -aHAXS --exclude='/home/*' --info=progress2 --no-inc-recursive "$N/" "$T/" 2>>"$REG" | tr '\r' '\n' | awk '{for(i=1;i<=NF;i++) if ($i ~ /%$/) {p=int(5+$i*0.6); if (p!=u) {print p " Copiando Onda"; fflush(); u=p}}}'
  [ "${PIPESTATUS[0]}" = 0 ] || mal "No terminó de copiarse"
  umount "$N"; rmdir "$N"; N=

  di 66 "Devolviendo tu usuario y tus redes"
  # Las personas, con su clave y su numero: asi sus archivos siguen siendo suyos
  for x in passwd shadow group gshadow; do [ -e "$V/etc/$x" ] || mal "Al sistema viejo le falta /etc/$x"; done
  for u in $(awk -F: '$3>=1000 && $3<60000 {print $1}' "$V/etc/passwd"); do
    for x in passwd shadow; do sed -i "/^$u:/d" "$T/etc/$x"; grep "^$u:" "$V/etc/$x" >>"$T/etc/$x"; done
    e=$(awk -F: -v u="$u" '$1==u {print $7}' "$V/etc/passwd"); [ -x "$T$e" ] || sed -i "s#^\($u:.*:\)[^:]*\$#\1/bin/bash#" "$T/etc/passwd"
    awk -F: -v g="$(awk -F: -v u="$u" '$1==u {print $4}' "$V/etc/passwd")" '$3==g' "$V/etc/group" | while IFS=: read -r n _ i _; do grep -q "^$n:" "$T/etc/group" || { echo "$n:x:$i:" >>"$T/etc/group"; echo "$n:!::" >>"$T/etc/gshadow"; }; done
    for x in $(awk -F: -v u="$u" '{n=split($4,m,","); for(i=1;i<=n;i++) if (m[i]==u) print $1}' "$V/etc/group") $GRUPOS; do
      grep -q "^$x:" "$T/etc/group" && chroot "$T" gpasswd -a "$u" "$x" >>"$REG" 2>&1; done
  done
  grep -q '^root:[!*]' "$V/etc/shadow" || { sed -i '/^root:/d' "$T/etc/shadow"; grep '^root:' "$V/etc/shadow" >>"$T/etc/shadow"; }
  # Lo de esta PC: discos, nombre, teclado, hora, redes, aparatos enlazados, impresoras, la llave del arranque seguro
  for x in etc/fstab etc/crypttab etc/hostname etc/hosts etc/machine-id etc/adjtime etc/timezone etc/localtime etc/default/locale etc/default/keyboard etc/X11/xorg.conf.d/00-keyboard.conf etc/vconsole.conf \
    etc/NetworkManager/system-connections var/lib/bluetooth etc/cups/printers.conf etc/cups/ppd etc/initramfs-tools/conf.d etc/cryptsetup-initramfs/conf-hook etc/ssh var/lib/shim-signed var/lib/AccountsService; do
    if [ -e "$V/$x" ] || [ -L "$V/$x" ]; then mkdir -p "$T/$(dirname "$x")"; cp -a "$V/$x" "$T/$(dirname "$x")/" 2>>"$REG"; fi; done
  for x in "$V"/var/lib/dkms/mok.*; do [ -e "$x" ] && { mkdir -p "$T/var/lib/dkms"; cp -a "$x" "$T/var/lib/dkms/"; }; done
  x=$(grep -s '^GRUB_ENABLE_CRYPTODISK=' "$V/etc/default/grub") && ! grep -q '^GRUB_ENABLE_CRYPTODISK=' "$T/etc/default/grub" && echo "$x" >>"$T/etc/default/grub"
  # Discos cifrados por el instalador de antes: su llave entraba al arranque con una pieza que ya no viene; ahora entra por el camino normal
  if [ -e "$T/crypto_keyfile.bin" ] && [ -e "$T/etc/crypttab" ]; then sed -i 's#,keyscript=/bin/cat#,initramfs#' "$T/etc/crypttab"; printf 'KEYFILE_PATTERN="/crypto_keyfile.bin"\n' >"$T/etc/cryptsetup-initramfs/conf-hook"; printf 'UMASK=0077\n' >"$T/etc/initramfs-tools/conf.d/initramfs-permissions"; fi
  x=$(grep -so 'cryptdevice=[^ "]*' "$V/etc/default/grub" | head -1); [ -n "$x" ] && sed -i "s#^GRUB_CMDLINE_LINUX=\"#&$x #" "$T/etc/default/grub"
  # Las demas apps no se pueden pasar: queda la lista
  chroot "$T" dpkg-query --admindir=/.onda-antes/var/lib/dpkg -W -f '${db:Status-Status} ${Package}\n' 2>/dev/null | sed -n 's/^installed //p' | sort -u >/tmp/onda-antes; chroot "$T" dpkg-query -W -f '${Package}\n' | sort -u >/tmp/onda-ahora
  awk '/^Package:/{p=$2} /^Auto-Installed: 1/{print p}' "$V/var/lib/apt/extended_states" 2>/dev/null | sort -u >/tmp/onda-solos; mkdir -p "$T/var/lib/onda"
  comm -23 /tmp/onda-antes /tmp/onda-ahora | comm -23 - /tmp/onda-solos | grep -v '^linux-\|^lib\|^grub' >"$T/var/lib/onda/apps-antes"; [ -s "$T/var/lib/onda/apps-antes" ] && echo "APPS $(head -40 "$T/var/lib/onda/apps-antes" | paste -sd' ')"

  di 72 "Preparando el encendido"
  for x in dev proc sys; do mkdir -p "$T/$x"; mount --rbind "/$x" "$T/$x" && mount --make-rslave "$T/$x" || mal "No pude preparar el encendido"; done; mkdir -p "$T/run" "$T/tmp"; mount -t tmpfs run "$T/run"; chmod 1777 "$T/tmp"
  if grep -q '[[:space:]]/boot/efi[[:space:]]' "$T/etc/fstab"; then mkdir -p "$T/boot/efi"; chroot "$T" mount /boot/efi 2>>"$REG" || mal "No pude abrir la partición de arranque"; fi
  sh "$T/usr/lib/onda/nucleo.sh" instala >>"$REG" 2>&1
  di 80 "Quitando lo que solo usa el instalador"
  chroot "$T" apt-get -y --no-download purge $(chroot "$T" dpkg-query -W -f '${db:Status-Status} ${Package}\n' 'live-*' calamares calamares-settings-debian 2>/dev/null | sed -n 's/^installed //p') >>"$REG" 2>&1 || mal "No pude quitar las piezas del instalador"
  di 86 "Rehaciendo el encendido"
  chroot "$T" update-initramfs -u -k all >>"$REG" 2>&1 || mal "No pude armar el arranque"
  if [ -d /sys/firmware/efi/efivars ] && mountpoint -q "$T/boot/efi"; then chroot "$T" grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=Onda --recheck >>"$REG" 2>&1 || mal "No pude poner el arranque"
  else x=$(lsblk -no PKNAME "$d" | head -1); chroot "$T" grub-install --target=i386-pc --recheck "/dev/$x" >>"$REG" 2>&1 || mal "No pude poner el arranque"; fi
  sed -i 's/^#GRUB_DISABLE_OS_PROBER=false/GRUB_DISABLE_OS_PROBER=false/' "$T/etc/default/grub"; chroot "$T" update-grub >>"$REG" 2>&1 || mal "No pude armar el menú de encendido"
  printf 'deb http://deb.debian.org/debian trixie main non-free-firmware\ndeb http://deb.debian.org/debian trixie-updates main non-free-firmware\ndeb http://security.debian.org/debian-security/ trixie-security main non-free-firmware\ndeb http://deb.debian.org/debian trixie-backports main non-free-firmware\n' >"$T/etc/apt/sources.list"; rm -f "$T/etc/apt/sources.list.d/base.list" "$T/etc/apt/sources.list.d/debian-live-media.list"
  # Lo que pesa se muda entero y de ultimo, sin copiar: las apps de la tienda, las de Android y los contenedores. Lo de fabrica va a lo apartado
  for x in var/lib/flatpak var/lib/waydroid var/lib/docker var/lib/containerd; do [ -d "$V/$x" ] || continue; if [ -d "$T/$x" ]; then mv "$T/$x" "$V/${x##*/}.de-fabrica" || continue; fi; mkdir -p "$T/$(dirname "$x")"; mv "$V/$x" "$T/$x"; done
  di 97 "Guardando"
  # Desde aca es la buena: se quita la marca, y lo viejo queda solo por si acaso
  rm -f /tmp/calamares-root-onda/.onda-antes/.a-medias; touch "$V"; cp "$REG" "$T/var/log/" 2>/dev/null; sync; trap - EXIT; suelta; di 100 "Lista. Tus archivos siguen en su lugar"; }

cifradas() { lsblk -lnpo NAME | sort -u | while read -r d; do [ "$(tipo "$d")" = crypto_LUKS ] && [ -z "$(lsblk -lnpo NAME "$d" | sed 1d)" ] && echo "$d"; done; true; }
# Con el nombre que le puso el instalador: asi el arranque la reconoce
abre() { cryptsetup open "$1" "luks-$(blkid -o value -s UUID "$1")" - ; }
case "${1:-}" in busca) busca ;; cifradas) cifradas ;; abre) [ $# = 2 ] && abre "$2" || exit 2 ;; va) [ $# = 2 ] && va "$2" || exit 2 ;; *) sed -n '2,8s/^# \{0,1\}//p' "$0"; exit 2 ;; esac
