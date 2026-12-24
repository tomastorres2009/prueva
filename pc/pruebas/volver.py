"""Guardar un punto, romper el sistema y volver. Se comprueba archivo por archivo lo que se rompio."""
from pasos import *
d = disco("volver"); m = Maquina(d, f"{AQUI}/onda.iso", "volver"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "volver"); m.n = 40; m.prende(); time.sleep(8); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120)
if os.environ.get("ARREGLOS") == "si": m.trae("usr/lib/onda/puntos.py", "usr/bin/onda", "usr/lib/onda/llegue.sh", "etc/grub.d/06_onda"); m.sh("update-grub 2>&1 | tail -1", 60)
m.sh("onda punto crea antes de romper", 1500)
m.sh("dpkg -l | wc -l; md5sum /usr/bin/kwin_wayland; echo guardame > /home/tomas/nota.txt; chown tomas: /home/tomas/nota.txt; echo roto > /etc/onda-roto; mv /usr/bin/plasmashell /usr/bin/plasmashell.roto; echo basura > /usr/bin/kwin_wayland; apt-get -y purge kate >/dev/null 2>&1; apt-get -y install sl >/dev/null 2>&1; dpkg -l | wc -l; dpkg -l sl | tail -1; which kate", 200)
N = m.sh("/usr/lib/onda/puntos.py lista | grep -oE '[0-9-]{10}_[0-9-]{8}' | tail -1", 60).split("\n")[-1]
m.sh(f"time /usr/lib/onda/puntos.py vuelve {N}", 1500); m.foto("vuelto"); m.sh("systemctl reboot", 2, True); time.sleep(45); m.foto("de-nuevo")
m.p.kill(); m.p.wait(); m = Maquina(d, None, "volver"); m.n = 60; m.prende(); time.sleep(8); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 120); time.sleep(50); m.foto("volvio")
r = m.sh("test -e /etc/onda-roto && echo MAL-roto; test -e /usr/bin/plasmashell.roto && echo MAL-plasma; md5sum /usr/bin/kwin_wayland; dpkg -l | wc -l; which kate sl; dpkg -l sl 2>&1 | tail -1; dpkg --audit | head -3; cat /home/tomas/nota.txt; getcap /usr/bin/kwin_wayland /usr/bin/ping; systemctl --failed --no-legend; onda punto", 60)
m.apaga()
if "MAL" in r or "guardame" not in r or "/usr/bin/kate" not in r: raise SystemExit("no volvio bien")
