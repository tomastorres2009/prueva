"""Una actualizacion que rompe el escritorio: la persona solo prende y apaga. Al quinto tropiezo Onda tiene que volver sola al ultimo punto."""
from pasos import *
d = disco("regresa"); m = Maquina(d, f"{AQUI}/onda.iso", "regresa"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
def prende(k):
    m = Maquina(d, None, "regresa"); m.n = 40 + 5 * k; m.prende(); time.sleep(25); return m   # lo que se escriba antes le llegaria al menu de encendido
m = prende(0); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 200); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 180)
m.sh("onda punto crea antes de la actualizacion mala", 1500); time.sleep(3)
m.sh("echo mia > /home/tomas/nota.txt; chown tomas: /home/tomas/nota.txt; mv /usr/bin/plasmashell /usr/bin/plasmashell.roto; printf '#!/bin/sh\\nexit 1\\n' > /usr/bin/plasmashell; chmod 755 /usr/bin/plasmashell; touch /etc/onda-roto; apt-get -y install sl >/dev/null 2>&1; dpkg -l sl | tail -1; sync; grub-editenv /boot/grub/onda.env list", 200); m.apaga()
volvio = False
for k in range(1, 9):
    m = prende(k); m.hasta("systemctl is-system-running | grep -E 'running|degraded|starting'", f"intento {k}", 1500); time.sleep(20)
    r = m.sh("cat /proc/cmdline; grub-editenv /boot/grub/onda.env list; ls -la /var/lib/onda; test -e /etc/onda-roto && echo SIGUE-ROTO || echo YA-VOLVIO; systemctl status onda-regresa --no-pager | tail -5", 60); m.foto(f"intento-{k}")
    if "YA-VOLVIO" in r: volvio = True; break
    c = m.sh("cat /proc/cmdline", 20, True); hay = "SI" in m.sh("test -e /var/lib/onda/no-llego && echo SI; true", 20, True)
    if "onda.seguro=2" in c and not hay: m.hasta("test -e /var/lib/onda/ya-volvi", "vuelve", 1500); time.sleep(40); m.foto("volviendo")   # se reinicia sola al terminar
    else: m.escribe("mareazul72"); m.tecla("ret"); time.sleep(45); m.foto(f"sin-escritorio-{k}")
    m.p.kill(); m.p.wait()
if not volvio: raise SystemExit("no volvio sola")
m.hasta("systemctl is-active sddm | grep -x active", "entrada", 200); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 180); time.sleep(45); m.foto("de-vuelta")
r = m.sh("cat /home/tomas/nota.txt; test -e /usr/bin/plasmashell.roto && echo MAL; dpkg -l sl 2>&1 | tail -1; systemctl --failed --no-legend; grub-editenv /boot/grub/onda.env list; cat /var/lib/onda/ya-volvi"); m.apaga()
if "MAL" in r or "mia" not in r: raise SystemExit("volvio a medias")
print("BIEN: volvio sola")
