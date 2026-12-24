"""Gaming a pantalla completa con un control de verdad para el kernel (uno virtual), en la sesion de prueba."""
import base64
from pasos import *
d = disco("control"); m = Maquina(d, f"{AQUI}/onda.iso", "control"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida; uname -r")
if os.environ.get("ARREGLOS") == "si":
    m.trae("usr/lib/onda/mando.py", "usr/lib/onda/juegos.py", "usr/lib/onda/modos.py", "usr/share/applications/onda-gaming.desktop", "usr/share/icons/Onda/scalable/apps/onda-gaming.svg", "usr/share/plasma/plasmoids/org.onda.juegos/contents/ui/main.qml")
    m.sh("cd /tmp; F=$(curl -s http://10.0.2.2:8124/ | grep -o 'onda-ajustes_[0-9.]*_amd64.deb' | head -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -2", 90)
m.sh("H=$(getent passwd 1000 | cut -d: -f6); S=$H/.local/share/Steam/steamapps; mkdir -p $S; i=10; for n in Uno Dos Tres Cuatro Cinco Seis Siete Ocho Nueve; do i=$((i+1)); printf '\"AppState\"\\n{\\n\"appid\" \"%s\"\\n\"name\" \"Juego %s\"\\n\"LastPlayed\" \"%s\"\\n\"SizeOnDisk\" \"9000000000\"\\n}\\n' $i $n $((1790000000-i)) > $S/appmanifest_$i.acf; done; chown -R 1000:1000 $H/.local/share/Steam; ls $S")
for t in [base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mandovirtual.py"), "rb").read()).decode()]:
    m.sh(": > /tmp/mv.b"); [m.sh(f"printf %s {t[i:i + 700]} >> /tmp/mv.b", 10, True) for i in range(0, len(t), 700)]; m.sh("base64 -d /tmp/mv.b > /tmp/mv.py; (setsid python3 -I /tmp/mv.py > /tmp/mv.log 2>&1 &); sleep 3; cat /tmp/mv.log; ls -l /dev/input/event*; getfacl -p $(ls -t /dev/input/event* | head -1)")


def usa(foto, *o, espera=1.6): m.sh(f"echo {' '.join(o)} >> /tmp/aprieta", 10, True); time.sleep(espera + .3 * len(o)); m.foto(foto)


m.abre("onda-gaming"); time.sleep(9); m.foto("inicio"); usa("tercero", "derecha", "derecha"); usa("palanca-sostenida", "palanca", espera=3); usa("biblioteca", "rb"); usa("opciones", "x", "abajo")
usa("buscar", "b", "y", "derecha", "a"); usa("abre", "b", "b", "a", espera=4); m.sh("cat ~onda/.config/onda-juegos.json; pgrep -af steam | head -3")
usa("escritorio", "b", "b", espera=3); r = m.sh("pgrep -c onda-gaming; pgrep -fc onda/mando.py")
m.sh("journalctl -b --no-pager | grep -iE 'qml:|Gaming.qml|mando.py|Traceback' | tail -8 | cut -c1-220"); m.apaga()
