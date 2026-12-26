"""La primera vez que se enciende una PC recien instalada, con cosas dañadas a proposito: Onda tiene que arreglarse sola y contarlo."""
from pasos import *
d = disco("arranque"); m = Maquina(d, f"{AQUI}/onda.iso", "arranque"); al_instalador(m)
m.clic(641, 325); time.sleep(3); m.foto("disco-entero"); usuario_e_instala(m); deja_consola(m)
# Lo que se daña: la red y la impresora apagadas y tapadas, los modos de energia tapados, y la isla sin arranque automatico
m.sh("D=$(lsblk -lnpo NAME,FSTYPE | awk '$2==\"ext4\"{print $1; exit}'); mount $D /m; ls /m/var/lib/onda; cd /m/etc/systemd/system; rm -f NetworkManager.service; for u in NetworkManager.service cups.socket power-profiles-daemon.service; do ln -sfn /dev/null $u; done; mv /m/etc/xdg/autostart/onda-isla.desktop /m/root/; ls -l /m/etc/systemd/system | grep null; ls -l /m/etc/systemd/system/*.wants | grep primera; cd /; umount /m"); m.apaga()
malos = []
def va(dice, ok): print(("BIEN  " if ok else "MAL  ") + dice, flush=True); ok or malos.append(dice)
def entra(n):
    m.hasta("systemctl is-active sddm | grep -x active", "entrada", 150); time.sleep(14); m.foto(f"entrada-{n}"); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 120); m.foto(f"adentro-{n}")
m = Maquina(d, None, "arranque"); m.n = 40; m.prende(); time.sleep(12); entra(1)
for k in range(16):
    time.sleep(4)
    if m.sh("cat /home/tomas/.config/onda/primera 2>/dev/null", calla=True): break
time.sleep(2.5); m.foto("lo-cuenta"); time.sleep(12); m.foto("despues")
r = m.sh("cat /var/lib/onda/primera.json; echo; cat /home/tomas/.config/onda/primera; echo; journalctl -b --no-pager -u onda-primera | tail -4; journalctl -b --no-pager _SYSTEMD_USER_UNIT=onda-primera.service -o cat | tail -3; for u in NetworkManager cups.socket power-profiles-daemon udisks2 bluetooth clamav-daemon.socket; do echo $u $(systemctl is-enabled $u) $(systemctl is-active $u); done; pgrep -ax onda-isla; nmcli -t general; systemctl --failed --no-legend")
va("la red volvio", "NetworkManager enabled active" in r and "conectado" in r or "connected" in r); va("la impresora volvio", "cups.socket enabled active" in r); va("los modos de energia volvieron", "power-profiles-daemon enabled active" in r); va("la isla aparecio", "onda-isla" in r.split("clamav-daemon.socket")[-1]); va("lo conto", '"aviso"' in r and "Todo funciona" in r)
print(m.como("python3 -I /usr/lib/onda/revisa.py | head -c 4000")); m.apaga()
# La segunda vez ya no revisa ni avisa: quien apague algo a proposito lo encuentra apagado
m = Maquina(d, None, "arranque"); m.n = 60; m.prende(); time.sleep(12); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 150); m.sh("systemctl disable --now cups.socket; systemctl start onda-primera"); entra(2); time.sleep(50); m.foto("segunda-vez")
va("la segunda vez respeta lo apagado", "inactive" in m.sh("systemctl is-active cups.socket"))
va("cada cosa arranco", m.sh("systemctl --failed --no-legend | grep -v '^$' | grep -v nvidia-persistenced | wc -l", calla=True).strip() == "0"); m.sh("systemd-analyze; systemctl --failed --no-legend; journalctl -b -p 3 --no-pager | grep -v audit | cut -c1-180 | sort -k5 | uniq -f4 | tail -15"); m.apaga()
print("MALOS:", malos, flush=True)
if malos: raise SystemExit("fallaron: " + ", ".join(malos))
