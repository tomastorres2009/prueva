"""Borrar todo el disco, instalar y encender sin la USB."""
from pasos import *
d = disco("todo"); m = Maquina(d, f"{AQUI}/onda.iso", "todo"); al_instalador(m)
m.clic(641, 325); time.sleep(3); m.foto("borrar-todo"); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "todo"); m.n = 30; m.prende(); 
for i in range(6): time.sleep(2.5); m.foto(f"enciende-{i}")
time.sleep(25); m.foto("entrada"); m.sh("systemctl --failed --no-legend; systemctl is-active sddm; cat /proc/cmdline; grub-editenv list; timedatectl | head -5; id tomas; cat /etc/sddm.conf.d/* /etc/sddm.conf 2>/dev/null")
m.escribe("mareazul72"); m.tecla("ret"); time.sleep(45); m.foto("adentro"); m.sh("grub-editenv list; systemctl status onda-llegue --no-pager | tail -4; df -h /; free -m; dpkg -l | grep -c calamares; ls /home/tomas/Escritorio; cat /home/tomas/.config/kxkbrc")
m.apaga()
# Segundo encendido: lo que se ve tiene que quedar donde estaba.
m = Maquina(d, None, "todo"); m.n = 50; m.prende(); time.sleep(8); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); time.sleep(15); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 120); time.sleep(45); m.foto("segundo-dia"); m.sh("pkill onda-bienvenida"); time.sleep(1)
from nuevo import raton
raton(m, 900, 700); raton(m, 1000, 1035); time.sleep(1.2); m.foto("dock"); raton(m, 300, 700); m.tecla("meta_l"); time.sleep(3); m.foto("inicio"); m.tecla("esc"); m.sh("cat /etc/os-release | head -1; ls /usr/local/share/plasma/plasmoids/*/onda; python3 -I /usr/lib/onda/dock.py revisa; echo dock $?; coredumpctl list --no-pager | tail -3; apt-get check; free -m | head -2")
r = m.sh("grep ItemGeom /home/tomas/.config/plasma-org.kde.plasma.desktop-appletsrc; systemctl --failed --no-legend"); m.sh("sh -c 'command -v onda-gaming; ls -l /usr/games/steam*; dpkg --verify onda-ajustes steam-installer'"); m.apaga()
if ":0,0," in r or "Applet-" not in r: raise SystemExit("las tarjetas se movieron al segundo encendido")
