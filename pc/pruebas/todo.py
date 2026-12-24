"""Borrar todo el disco, instalar y encender sin la USB."""
from pasos import *
d = disco("todo"); m = Maquina(d, f"{AQUI}/onda.iso", "todo"); al_instalador(m)
m.clic(641, 325); time.sleep(3); m.foto("borrar-todo"); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "todo"); m.n = 30; m.prende(); 
for i in range(6): time.sleep(2.5); m.foto(f"enciende-{i}")
time.sleep(25); m.foto("entrada"); m.sh("systemctl --failed --no-legend; systemctl is-active sddm; cat /proc/cmdline; grub-editenv list; timedatectl | head -5; id tomas; cat /etc/sddm.conf.d/* /etc/sddm.conf 2>/dev/null")
m.escribe("mareazul72"); m.tecla("ret"); time.sleep(45); m.foto("adentro"); m.sh("grub-editenv list; systemctl status onda-llegue --no-pager | tail -4; df -h /; free -m; dpkg -l | grep -c calamares; ls /home/tomas/Escritorio; cat /home/tomas/.config/kxkbrc")
m.apaga()
