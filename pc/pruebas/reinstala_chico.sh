#!/bin/bash
# La reinstalacion con dos Onda chiquitas en un archivo: bien, con una falla, con un corte de luz y sin espacio. Necesita /srv/reins (nuevo, viejo, n.squashfs)
R=$(cd "$(dirname "$0")/../config/includes.chroot_after_packages/usr/lib/onda" && pwd)/reinstala.sh; cd /srv/reins || exit 1; M=/srv/reins/mira; MAL=0
va() { if [ "$2" = 0 ]; then echo "BIEN $1"; else echo "MAL  $1"; MAL=$((MAL+1)); fi; }
disco() { rm -f /srv/reins/d.img; truncate -s "${1:-1500M}" d.img; mkfs.ext4 -qF d.img; L=$(losetup -f --show d.img); mkdir -p $M; mount $L $M; rsync -aH viejo/ $M/; (cd $M; find . -path ./lost+found -prune -o -printf '%p %M %U %G %l\n' | sort) > antes.txt; umount $M; }
fuera() { losetup -d $L; }
export ONDA_CUADRO=/srv/reins/n.squashfs ONDA_SOBRA=50000000
echo "--- normal"; disco; bash $R busca | tee b.txt; grep -q "^$L	0.20	tomas,ana	" b.txt; va "la encuentra, con quien la usa" $?
bash $R va $L | tee s.txt | grep -v Copiando; tail -1 s.txt | grep -q '^100 '; va "termina" $?; grep -c Copiando s.txt; mount $L $M
[ "$(cat $M/home/tomas/Documentos/tarea.txt)" = "mi tarea" ] && [ "$(stat -c %U:%u $M/home/tomas/Documentos/tarea.txt | cut -d: -f2)" = 1000 ]; va "los archivos siguen, y son de la misma persona" $?
[ "$(cat $M/etc/cual)" = nuevo ] && grep -q 0.21 $M/usr/lib/os-release && [ -x $M/usr/bin/apt-get ]; va "el sistema es el nuevo" $?
grep -q '^tomas:x:1000:1000:' $M/etc/passwd && [ "$(grep ^tomas: $M/etc/shadow)" = "$(grep ^tomas: viejo/etc/shadow)" ] && grep -q '^tomas:.*:/bin/bash$' $M/etc/passwd && grep -q ^ana: $M/etc/passwd; va "usuario y clave de antes" $?
grep -q '^sudo:.*tomas' $M/etc/group && grep -q '^audio:.*tomas' $M/etc/group && grep -q '^tomas:x:1000:' $M/etc/group; va "sus grupos" $?
[ "$(cat $M/etc/hostname)" = tufa15 ] && [ "$(stat -c %a $M/etc/NetworkManager/system-connections/Casa.nmconnection)" = 600 ] && [ -L $M/etc/localtime ]; va "nombre, wifi y hora" $?
[ "$(cat $M/var/lib/flatpak/app/hades)" = juego ] && [ -e $M/.onda-antes/flatpak.de-fabrica/x ]; va "las apps de la tienda" $?
[ "$(cat $M/var/lib/onda/apps-antes)" = telegram-desktop ]; va "la lista de las demas apps, sin librerias" $?
cat $M/llamados; grep -q update-grub $M/llamados && [ -d $M/.onda-antes/usr ] && [ ! -e $M/.onda-antes/.a-medias ]; va "rehizo el arranque y lo viejo quedo aparte" $?; umount $M
bash $R va $L | tail -1 | grep -q '^100 '; va "otra vez encima, tambien" $?; mount $L $M; [ "$(cat $M/home/tomas/Documentos/tarea.txt)" = "mi tarea" ] && [ ! -e $M/.onda-fallida ]; va "y los archivos siguen" $?; umount $M; fuera
igual() { mount $L $M; (cd $M; find . -path ./lost+found -prune -o -printf '%p %M %U %G %l\n' | sort) | diff -q - antes.txt; va "$1" $?; umount $M; }
echo "--- falla el arranque"; disco; mkdir -p n2; mount -o ro,loop n.squashfs n2; rm -rf /srv/reins/roto; cp -a n2 roto; umount n2; printf '#!/bin/sh\nexit 1\n' > roto/usr/sbin/grub-install; rm -f /srv/reins/r.squashfs; mksquashfs roto r.squashfs -comp zstd -Xcompression-level 3 -quiet -no-progress
ONDA_CUADRO=/srv/reins/r.squashfs bash $R va $L | tail -1 | tee s.txt; grep -q '^MAL No pude poner el arranque$' s.txt; va "avisa" $?; igual "todo quedo exactamente como estaba"; fuera
echo "--- se corta la luz copiando"; disco; (bash $R va $L > s.txt 2>&1 & echo $! > p; wait) & sleep 1.6; tail -1 s.txt; kill -9 $(cat p) 2>/dev/null; pkill -9 -f 'rsync -aHAXS --exclude=/home' ; sleep .5; umount -R /tmp/calamares-root-onda; for x in /tmp/tmp.*; do mountpoint -q $x && umount $x; done
mount $L $M; ls -A $M | tr '\n' ' '; echo; [ -e $M/.onda-antes/.a-medias ]; va "quedo la marca" $?; [ "$(cat $M/home/tomas/Documentos/tarea.txt)" = "mi tarea" ]; va "los archivos nunca se movieron" $?; umount $M; bash $R busca | grep -q "^$L	0.20	tomas,ana"; va "igual la encuentra" $?
bash $R va $L | tail -1 | tee s.txt; grep -q ^100 s.txt; va "y la segunda vez termina" $?; mount $L $M; [ "$(cat $M/etc/cual)" = nuevo ] && [ "$(cat $M/.onda-antes/etc/cual)" = viejo ] && [ "$(cat $M/home/tomas/Documentos/tarea.txt)" = "mi tarea" ]; va "con lo nuevo, y lo viejo bien guardado" $?; umount $M; fuera
echo "--- sin espacio"; disco 380M; bash $R va $L | tail -1 | tee s.txt; grep -q '^MAL Hacen falta' s.txt; va "lo dice antes de tocar nada" $?; igual "y no toco nada"; fuera; bash $R busca | grep -c loop
echo "MALOS: $MAL"
