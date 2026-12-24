"""El centro de seguridad en una PC instalada: conexiones, permisos, integridad con un programa alterado, accesos y puntos, todo por la pantalla."""
from pasos import *
d = disco("centro"); m = Maquina(d, f"{AQUI}/onda.iso", "centro"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "centro"); m.n = 30; m.prende(); time.sleep(8); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); time.sleep(12)
m.escribe("equivocada"); m.tecla("ret"); time.sleep(5); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 120); time.sleep(35)
m.sh("pkill onda-bienvenida; cat /etc/os-release | head -2; cat /usr/share/onda/integridad.json; journalctl -b -u onda-guardia --no-pager | tail -3")
m.sh("flatpak install -y --noninteractive flathub org.videolan.VLC 2>&1 | tail -2", 700); m.sh("printf x >> /usr/bin/kcalc; dpkg -S /usr/bin/kcalc")
m.abre("google-chrome-stable", "--no-first-run", "https://es.wikipedia.org"); time.sleep(15)


def clave():
    time.sleep(4); m.foto("pide-clave"); m.escribe("mareazul72"); m.tecla("ret")


def pagina(p, espera=6): m.como("qdbus6 org.freedesktop.ScreenSaver /ScreenSaver SimulateUserActivity"); m.sh("pkill onda-defensa; true", 10, True); m.abre("onda-defensa", p); time.sleep(espera); m.foto(p)


pagina("conexiones", 8); m.clic(1200, 420); time.sleep(1.5); m.foto("conexiones-abierta"); m.como("/usr/lib/onda/centro.py conexiones | cut -c1-900"); m.sh("pkill chrome")
pagina("permisos", 9); m.clic(1000, 400); time.sleep(1.5); m.foto("permisos-abierta"); m.como("/usr/lib/onda/centro.py permisos"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC archivos no"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC red no"); m.como("flatpak info --show-permissions org.videolan.VLC"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC archivos si")
pagina("accesos"); m.sh("journalctl -q --since '-1 hour' SYSLOG_FACILITY=4 + SYSLOG_FACILITY=10 --no-pager | grep -iE 'auth|session opened|COMMAND' | cut -c1-200 | tail -14")
pagina("integridad"); m.clic(1509, 283); time.sleep(5); m.foto("revisando")
t = time.time()
while time.time() - t < 700 and m.sh('pgrep -f "centro.py integridad" | wc -l', 15, True).split("\n")[-1] != "0": time.sleep(5); m.como("qdbus6 org.freedesktop.ScreenSaver /ScreenSaver SimulateUserActivity", calla=True)
print(f"revisar tardo {time.time() - t:.0f} s"); time.sleep(2); m.foto("revisado"); m.clic(1045, 457); clave(); time.sleep(50); m.foto("reparado"); m.sh("dpkg --verify kcalc; echo verificado")
pagina("volver"); m.clic(1500, 283); clave(); time.sleep(6); m.foto("guardando")
t = time.time()
while time.time() - t < 900 and m.sh("pgrep -f puntos.py | wc -l", 15, True).split("\n")[-1] != "0": time.sleep(8); m.como("qdbus6 org.freedesktop.ScreenSaver /ScreenSaver SimulateUserActivity", calla=True)
time.sleep(4); m.foto("guardado"); m.sh("/usr/lib/onda/puntos.py lista"); m.sh("echo roto > /etc/onda-roto; mv /usr/bin/kcalc /usr/bin/kcalc.roto")
m.clic(1020, 458); time.sleep(1.5); m.foto("seguro"); m.clic(1020, 458); clave(); time.sleep(75); m.foto("volvio")
r = m.sh("ls /etc/onda-roto /usr/bin/kcalc*; systemctl --failed --no-legend; journalctl -b --no-pager | grep -iE 'guardia.py|centro.py|puntos.py|qml:|Traceback' | tail -20 | cut -c1-200"); m.sh("time systemctl restart onda-guardia", 120); t = time.time(); m.apaga(); print(f"apagar tardo {time.time() - t:.0f} s")
if "kcalc.roto" in r or "cannot access '/etc/onda-roto'" not in r: raise SystemExit("volver desde la pantalla no funciono")
