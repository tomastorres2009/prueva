#!/bin/sh
# Prepara la pantalla para los arranques de rescate (onda.seguro en la linea del nucleo), antes de que salga la entrada.
#  1 = sin NVIDIA: que nadie abra las librerias de NVIDIA, que sin su modulo se caen y tumban a X.
#  2 = graficos basicos: ademas no hay controlador DRM, y sin el Wayland no abre. Se entra por X11, dibujando con el procesador.
n=$(sed -n 's/.*onda\.seguro=\([0-9]\).*/\1/p' /proc/cmdline); [ -n "$n" ] || exit 0
mkdir -p /run/onda/x11 /run/onda/nada
{ echo __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json; echo __GLX_VENDOR_LIBRARY_NAME=mesa; [ "$n" = 2 ] && echo LIBGL_ALWAYS_SOFTWARE=1; } > /run/onda/basico.env
[ "$n" = 2 ] || exit 0
# Con los dos nombres: SDDM recuerda «plasma» de la ultima vez, y tiene que encontrar esta y no la de Wayland.
for s in plasma plasmax11; do cp /usr/share/xsessions/plasmax11.desktop /run/onda/x11/$s.desktop; done
printf '[X11]\nSessionDir=/run/onda/x11\n[Wayland]\nSessionDir=/run/onda/nada\n[General]\nDisplayServer=x11\n' > /run/onda/sddm.conf
exit 0
