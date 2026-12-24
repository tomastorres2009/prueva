"""Que contesta timeshift de verdad en un sistema recien instalado."""
from pasos import *
d = disco("punto"); m = Maquina(d, f"{AQUI}/onda.iso", "punto"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "punto"); m.n = 40; m.prende(); time.sleep(8); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120)
m.sh("cat /etc/timeshift/default.json; ls -la /etc/timeshift; findmnt -no UUID,FSTYPE /; /usr/lib/onda/puntos.py crea uno; cat /etc/timeshift/timeshift.json", 900)
m.sh("timeshift --list --scripted; echo sale $?", 120); m.sh("env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 timeshift --list --scripted; echo sale $?", 120)
m.sh("env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 HOME=/root timeshift --list --scripted; echo sale $?", 120)
m.sh("timeshift --create --comments 'Onda: uno' --tags O --scripted </dev/null; echo sale $?", 1200); m.sh("timeshift --list --scripted; du -sh /timeshift; df -h /; ls /timeshift/snapshots/*/localhost/home/ /timeshift/snapshots/*/localhost/home/tomas; tail -30 /var/log/timeshift/*", 300)
m.apaga()
