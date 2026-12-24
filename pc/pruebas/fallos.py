"""Romper lo instalado a proposito: encendidos que no llegan, volver a un punto y una actualizacion a medias."""
from pasos import *
d = disco("fallos"); m = Maquina(d, f"{AQUI}/onda.iso", "fallos"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()


def arranca(dice, espera=True):
    global m
    m = Maquina(d, None, "fallos"); m.n = arranca.n; arranca.n += 10; m.prende(); time.sleep(7)
    m.hasta("cut -d. -f1 /proc/uptime", dice, 90); r = m.sh("grep -o 'onda.seguro=[0-9]\\|nomodeset' /proc/cmdline | tr '\\n' ' '; grub-editenv list; hostname", 20); return r


arranca.n = 40
for k in (1, 2, 3, 4): arranca(f"encendido {k}, y corte de luz antes de llegar"); m.foto(f"corte-{k}"); m.apaga(True)
arranca("encendido 5, este si llega"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 90); time.sleep(45); m.foto("modo-seguro")
m.sh("systemctl start onda-llegue; sleep 30; grub-editenv list; lsmod | grep -c nvidia"); m.apaga()
arranca("encendido 6, tiene que volver a lo normal"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 90); time.sleep(50); m.foto("normal"); m.sh("grub-editenv list")
# --- un punto, un destrozo y volver ---
m.sh("onda punto crea antes de romper", 900); m.sh("onda punto", 60)
m.sh("echo guardame > /home/tomas/nota.txt; echo roto > /etc/onda-roto; mv /usr/bin/plasmashell /usr/bin/plasmashell.roto; apt-get -y purge kate >/dev/null 2>&1; ls /etc/onda-roto /usr/bin/plasmashell* ", 120)
N = m.sh("/usr/lib/onda/puntos.py lista | grep -oE '[0-9-]{10}_[0-9-]{8}' | tail -1", 60); m.s.sendall(f"/usr/lib/onda/puntos.py vuelve {N}\n".encode())
t = time.time()
while time.time() - t < 900 and m.p.poll() is None:
    time.sleep(20); m.foto("volviendo") if int(time.time() - t) % 60 < 20 else None
    try: x = m.s.recv(65536).decode(errors="replace"); print(x[-300:])
    except (TimeoutError, socket.timeout): pass
    if time.time() - t > 60 and m.sh("cat /etc/onda-roto 2>/dev/null; cut -d. -f1 /proc/uptime", 10, True).split("\n")[-1:] and "roto" not in m.sh("cat /etc/onda-roto", 10, True): break
m.sh("ls -l /etc/onda-roto /usr/bin/plasmashell* /home/tomas/nota.txt; cat /home/tomas/nota.txt; uptime; systemctl --failed --no-legend", 30)
m.apaga(); arranca("despues de volver"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 90); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); time.sleep(50); m.foto("volvio"); m.sh("pgrep -x plasmashell; ls /etc/onda-roto; cat /home/tomas/nota.txt; grub-editenv list")
# --- se va la luz instalando un programa ---
m.sh("cd /tmp; apt-get download sl cowsay 2>&1 | tail -1; dpkg --unpack ./*.deb >/dev/null; dpkg -l sl cowsay | tail -2; sync", 90); m.apaga(True)
arranca("tras el corte a mitad de instalar"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); m.sh("dpkg -l sl cowsay | tail -2; journalctl -b -u onda-arregla --no-pager | tail -4 | cut -c1-160"); m.apaga()
