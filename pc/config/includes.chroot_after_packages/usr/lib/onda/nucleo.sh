#!/bin/sh
# El segundo nucleo de Onda.  nucleo.sh pon                 lo pasa de donde viene guardado a /boot (al instalar)
#                             nucleo.sh usa estable|nuevo|juegos   cual enciende primero
#                             nucleo.sh cuales              los que hay, uno por linea: rama version
export PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8
D=/usr/lib/onda/nucleo
rama() { case "$1" in *xanmod*) echo juegos;; 6.12.*) echo estable;; *) echo nuevo;; esac; }
cual() { ls /boot/vmlinuz-* 2>/dev/null | sed 's/.*vmlinuz-//' | sort -V | while read -r v; do [ "$(rama "$v")" = "$1" ] && echo "$v"; done | tail -1; }
case "${1:-}" in
instala)
  # Lo llama el instalador desde afuera: se busca donde quedo montado el sistema nuevo. Si algo falla, primera.py lo intenta al encender.
  r=$(findmnt -rno TARGET | grep -E '^/tmp/calamares-root-[^/]*$' | head -1); [ -n "$r" ] && { chroot "$r" /usr/lib/onda/equipos.py pon; chroot "$r" /usr/lib/onda/nucleo.sh pon instalando; }; exit 0 ;;
pon)
  modo=${2:-}
  set -- "$D"/vmlinuz-*; [ -e "$1" ] || exit 0; v=${1##*/vmlinuz-}
  [ "$(df --output=avail -m /boot | tail -1)" -gt 300 ] || { echo "Falta espacio en /boot"; exit 0; }
  for f in config System.map; do cp "$D/$f-$v" /boot/ 2>/dev/null; done
  # El arranque se arma antes de poner el nucleo: si se corta la luz aca, el menu no ofrece uno a medias
  cp "$1" "/boot/.vmlinuz-$v" && mv "/boot/.vmlinuz-$v" "/boot/vmlinuz-$v" && update-initramfs -c -k "$v" && [ -s "/boot/initrd.img-$v" ] && sync || { rm -f "/boot/vmlinuz-$v" "/boot/initrd.img-$v"; echo "No se pudo poner el nucleo $v"; exit 0; }
  rm -f "$D"/vmlinuz-* "$D"/config-* "$D"/System.map-*; rmdir "$D" 2>/dev/null
  [ "$modo" = instalando ] || update-grub >/dev/null 2>&1; echo "Nucleo $v listo" ;;
usa)
  case "${2:-}" in estable|nuevo|juegos) ;; *) exit 2;; esac
  v=$(cual "$2"); [ -n "$v" ] && [ -s "/boot/initrd.img-$v" ] || { echo "Ese nucleo no esta"; exit 1; }
  mkdir -p /etc/onda; echo "$2" > /etc/onda/nucleo; update-grub >/dev/null 2>&1 || exit 1; echo "$v" ;;
cuales) for r in estable nuevo juegos; do v=$(cual $r); [ -n "$v" ] && echo "$r $v"; done; exit 0 ;;
*) exit 2 ;;
esac
