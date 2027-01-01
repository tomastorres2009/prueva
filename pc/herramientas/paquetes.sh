#!/bin/sh
# Compila los efectos y la isla y arma sus .deb: paquetes.sh RAIZ_DEBIAN
# RAIZ_DEBIAN es un Debian 13 con build-essential, cmake, extra-cmake-modules, kwin-dev, liblayershellqtinterface-dev...
set -e
R=$1; D=$(cd "$(dirname "$0")/.." && pwd); S=$D/config/packages.chroot; mkdir -p "$S"; V=$(cat "$D/config/includes.chroot_after_packages/usr/share/onda/version")   # la misma version en todo
traer() { [ -d "$R/fx-$1" ] || git clone -q --branch "$3" --depth 1 "https://github.com/$2" "$R/fx-$1"; }
traer vidrio taj-ny/kwin-effects-forceblur v1.3.6
[ -e "$R/fx-vidrio/.onda" ] || { (cd "$R/fx-vidrio" && git apply "$D/fuentes/vidrio/onda-lente.patch"); touch "$R/fx-vidrio/.onda"; }
traer esquinas matinlotfali/KDE-Rounded-Corners v0.7.2
python3 "$D/herramientas/busca.py" "$D/config/includes.chroot_after_packages/usr/share/onda/busca.json"   # las paginas de cada app, para el buscador
# Se preparan aparte y solo pasan los archivos que cambiaron: asi no se compila todo otra vez por un detalle
for p in isla apps dedos graba marco; do mkdir -p "$R/fx-$p" "$R/de-$p"; find "$R/de-$p" "$R/fx-$p" -maxdepth 1 -type f -newermt @0 | while read -r f; do case "$f" in "$R/de-"*) rm -f "$f";; *) [ -e "$D/fuentes/$p/${f##*/}" ] || rm -f "$f";; esac; done; cp "$D"/fuentes/$p/* "$R/de-$p/"; done
python3 "$D/config/includes.chroot_after_packages/usr/lib/onda/colores_claro.py" "$R/de-apps"   # cada color, con su par claro
for p in isla apps dedos graba marco; do for f in "$R/de-$p"/*; do cmp -s "$f" "$R/fx-$p/${f##*/}" || cp "$f" "$R/fx-$p/"; done; done
mkdir -p "$R/apps"; cp "$D"/fuentes/apps/Glifo.qml "$D"/fuentes/apps/Esmerilado.qml "$R/apps/"   # la isla usa los mismos dibujos
armar() { # nombre depende descripcion carpetas...
  n=$1; dep=$2; des=$3; shift 3; rm -rf "$R/deb-$n"; mkdir -p "$R/deb-$n/DEBIAN"
  for c in "$@"; do chroot "$R" sh -ec "cd /fx-$c; cmake -B b -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >/dev/null; make -C b -j$(nproc) 2>&1 | grep -E ' error |\*\*\*' && exit 1; make -C b install/strip DESTDIR=/deb-$n >/dev/null"; done
  printf 'Package: %s\nVersion: %s\nArchitecture: amd64\nMaintainer: Tomas Torres <noreply@frecuencia.org>\nSection: kde\nPriority: optional\nDepends: %s\nDescription: %s\n' "$n" "$V" "$dep" "$des" > "$R/deb-$n/DEBIAN/control"
  dpkg-deb --root-owner-group -Zxz -b "$R/deb-$n" "$S/${n}_${V}_amd64.deb"; }
armar onda-vidrio "kwin-common (>= 4:6.3), kwin-common (<< 4:6.4)" "Vidrio, esquinas redondas, botones de ventana y gestos de Onda para KWin" vidrio esquinas dedos marco
armar onda-isla "libqt6quick6, libkf6windowsystem6, liblayershellqtinterface6, qml6-module-qtquick, qml6-module-qtquick-shapes, qml6-module-qtquick-effects, libkpipewirerecord6, libqt6waylandclient6, ffmpeg, pipewire-bin, wl-clipboard" "Isla flotante de Onda, capturas y grabación de pantalla" isla graba
armar onda-ajustes "libqt6quick6, libkf6configcore6, libkf6windowsystem6, qml6-module-qtquick, qml6-module-qtquick-layouts, qml6-module-qtquick-window, qml6-module-qtquick-effects, qml6-module-qtquick-dialogs, qml6-module-qtmultimedia, plasma-nm, plasma-pa, powerdevil, bluedevil, plasma-workspace, xdg-utils" "Ajustes, Defensa, Esparki, Compartir, Internet y Bienvenida de Onda" apps
