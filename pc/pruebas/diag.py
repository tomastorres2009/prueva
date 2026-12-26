"""La app Herramientas entera (con una USB de verdad que se borra y se graba), los emojis, Archivos y la revision del primer encendido."""
import base64, glob
from pasos import *
m = Maquina(disco("utiles"), f"{AQUI}/onda.iso", "utiles"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(60); m.foto("al-encender"); m.sh("pkill onda-bienvenida")
def P(o, espera=60, calla=False):
    """Como la persona, en su sesion y con salida a un archivo."""
    b = base64.b64encode(f"export NO_COLOR=1 LANG=es_CO.UTF-8; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin".encode()).decode(); m.sh("rm -f /tmp/sal /tmp/fin; true", calla=True); m.abre("bash", "-c", f"'echo {b} | base64 -d | bash'"); print("#", o[:150], flush=True)
    return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal | cut -c1-300 | tail -40", espera + 20)
malos = []
def va(dice, ok): print(("BIEN  " if ok else "MAL  ") + dice, flush=True); ok or malos.append(dice)
if os.environ.get("ARREGLOS") == "si":
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages"); subprocess.run(["tar", "-C", R, "--exclude=zz.tgz", "--exclude=./etc/calamares", "--exclude=./usr/share/wallpapers", "-czf", f"{AQUI}/zz.tgz", "."], check=True); os.replace(f"{AQUI}/zz.tgz", R + "/zz.tgz") if os.stat(AQUI).st_dev == os.stat(R).st_dev else subprocess.run(["mv", f"{AQUI}/zz.tgz", R + "/zz.tgz"], check=True); m.trae("zz.tgz")
    m.sh("tar -C / -xzf /zz.tgz --no-same-owner; python3 -I /usr/lib/onda/colores_claro.py /usr/share/plasma/plasmoids/org.onda.*; systemctl daemon-reload", 90)
    m.sh("cd /tmp; for p in onda-isla onda-ajustes; do F=$(curl -s http://10.0.2.2:8124/ | grep -o \"${p}_[0-9.]*_amd64.deb\" | head -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -1; done; apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq samba samba-common-bin wsdd2 fonts-crosextra-carlito fonts-crosextra-caladea 2>&1 | tail -2; systemctl disable --now smbd nmbd wsdd2 2>&1 | tail -1; pkill -x onda-isla", 400); m.abre("onda-isla"); m.sh("loginctl list-sessions --no-legend | head -3")
m.sh("printf 'polkit.addRule(function(a, s) { if (a.id == \"org.onda.raiz\") return polkit.Result.YES; });' > /etc/polkit-1/rules.d/01-prueba.rules; echo test > /etc/sane.d/dll.d/prueba.conf; fc-match Calibri; fc-match Cambria; systemctl is-active smbd wsdd2; ss -ltn | grep 445"); time.sleep(3)
va("Word: Calibri y Cambria", "Carlito" in m.sh("fc-match Calibri", calla=True) and "Caladea" in m.sh("fc-match Cambria", calla=True)); va("la red de carpetas viene apagada", "445" not in m.sh("ss -ltn", calla=True))
u = f"{AQUI}/usb.img"; subprocess.run(["qemu-img", "create", "-qf", "raw", u, "2G"], check=True); m.qmp("blockdev-add", **{"driver": "raw", "node-name": "pen", "file": {"driver": "file", "filename": u}}); m.qmp("device_add", driver="usb-storage", drive="pen", id="pen1", removable=True); time.sleep(6)
P("onda --si usb formatea 1 linux Datos", 60); P("python3 -I /usr/lib/onda/herramientas.py usb; findmnt /dev/sdb1; lsblk -J -b -o PATH,HOTPLUG,MOUNTPOINTS,LABEL /dev/sdb")
P("udisksctl unmount -b /dev/sdb1; echo $?; for i in 1 2 3 4 5 6; do findmnt /dev/sdb1 || echo suelta; sleep 1; done"); m.sh("journalctl -b --no-pager -o short-precise --since '-60s' | grep -v kernel | tail -30 | cut -c1-220; fuser -vm /dev/sdb1; fuser -v /dev/sdb1 /dev/sdb; for p in /proc/[0-9]*; do grep -q sdb1 $p/mountinfo 2>/dev/null && echo $p $(cat $p/comm); done | head -20")
P("strace -V | head -1; dd if=/dev/zero of=/dev/null count=1; LC_ALL=C.UTF-8 pactl -f json list sinks 2>&1 >/dev/null | head -3; onda arregla sonido"); m.apaga()
