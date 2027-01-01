"""Como se entra: el logo una sola vez y antes de la clave, sin menu ni negro; la sesion se arma bloqueada; clave nueva, PIN, llavero, sin ventanas viejas, y la entrada al cerrar sesion."""
from pasos import *
import json as js, shlex
PC = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); va, fin = cuenta(); A = f"{AQUI}/act"; V = open(f"{PC}/config/includes.chroot_after_packages/usr/share/onda/version").read().strip()
subprocess.run(f"openssl genpkey -algorithm ed25519 -out {AQUI}/k.pem && mkdir -p {A} && python3 {PC}/herramientas/publica.py {V} 'Entrada' {AQUI}/k.pem http://127.0.0.1:8127 {A} && openssl pkey -in {AQUI}/k.pem -pubout -out {A}/firma.pub", shell=True, check=True)
subprocess.Popen(["python3", "-m", "http.server", "8126", "-d", A], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
d = disco("entrada"); m = Maquina(d, f"{AQUI}/onda.iso", "entrada"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "entrada"); m.n = 20; m.prende(); time.sleep(34); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 200); time.sleep(12); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 180); time.sleep(40); m.sh("pkill onda-bienvenida")
m.sh("mkdir -p /root/act && cd /root/act && for f in $(curl -s http://10.0.2.2:8126/ | grep -o 'href=\"[^\"]*' | cut -d'\"' -f2); do curl -fsS http://10.0.2.2:8126/$f -o $f; done; cp firma.pub /usr/share/onda/firma.pub; systemd-run --quiet --unit=lineaprueba python3 -m http.server 8127 --bind 127.0.0.1 -d /root/act; mkdir -p /etc/onda; echo '{\"linea\": \"http://127.0.0.1:8127/estable\"}' > /etc/onda/nueva.conf", 300)
r = m.sh("systemctl start onda-nueva.service; /usr/lib/onda/nueva.py instala 2>&1", 2400); va("se actualiza", '"fin": true' in r)
m.sh("cat /etc/pam.d/sddm | grep -n -i onda; tail -2 /etc/pam.d/sddm-autologin; systemctl is-enabled onda-entra; ls -l /etc/sddm.conf.d; grep -A3 'timeout_style=' /boot/grub/grub.cfg | head; tail -14 /boot/grub/grub.cfg; head -3 /etc/xdg/kscreenlockerrc"); m.apaga()
CERRADA = "loginctl show-session $(loginctl show-user 1000 -p Display --value) -p LockedHint --value"
def cerrada(): return "yes" in m.sh(CERRADA, calla=True)
def enciende(n, seg=42, dice="encendido"):
    global m, P
    m = Maquina(d, None, "entrada"); m.n = n; m.prende(); peor = m.pelicula(dice, seg, .5); m.hasta("pgrep -x plasmashell", "escritorio detras", 120); P = mano(m); return peor
def entra(clave, n=8):
    m.escribe(clave); m.tecla("ret"); t = time.time()
    while time.time() - t < n and cerrada(): time.sleep(.4)
    return not cerrada()
def reinicia():
    m.sh("sync"); m.apaga()
# --- encender
peor = enciende(40); time.sleep(6); va("la sesion nace bloqueada", cerrada()); m.foto("portada"); va("el escritorio ya esta armado detras", m.sh("pgrep -x onda-isla; pgrep -x plasmashell", calla=True).count("\n") >= 1); va("poco negro al encender", peor <= 4)
m.sh("cat /run/onda/entra.conf; journalctl -b -u onda-quieta --no-pager | tail -12; ls -l /dev/fb0 /run/plymouth; cat /sys/class/graphics/fb0/name; journalctl -b --no-pager | grep -iE 'sddm|ksld|kscreenlocker' | cut -c1-200 | tail -25; systemctl --failed --no-legend")
va("una clave mala no entra", not entra("otracosa9", 4)); time.sleep(4); m.escribe("mareazul72"); time.sleep(.5); m.foto("foto-y-clave"); m.tecla("ret"); m.pelicula("despues-de-la-clave", 8, .3); va("con la clave entra", not cerrada()); m.sh("pkill onda-bienvenida"); time.sleep(3)
LL = "gdbus call --session -d org.kde.kwalletd6 -o /modules/kwalletd6 -m org.kde.KWallet.isOpen kdewallet; ls -la ~/.local/share/kwalletd"
va("el llavero se abre con la misma clave", "(true,)" in P(LL))
# --- ventanas de la vez pasada
m.abre("konsole"); m.abre("onda-textos"); m.abre("onda-calculadora"); time.sleep(9); m.foto("con-ventanas"); P("grep -A3 General /etc/xdg/ksmserverrc; systemd-run --user --quiet --collect gdbus call --session -d org.kde.Shutdown -o /Shutdown -m org.kde.Shutdown.logoutAndReboot"); m.pelicula("reinicio", 70, .5); m.hasta("pgrep -x plasmashell", "volvio sola", 200); time.sleep(25); m.tecla("shift"); time.sleep(3); va("abre tras reiniciar desde el escritorio", entra("mareazul72")); time.sleep(8); m.foto("sin-ventanas-viejas"); r = m.sh("pgrep -a -x konsole; pgrep -a -x kate; pgrep -a -f onda-calculadora | grep -v pgrep"); va("no vuelven las ventanas de antes", not re.search(r"^\d+ .*(konsole|kate|calculadora)", r, re.M))
# --- cambiar la clave
r = P(f"echo {shlex.quote(js.dumps({'actual': 'mareazul72', 'nueva': 'Sol de mayo 9'}))} | python3 -I /usr/lib/onda/persona.py clave"); va("cambia la clave", '"bien": true' in r); m.sh("sync; passwd -S tomas"); reinicia(); enciende(50, 30); time.sleep(8); va("la vieja ya no sirve", not entra("mareazul72", 4)); time.sleep(4); va("la nueva sirve despues de reiniciar", entra("Sol de mayo 9")); time.sleep(3); va("y abre el llavero de antes", "(true,)" in P(LL))
# --- PIN desde el encendido
r = P(f"echo {shlex.quote(js.dumps({'contrasena': 'Sol de mayo 9', 'clave': '4821'}))} | python3 -I /usr/lib/onda/pin.py pon pin"); va("pone el PIN", '"tipo": "pin"' in r); reinicia(); enciende(60, 30); time.sleep(8); m.tecla("shift"); time.sleep(2); m.foto("pin-al-encender"); va("el PIN sirve al encender", entra("4821")); time.sleep(3); va("el PIN tambien abre el llavero", "(true,)" in P(LL))
# --- el que escribe enseguida ve la bienvenida mientras el escritorio se arma
reinicia(); m = Maquina(d, None, "entrada"); m.n = 65; m.prende(); m.hasta("pgrep -x kscreenlocker_g", "la entrada", 200); time.sleep(3); m.escribe("4821"); time.sleep(.9); m.foto("saluda"); m.pelicula("bienvenido", 12, .3); m.hasta("pgrep -x plasmashell", "escritorio detras", 120); P = mano(m); time.sleep(6); va("escrito enseguida, entra igual", not cerrada())
P("loginctl lock-session"); time.sleep(5); m.tecla("shift"); time.sleep(2); m.foto("entrada-pin"); va("se abre con el PIN ya dentro", entra("4821"))
# --- el oido de Esparki se carga cuando la llaman: desde el disco y sin nada guardado tiene que ser un momento
r = m.sh("sync; echo 3 > /proc/sys/vm/drop_caches; cd /usr/lib/onda/esparki && python3 -B -c 'import time, voz; t = time.time(); o = voz.Oido(); o.calienta(); print(\"CARGA\", round(time.time() - t, 1))'", 120); t = re.search(r"CARGA ([\d.]+)", r); va("el oido carga rapido", bool(t) and float(t[1]) < 8)
# --- suspender en un modelo que no despierta: contesta siempre
m.sh("/usr/lib/onda/duerme.py sabido; cat /etc/systemd/sleep.conf.d/onda-no-duerme.conf | tail -2; busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager CanSuspend"); m.abre("/usr/bin/python3", "-I", "/usr/lib/onda/duerme.py", "ya"); time.sleep(5); m.foto("suspender-pregunta"); va("suspender pregunta", m.sh("pgrep -f onda-pregunta | head -1", 15, True).strip() != ""); m.tecla("ret"); time.sleep(7); va("en reposo queda bloqueada", cerrada()); m.foto("reposo"); m.tecla("shift"); time.sleep(3); va("y vuelve con el PIN", entra("4821")); m.sh("/usr/lib/onda/duerme.py normal"); time.sleep(2)
# --- cerrar sesion: la otra entrada
P("systemd-run --user --quiet --collect gdbus call --session -d org.kde.Shutdown -o /Shutdown -m org.kde.Shutdown.logout"); time.sleep(16); m.foto("cerro-sesion"); m.tecla("shift"); time.sleep(2); m.foto("entrada-sddm"); m.escribe("4821"); m.tecla("ret"); m.pelicula("entra-por-sddm", 14, .5); m.hasta("pgrep -x plasmashell", "escritorio", 60); time.sleep(8); va("por la entrada no pide la clave dos veces", not cerrada()); m.foto("adentro")
# --- apagar desde la pantalla de la clave
P("loginctl lock-session"); time.sleep(6); m.clic(1869, 1033); time.sleep(1.5); m.foto("menu-de-apagar"); m.sh("cat /run/onda/equipo.ini; systemd-analyze; systemd-analyze blame | head -12")
m.clic(1700, 965); time.sleep(1.5); m.foto("pide-confirmar"); m.clic(1700, 965); m.pelicula("reinicia-desde-ahi", 60, .5)
m.hasta("pgrep -x plasmashell", "otra vez", 200); time.sleep(5); va("se reinicio de verdad", float(m.sh("cut -d. -f1 /proc/uptime", calla=True).split()[-1]) < 150)
# --- un encendido cortado muestra el menu la vez siguiente
m.apaga(True); m = Maquina(d, None, "entrada"); m.n = 80; m.prende(); time.sleep(16); m.apaga(True); m = Maquina(d, None, "entrada"); m.n = 81; m.prende(); m.pelicula("despues-de-un-corte", 22, .5); m.hasta("pgrep -x plasmashell", "llega igual", 200); m.sh("journalctl -b --no-pager | grep -E '\\.qml:[0-9]+' | cut -c1-200 | sort | uniq -c | tail -8"); m.apaga(True); fin()
