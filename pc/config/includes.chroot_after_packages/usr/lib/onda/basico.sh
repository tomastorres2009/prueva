#!/bin/sh
# Prepara la pantalla para los arranques de rescate (onda.seguro en la linea del nucleo), antes de que salga la entrada.
#  1 = sin NVIDIA: que nadie abra las librerias de NVIDIA, que sin su modulo se caen y tumban a X.
#  2 = graficos basicos: ademas no hay controlador DRM, y sin el Wayland no abre. Se entra por X11, dibujando con el procesador.
n=$(sed -n 's/.*onda\.seguro=\([0-9]\).*/\1/p' /proc/cmdline)
# Sin pedirlo nadie: si ninguna grafica consiguio su controlador (por ejemplo, una PC que solo tiene NVIDIA, con Secure Boot prendido),
# Wayland no puede abrir y quedaria todo negro. Se espera un momento a que aparezca y, si no, se entra con graficos basicos.
# Lo mismo con «sin NVIDIA» en una PC que no tiene otra: ahi ese rescate solo sirve si termina en los basicos.
if [ "$n" != 2 ]; then
  hay=no; k=0; while [ $hay = no ] && [ $k -lt 60 ]; do for c in /dev/dri/card*; do [ -e "$c" ] && hay=si; done; [ $hay = si ] && break; [ $k = 5 ] && udevadm settle -t 8; sleep 0.2; k=$((k + 1)); done
  [ $hay = si ] && [ -z "$n" ] && exit 0
  if [ $hay = no ]; then n=2; mkdir -p /run/onda; : > /run/onda/sin-grafica; fi
fi
mkdir -p /run/onda/x11 /run/onda/nada
{ echo __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json; echo __GLX_VENDOR_LIBRARY_NAME=mesa; [ "$n" = 2 ] && echo LIBGL_ALWAYS_SOFTWARE=1; } > /run/onda/basico.env
[ "$n" = 2 ] || exit 0
# Sin controlador DRM, el sistema solo da por buena la pantalla simple del arranque (fb0) si la linea del nucleo dice nomodeset. Si se llega
# aca solo, no lo dice: la sesion quedaria «sin pantalla» y SDDM esperaria para siempre, todo negro. Se le avisa a mano.
if [ "$(busctl get-property org.freedesktop.login1 /org/freedesktop/login1/seat/seat0 org.freedesktop.login1.Seat CanGraphical 2>/dev/null)" != "b true" ]; then
  mkdir -p /run/udev/rules.d
  printf '%s\n' 'SUBSYSTEM=="graphics", KERNEL=="fb[0-9]*", TAG+="seat", TAG+="master-of-seat"' 'SUBSYSTEM=="pci", ATTR{class}=="0x03*", TAG+="seat", TAG+="master-of-seat"' > /run/udev/rules.d/72-onda-basico.rules
  udevadm control --reload; udevadm trigger --action=add --subsystem-match=graphics; udevadm trigger --action=add --subsystem-match=pci --attr-match=class='0x03*'; udevadm settle -t 8
fi
# Con los dos nombres: SDDM recuerda «plasma» de la ultima vez, y tiene que encontrar esta y no la de Wayland.
for s in plasma plasmax11; do cp /usr/share/xsessions/plasmax11.desktop /run/onda/x11/$s.desktop; done
printf '[X11]\nSessionDir=/run/onda/x11\n[Wayland]\nSessionDir=/run/onda/nada\n[General]\nDisplayServer=x11\n' > /run/onda/sddm.conf
exit 0
