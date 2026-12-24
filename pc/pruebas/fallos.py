"""Romper lo instalado a proposito: encendidos que no llegan, volver a un punto y una actualizacion a medias."""
from pasos import *
NUEVOS = os.environ.get("ARREGLOS") == "si"
d = disco("fallos"); m = Maquina(d, f"{AQUI}/onda.iso", "fallos"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()


def arranca(dice, espera=True):
    global m
    m = Maquina(d, None, "fallos"); m.n = arranca.n; arranca.n += 10; m.prende(); time.sleep(7)
    m.hasta("cut -d. -f1 /proc/uptime", dice, 90); r = m.sh("grep -o 'onda.seguro=[0-9]\\|nomodeset' /proc/cmdline | tr '\\n' ' '; grub-editenv /boot/grub/onda.env list", 20); return r


arranca.n = 40; mal = []
if NUEVOS:
    arranca("para poner los arreglos"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); m.trae("etc/grub.d/06_onda", "usr/lib/onda/llegue.sh", "usr/lib/onda/puntos.py", "usr/lib/onda/basico.sh", "usr/lib/systemd/system/onda-basico.service", "etc/xdg/plasma-workspace/env/onda-basico.sh"); m.sh("mkdir -p /usr/lib/systemd/system/sddm.service.d"); m.trae("usr/lib/systemd/system/sddm.service.d/onda-basico.conf"); m.sh("ln -sfn /run/onda/sddm.conf /etc/sddm.conf.d/zzz-onda-basico.conf; systemctl daemon-reload; systemctl enable onda-basico; sync"); m.sh("update-grub 2>&1 | tail -4; ls -l /boot/grub/onda.env; grep -c onda.env /boot/grub/grub.cfg", 90); m.apaga()
for k in (1, 2, 3, 4): arranca(f"encendido {k}, y corte de luz antes de llegar"); m.foto(f"corte-{k}"); m.apaga(True)
try:
    arranca("encendido 5, este si llega"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 90); time.sleep(45); m.foto("modo-seguro")
    m.sh("systemctl start onda-llegue; sleep 40; grub-editenv /boot/grub/onda.env list; lsmod | grep -c nvidia"); m.apaga()
except SystemExit as e:
    mal.append(str(e)); m.sh("/usr/lib/onda/llegue.sh ya"); m.apaga()
arranca("encendido 6, tiene que volver a lo normal"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 90); time.sleep(50); m.foto("normal"); m.sh("grub-editenv /boot/grub/onda.env list")
# --- un punto, un destrozo y volver ---
m.sh("onda punto crea antes de romper", 1200); m.sh("onda punto; du -sh /timeshift; df -h / | tail -1; ls -A /timeshift/snapshots/*/localhost/home/tomas | head -3; echo casa-dentro: $?", 120)
m.sh("echo guardame > /home/tomas/nota.txt; echo roto > /etc/onda-roto; mv /usr/bin/plasmashell /usr/bin/plasmashell.roto; apt-get -y purge kate >/dev/null 2>&1; ls /etc/onda-roto /usr/bin/plasmashell* ", 120)
N = m.sh("/usr/lib/onda/puntos.py lista | grep -oE '[0-9-]{10}_[0-9-]{8}' | tail -1", 60).split("\n")[-1]
if not re.fullmatch(r"[0-9-]{10}_[0-9-]{8}", N): raise SystemExit("no hay punto al que volver")
m.sh(f"systemd-run --unit=vuelve --collect /usr/lib/onda/puntos.py vuelve {N}", 30); t = time.time(); reinicio = False
while time.time() - t < 900:
    time.sleep(15); r = m.sh("test -e /etc/onda-roto && echo sigue-roto || echo sano; systemctl is-active vuelve; cut -d. -f1 /proc/uptime", 10, True).split()
    if len(r) == 3: print(f"[{time.time() - t:.0f}s] {r}", flush=True)
    if len(r) == 3 and r[1] != "active": break
m.foto("al-volver"); m.sh("journalctl -u vuelve --no-pager | tail -15 | cut -c1-200; ls -l /etc/onda-roto /usr/bin/plasmashell* /home/tomas/nota.txt; cat /home/tomas/nota.txt", 30)
m.apaga(); arranca("despues de volver"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); time.sleep(50); m.foto("volvio"); m.sh("pgrep -x plasmashell; ls /etc/onda-roto; cat /home/tomas/nota.txt; grub-editenv /boot/grub/onda.env list")
# --- se va la luz instalando un programa ---
m.sh("cd /tmp; apt-get download sl cowsay 2>&1 | tail -1; dpkg --unpack ./*.deb >/dev/null; dpkg -l sl cowsay | tail -2; sync", 90); m.apaga(True)
arranca("tras el corte a mitad de instalar"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); m.sh("dpkg -l sl cowsay | tail -2; journalctl -b -u onda-arregla --no-pager | tail -4 | cut -c1-160"); m.apaga()
if mal: raise SystemExit("FALLO: " + "; ".join(mal))
