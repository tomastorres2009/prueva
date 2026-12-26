#!/bin/sh
# Entrega una actualizacion a las PC que ya tienen Onda: entrega.sh "Que trae, en una frase" CLAVE.pem
# Los archivos van en la rama «entregas» (siempre una sola version, sin historia) y la linea firmada, en main/actualizacion/estable.
# La linea cambia de ultima, y solo si lo que quedo en internet se descarga bien y la firma es la de Onda.
set -e
N=$1; K=$2; D=$(cd "$(dirname "$0")/.." && pwd); V=$(cat "$D/config/includes.chroot_after_packages/usr/share/onda/version"); R=$(git -C "$D" remote get-url origin); U=${R%.git}; G=${U#*github.com/}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
[ -n "$N" ] && [ -f "$K" ] || { echo 'Va: entrega.sh "Que trae" CLAVE.pem'; exit 2; }
P=$D/config/includes.chroot_after_packages/usr/share/onda/firma.pub; openssl pkey -in "$K" -pubout | cmp -s - "$P" || { echo "Esa clave no es la de Onda"; exit 1; }
[ -z "$(git -C "$D" status --porcelain)" ] || { echo "Hay cambios sin guardar"; exit 1; }
cp -r "$D" "$T/pc"; B=https://raw.githubusercontent.com/$G/entregas/$V
python3 "$T/pc/herramientas/publica.py" "$V" "$N" "$K" "$B" "$T/s"
mkdir -p "$T/e/$V"; mv "$T/s"/*.tar.xz "$T/s"/*.deb "$T/e/$V/"; cd "$T/e"; git init -q -b entregas; echo "Archivos de la actualizacion $V de Onda. La linea que los ofrece, firmada, esta en main/actualizacion/estable." > LEEME.md
git add -A; git -c user.name=Onda -c user.email=noreply@frecuencia.org commit -qm "Onda $V"; git push -qf "$R" entregas
for f in "$V"/*; do for i in 1 2 3 4 5 6; do curl -fsSL "https://raw.githubusercontent.com/$G/entregas/$f" -o "$T/b" && cmp -s "$T/b" "$f" && break; [ $i = 6 ] && { echo "No se descarga bien: $f"; exit 1; }; sleep 20; done; echo "bien $f"; done
git clone -q --depth 1 -b main "$R" "$T/m"; mkdir -p "$T/m/actualizacion"; cp "$T/s/estable" "$T/m/actualizacion/estable"; cd "$T/m"; git add -A; git -c user.name=Onda -c user.email=noreply@frecuencia.org commit -qm "Onda $V"; git push -q origin main; echo "Entregada la $V"
