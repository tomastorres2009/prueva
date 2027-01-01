"""Solo el encendido, varias veces y foto a foto: cuanto negro queda entre el logo y la entrada. Instala, pone lo nuevo y prende dos veces."""
from pasos import *
va, fin = cuenta(); d = disco("encendida"); m = Maquina(d, f"{AQUI}/onda.iso", "encendida"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "encendida"); m.n = 20; m.prende(); time.sleep(34); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 200); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 180); time.sleep(30); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("/usr/lib/onda/asienta.sh 2>&1 | tail -3", 600); m.sh("sync"); m.apaga()
for i in (1, 2):
    m = Maquina(d, None, "encendida"); m.n = 30 + 10 * i; m.prende(); peor = m.pelicula(f"encendido-{i}", 24, .25); m.hasta("pgrep -x plasmashell", "escritorio detras", 120); m.sh("journalctl -b -u onda-quieta --no-pager | tail -12; systemd-analyze; journalctl -b --no-pager | grep -E 'kwin_wayland|kscreenlocker|Jumping|sddm.*Starting|plymouth' | cut -c1-170 | head -24"); m.apaga()
va("poco negro al encender", peor <= 2); fin()
