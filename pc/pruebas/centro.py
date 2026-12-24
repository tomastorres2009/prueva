"""El centro de seguridad en una PC instalada: conexiones, permisos, integridad con un programa alterado, accesos y puntos, todo por la pantalla."""
from pasos import *
d = disco("centro"); m = Maquina(d, f"{AQUI}/onda.iso", "centro"); al_instalador(m); m.clic(641, 325); time.sleep(3); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "centro"); m.n = 30; m.prende(); time.sleep(8); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); time.sleep(12)
m.escribe("equivocada"); m.tecla("ret"); time.sleep(5); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 120); time.sleep(35); m.sh("pkill onda-bienvenida; systemctl stop packagekit; ls /etc/apt/sources.list.d; ls /packages 2>&1 | head -2")
if os.environ.get("ARREGLOS") == "si":
    U = "usr/lib/onda/"; m.trae(U + "centro.py", U + "guardia.py", U + "raiz.py", U + "puntos.py", "usr/share/polkit-1/actions/org.onda.puntos.policy")
    m.sh("cd /tmp && curl -fsS -O http://10.0.2.2:8124/$(curl -fsS http://10.0.2.2:8124/ | grep -o 'onda-ajustes_[^\"<]*deb' | head -1) && dpkg -i onda-ajustes*.deb 2>&1 | tail -2; time /usr/lib/onda/centro.py anota; wc -c /usr/share/onda/integridad.json; head -20 /usr/share/onda/integridad.json; systemctl restart onda-guardia", 400)
m.sh("flatpak install -y --noninteractive flathub org.videolan.VLC 2>&1 | tail -2", 700); m.sh("printf x >> /usr/bin/kcalc; dpkg -S /usr/bin/kcalc")
m.abre("google-chrome-stable", "--no-first-run", "https://es.wikipedia.org"); time.sleep(15)


def clave():
    time.sleep(4); m.foto("pide-clave"); m.escribe("mareazul72"); m.tecla("ret")


def pagina(p, espera=6): m.sh("pkill onda-defensa; true", 10, True); m.abre("onda-defensa", p); time.sleep(espera); m.foto(p)


pagina("conexiones", 8); m.clic(1200, 420); time.sleep(1.5); m.foto("conexiones-abierta"); m.como("/usr/lib/onda/centro.py conexiones | cut -c1-900"); m.sh("pkill chrome")
pagina("permisos", 9); m.clic(1000, 400); time.sleep(1.5); m.foto("permisos-abierta"); m.como("/usr/lib/onda/centro.py permisos"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC archivos no"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC red no"); m.como("flatpak info --show-permissions org.videolan.VLC"); m.como("/usr/lib/onda/centro.py permiso org.videolan.VLC archivos si")
pagina("accesos"); m.sh("journalctl -q --since '-1 hour' SYSLOG_FACILITY=4 + SYSLOG_FACILITY=10 --no-pager | grep -iE 'auth|session opened|COMMAND' | cut -c1-200 | tail -14")
pagina("integridad"); m.clic(1530, 250); time.sleep(8); m.foto("revisando")
m.como("sh -c 'time /usr/lib/onda/centro.py integridad' | grep -v hechos | head -40", espera=900); time.sleep(20); m.foto("revisado")
pagina("volver"); m.clic(1500, 250); clave(); time.sleep(6); m.foto("guardando")
t = time.time()
while time.time() - t < 900 and m.sh("pgrep -f puntos.py | wc -l", 15, True).split("\n")[-1] != "0": time.sleep(10)
time.sleep(4); m.foto("guardado"); m.sh("/usr/lib/onda/puntos.py lista; systemctl --failed --no-legend; journalctl -b --no-pager | grep -iE 'guardia|centro.py|qml|onda-defensa' | tail -20 | cut -c1-200"); m.apaga()
