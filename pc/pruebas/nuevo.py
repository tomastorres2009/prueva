"""La receta de hoy puesta encima de la ultima ISO, en la sesion de prueba. Para ver cambios sin esperar un armado."""
import subprocess, tarfile
from maquina import ALTO, ANCHO
from pasos import *
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config")


def limpio(x):
    if "/etc/calamares" in x.name or "/etc/sddm" in x.name or "/etc/skel" in x.name: return None
    x.uid = x.gid = 0; x.uname = x.gname = "root"; return x


def con_lo_nuevo(nombre, paquetes=()):
    d = disco(nombre); m = Maquina(d, f"{AQUI}/onda.iso", nombre); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(20)
    os.makedirs(f"{AQUI}/sirve", exist_ok=True)
    with tarfile.open(f"{AQUI}/sirve/r.tar", "w") as t: t.add(f"{RAIZ}/includes.chroot_after_packages", ".", filter=limpio)
    for f in os.listdir(f"{RAIZ}/packages.chroot"): subprocess.run(["cp", f"{RAIZ}/packages.chroot/{f}", f"{AQUI}/sirve/"])
    subprocess.Popen(["python3", "-m", "http.server", "8125", "-d", f"{AQUI}/sirve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    if paquetes: m.sh("apt-get update 2>&1 | tail -1; DEBIAN_FRONTEND=noninteractive apt-get install -y " + " ".join(paquetes) + " 2>&1 | tail -2", 240)
    m.sh("cd /tmp; for f in $(curl -s http://10.0.2.2:8125/ | grep -o 'onda-[a-z]*_[0-9.]*_amd64.deb' | sort -u); do curl -fsS http://10.0.2.2:8125/$f -o $f; dpkg -i --force-all $f 2>&1 | tail -1; done", 120)
    m.sh("curl -fsS http://10.0.2.2:8125/r.tar | tar -C / -x --keep-directory-symlink; python3 -I /usr/lib/onda/dock.py pon; echo $?", 90)
    m.sh("H=$(getent passwd 1000 | cut -d: -f6); systemctl daemon-reload; systemctl stop sddm; sleep 2; systemctl stop user@1000; for i in 1 2 3 4 5 6 7 8; do pgrep -u 1000 >/dev/null || break; pkill -9 -u 1000; sleep 1; done; sleep 2; rm -f $H/.config/plasma*; systemctl start sddm", 60)
    # A veces la sesion vieja todavia se esta cerrando y la nueva sale al instante: se vuelve a entrar.
    for _ in range(3):
        time.sleep(35)
        if m.sh("pgrep -x plasmashell", 15, True): break
        m.sh("systemctl restart sddm", 60)
    m.hasta("pgrep -x plasmashell", "escritorio otra vez", 120); time.sleep(35); m.sh("pkill onda-bienvenida"); time.sleep(2)
    return m


def raton(m, x, y, pasos=8):
    a, b = getattr(m, "donde", (x - 60, y))
    for i in range(1, pasos + 1):
        m.qmp("input-send-event", events=[{"type": "abs", "data": {"axis": e, "value": int(v * 32767 / t)}} for e, v, t in (("x", a + (x - a) * i / pasos, ANCHO), ("y", b + (y - b) * i / pasos, ALTO))]); time.sleep(.03)
    m.donde = (x, y)
