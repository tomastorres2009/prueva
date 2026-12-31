"""El boton de NVIDIA, en una maquina que no la tiene. Primero, que lo diga sin tocar nada. Despues, con las comprobaciones de la grafica apartadas solo en esta copia:
que baje, compare, cambie el motor, falle la prueba de la grafica y todo vuelva a quedar andando."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("vuelta"), f"{AQUI}/onda.iso", "vuelta"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(60); m.sh("pkill onda-bienvenida"); al_dia(m); P = mano(m); R = "/usr/lib/onda/android_raiz.py"
m.sh("for i in $(seq 40); do [ -f /var/lib/waydroid/waydroid.cfg ] && break; sleep 5; done; sleep 10; df -h / | tail -1", 240); H = lambda: m.sh("sha256sum /usr/share/waydroid-extra/images/vendor.img | cut -c1-24", 60).strip(); E = lambda: "install ok installed" in m.sh("dpkg-query -W -f '${Status}' waydroid"); antes = H()
r = m.sh(f"/usr/bin/python3 -I {R} nvidia si 2>&1 | tail -3", 60); va("sin NVIDIA lo dice y no toca nada", "No hay una gráfica NVIDIA" in r and E() and H() == antes)
# La maquina corre desde la memoria: lo pesado va a su disco
m.sh("D=/dev/vda; lsblk; mkfs.ext4 -qF $D && mkdir -p /d && mount $D /d && for c in /var/tmp /usr/lib/waydroid-nvidia /var/lib/waydroid-nvidia /var/lib/onda /var/cache/apt/archives; do mkdir -p /d$c $c; cp -a $c/. /d$c/; mount --bind /d$c $c; done; chmod 1777 /var/tmp; mkdir -p /d/im; cp -a /usr/share/waydroid-extra/images/. /d/im/; mount --bind /d/im /usr/share/waydroid-extra/images; df -h /d | tail -1", 200)
m.sh(f"cp {R} /root/ensayo.py; sed -i 's#^    v = lee1.*#    v = \"595\"#; s#^    if lee1(\"/sys/module/nvidia_drm.*#    pass#; s#^    if shutil.disk_usage.*#    pass#' /root/ensayo.py; grep -n 'v = \"595\"' /root/ensayo.py")
r = m.sh("/usr/bin/python3 -I /root/ensayo.py nvidia si 2>&1 | grep -v Bajando | tail -70", 1500); va("llego hasta la prueba de la grafica", "Probándolo en tu gráfica" in r); va("falla y avisa que quedo como estaba", "Android quedó como estaba" in r)
va("volvio el programa de siempre", E()); va("la imagen es la misma", H() == antes); va("no quedo nada del otro", "no" in m.sh("[ -e /usr/bin/waydroid-nvidia-setup ] && echo si || echo no; find /usr/lib/waydroid-nvidia -type f | head -3"))
m.sh("grep -E 'hardware|images_path|nvidia' /var/lib/waydroid/waydroid.cfg; tail -5 /var/lib/waydroid/waydroid.log | cut -c1-200", 30)
P("/usr/lib/onda/android.py completo; sleep 45", 400); m.foto("vuelve-a-abrir"); va("y Android sigue abriendo", "1" in m.sh("waydroid shell -- getprop sys.boot_completed", 40).split()); m.apaga(True); fin()
