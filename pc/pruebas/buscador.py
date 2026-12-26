"""El menu de inicio encuentra las cosas por como se llamaban en Windows; tambien la terminal y Esparki."""
from pasos import *
from nuevo import raton
def boton(m, si): m.qmp("input-send-event", events=[{"type": "btn", "data": {"down": si, "button": "left"}}]); time.sleep(.1)
import base64
va, fin = cuenta(); m = Maquina(disco("buscador"), f"{AQUI}/onda.iso", "buscador"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(45); P = mano(m); m.sh("pkill onda-bienvenida"); al_dia(m)
m.como("busctl --user call org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus ReloadConfig"); m.sh("apt-get update 2>&1 | tail -1; DEBIAN_FRONTEND=noninteractive apt-get install -y qml-qt6 2>&1 | tail -1", 200)
Q = """import QtQuick
import org.kde.plasma.private.kicker as Kicker
Item { id: r; property var q: %s; property int i: -1
    Kicker.RunnerModel { id: b; mergeResults: true }
    Timer { interval: 1500; running: true; repeat: true; onTriggered: { if (r.i >= 0) { const l = []; const x = b.count > 0 ? b.modelForRow(0) : null; for (let k = 0; x && k < Math.min(x.count, 5); ++k) l.push(x.data(x.index(k, 0), Qt.DisplayRole)); console.log("SALE " + r.q[r.i] + " => " + l.join(" | ")) } if (++r.i >= r.q.length) Qt.quit(); else b.query = r.q[r.i] } } }"""
N = {"paint": "Pizarra", "panel de control": "Ajustes", "administrador de tareas": "Tareas", "cmd": "Terminal", "windows update": "Actualizaciones", "word": "Writer", "excel": "Calc", "desinstalar": "Apps", "firewall": "Cortafuegos", "recortes": "captura", "explorador de archivos": "Archivos", "bloc de notas": "Notas", "resolucion": "Pantalla", "mouse": "Teclado", "armoury crate": "Mi PC", "restaurar sistema": "Volver", "bluetooth": "Bluetooth", "cortana": "Esparki", "formatear": "USB", "apagar": "Apagar", "calculadora": "Calculadora", "teclado": "Teclado", "2+2": "4", "firefox": "Firefox"}
import json
m.sh(f"echo {base64.b64encode((Q % json.dumps(list(N), ensure_ascii=False)).encode()).decode()} | base64 -d > /tmp/q.qml; chmod 644 /tmp/q.qml")
P("QT_FORCE_STDERR_LOGGING=1 timeout 80 /usr/lib/qt6/bin/qml /tmp/q.qml 2>&1 | grep -oE 'SALE.*|rror.*|not installed.*'; true", 100, True); r = m.sh("cat /tmp/sal", 20, True); print(r)
for n, quiere in N.items():
    l = next((x for x in r.splitlines() if x.startswith(f"SALE {n} =>")), ""); va(f"«{n}» encuentra {quiere}", quiere.lower() in l.lower())
for n in N:   # nada sale dos veces, y lo que se escribio entero va de primero
    l = next((x for x in r.splitlines() if x.startswith(f"SALE {n} =>")), "=>").split("=>", 1)[1].split("|"); l = [x.strip() for x in l]; va(f"«{n}» sin repetidos", len(set(l)) == len(l))
    if n not in ("calculadora", "teclado", "2+2", "firefox", "word", "excel", "bluetooth", "desinstalar"): va(f"«{n}» de primero", N[n].lower() in l[0].lower())
for n in ("paint", "panel de control"):
    m.tecla("meta_l"); time.sleep(3); m.escribe(n); time.sleep(3); m.foto(n.replace(" ", "-")); m.tecla("ret"); time.sleep(8); m.foto(n.replace(" ", "-") + "-abre"); va(f"Enter abre {n}", m.sh({"paint": "pgrep -f bin/onda-estudio", "panel de control": "pgrep -f bin/onda-ajustes"}[n]).strip() != ""); m.sh("pkill -f bin/onda-estudio; pkill -f bin/onda-ajustes"); time.sleep(2)
m.abre("onda-estudio", "pizarra"); time.sleep(8)
m.foto("pizarra")
va("la terminal", "Abriendo" in P("onda busca visor de eventos")); time.sleep(3); m.foto("visor"); m.sh("pkill -f bin/onda-defensa"); P("onda esparki abre agregar o quitar programas", 60); va("Esparki", m.sh("sleep 3; pgrep -f 'bin/onda-ajustes apps'").strip() != ""); time.sleep(4); m.foto("programas")
m.sh("journalctl -b --no-pager | grep -iE 'busca.py|krunner' | tail -8 | cut -c1-200"); m.apaga(True); fin()
