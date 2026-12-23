#!/bin/sh
# Compila los efectos y la isla y arma sus .deb: paquetes.sh RAIZ_DEBIAN
# RAIZ_DEBIAN es un Debian 13 con build-essential, cmake, extra-cmake-modules, kwin-dev, liblayershellqtinterface-dev...
set -e
R=$1; D=$(cd "$(dirname "$0")/.." && pwd); S=$D/config/packages.chroot; mkdir -p "$S"; V=0.4
traer() { [ -d "$R/fx-$1" ] || git clone -q --branch "$3" --depth 1 "https://github.com/$2" "$R/fx-$1"; }
traer vidrio taj-ny/kwin-effects-forceblur v1.3.6
[ -e "$R/fx-vidrio/.onda" ] || { (cd "$R/fx-vidrio" && git apply "$D/fuentes/vidrio/onda-lente.patch"); touch "$R/fx-vidrio/.onda"; }
traer esquinas matinlotfali/KDE-Rounded-Corners v0.7.2
mkdir -p "$R/fx-isla"; cp "$D"/fuentes/isla/* "$R/fx-isla/"
armar() { # nombre depende descripcion carpetas...
  n=$1; dep=$2; des=$3; shift 3; rm -rf "$R/deb-$n"; mkdir -p "$R/deb-$n/DEBIAN"
  for c in "$@"; do chroot "$R" sh -ec "cd /fx-$c; cmake -B b -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >/dev/null; make -C b -j$(nproc) 2>&1 | grep -E ' error |\*\*\*' && exit 1; make -C b install/strip DESTDIR=/deb-$n >/dev/null"; done
  printf 'Package: %s\nVersion: %s\nArchitecture: amd64\nMaintainer: Tomas Torres <noreply@frecuencia.org>\nSection: kde\nPriority: optional\nDepends: %s\nDescription: %s\n' "$n" "$V" "$dep" "$des" > "$R/deb-$n/DEBIAN/control"
  dpkg-deb --root-owner-group -Zxz -b "$R/deb-$n" "$S/${n}_${V}_amd64.deb"; }
armar onda-vidrio "kwin-common (>= 4:6.3), kwin-common (<< 4:6.4)" "Vidrio y esquinas redondas de Onda para KWin" vidrio esquinas
armar onda-isla "libqt6quick6, libkf6windowsystem6, liblayershellqtinterface6, qml6-module-qtquick, qml6-module-qtquick-shapes, qml6-module-qtquick-effects" "Isla flotante de Onda" isla
