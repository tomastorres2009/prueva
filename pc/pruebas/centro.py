"""El centro de seguridad en una PC instalada: conexiones, permisos, integridad con un programa alterado, accesos y puntos, todo por la pantalla."""
from pasos import *
d = disco("centro"); m = Maquina(d, f"{AQUI}/onda.iso", "centro"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 120); time.sleep(35)
m.sh("pkill onda-bienvenida; systemctl stop packagekit; echo onda:mareazul72 | chpasswd; rm -f /etc/sudoers.d/live* /etc/polkit-1/rules.d/*live* /usr/share/polkit-1/rules.d/*live*; ls /etc/sudoers.d /etc/polkit-1/rules.d /usr/share/polkit-1/rules.d; systemctl restart polkit")
m.como("sh -c 'echo mal | sudo -S -k id; echo mareazul72 | sudo -S -k id' 2>&1 | tail -3")
if os.environ.get("ARREGLOS") == "si":
    U = "usr/lib/onda/"; m.trae(U + "centro.py", U + "guardia.py", U + "raiz.py", U + "puntos.py", "usr/share/polkit-1/actions/org.onda.puntos.policy")
    m.sh("cd /tmp && curl -fsS -O http://10.0.2.2:8124/$(curl -fsS http://10.0.2.2:8124/ | grep -o 'onda-ajustes_[^\"<]*deb' | head -1) && dpkg -i onda-ajustes*.deb 2>&1 | tail -2; time /usr/lib/onda/centro.py anota; wc -c /usr/share/onda/integridad.json; head -20 /usr/share/onda/integridad.json; systemctl restart onda-guardia", 400)
m.sh("flatpak install -y --noninteractive flathub org.videolan.VLC 2>&1 | tail -2", 700); m.sh("printf x >> /usr/bin/kcalc; dpkg -S /usr/bin/kcalc")
m.abre("google-chrome-stable", "--no-first-run", "https://es.wikipedia.org"); time.sleep(15)


def clave():
    time.sleep(4); m.foto("pide-clave"); m.escribe("mareazul72"); m.tecla("ret")


def pagina(p, espera=6): m.como("qdbus6 org.freedesktop.ScreenSaver /ScreenSaver SimulateUserActivity"); m.sh("pkill onda-defensa; true", 10, True); m.abre("onda-defensa", p); time.sleep(espera); m.foto(p)


pagina("conexiones", 8); m.clic(1200, 420); time.sleep(1.5); m.foto("conexiones-abierta"); m.como("/usr/lib/onda/centro.py conexiones | cut -c1-900"); m.sh("pkill chrome")
pagina("permisos", 9); m.clic(1000, 400); time.sleep(1.5); m.foto("permisos-abierta"); m.como("/usr/lib/onda/centro.py permisos"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC archivos no"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC red no"); m.como("flatpak info --show-permissions org.videolan.VLC"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC archivos si")
pagina("accesos"); m.sh("journalctl -q --since '-1 hour' SYSLOG_FACILITY=4 + SYSLOG_FACILITY=10 --no-pager | grep -iE 'auth|session opened|COMMAND' | cut -c1-200 | tail -14")
pagina("integridad"); m.clic(1530, 250); time.sleep(8); m.foto("revisando")
t = time.time()
while time.time() - t < 400 and m.sh('pgrep -f "centro.py integridad" | wc -l', 15, True).split("\n")[-1] != "0": time.sleep(5); m.como("qdbus6 org.freedesktop.ScreenSaver /ScreenSaver SimulateUserActivity", calla=True)
print(f"revisar tardo {time.time() - t:.0f} s"); time.sleep(2); m.foto("revisado"); m.clic(990, 505); clave(); time.sleep(45); m.foto("reparado"); m.sh("dpkg --verify kcalc; echo verificado")
pagina("volver"); m.sh("systemctl --failed --no-legend; time systemctl restart onda-guardia; journalctl -b --no-pager | grep -iE 'guardia.py|centro.py|qml:|Traceback' | tail -20 | cut -c1-200", 120); m.apaga(True)
