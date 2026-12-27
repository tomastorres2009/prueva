#!/bin/sh
# compila la isla dentro de un Debian 13 con las cabeceras de Qt y KDE: isla.sh RAIZ_DEBIAN CARPETA_SALIDA
set -e
D=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$1/isla"; cp "$D"/fuentes/isla/* "$1/isla/"; mkdir -p "$1/apps"; cp "$D"/fuentes/apps/Glifo.qml "$D"/fuentes/apps/Esmerilado.qml "$1/apps/"
chroot "$1" sh -c 'cd /isla && cmake -B b -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >c.log 2>&1 || { tail -20 c.log; exit 1; }; make -C b -j2 && make -C b install DESTDIR=/isla/pq'
mkdir -p "$2"; cp -r "$1/isla/pq/." "$2/"
