"""Esparki en Wayland de verdad: la llaman por su nombre, dicta mientras se habla y el chat contesta escrito. El microfono es un parlante de mentira por donde suena una voz."""
from pasos import *
import json as js, re
va, fin = cuenta(); m = Maquina(disco("esparki"), f"{AQUI}/onda.iso", "esparki"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m)
m.sh("cd /tmp; F=$(curl -s http://10.0.2.2:8124/ | grep -o 'onda-vidrio_[0-9.]*_amd64.deb' | sort -V | tail -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -1; apt-get update -q 2>&1 | tail -1; apt-get install -y -q python3-onnxruntime 2>&1 | tail -2", 400)
m.sh("systemctl stop sddm; for i in $(seq 40); do pgrep -u 1000 >/dev/null || break; sleep .5; done; systemctl start sddm", 60); time.sleep(15); m.hasta("pgrep -x plasmashell", "escritorio otra vez", 200); time.sleep(40); m.sh("pkill onda-bienvenida"); P = mano(m)
P("kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false; qdbus6 org.freedesktop.ScreenSaver /ScreenSaver configure; pactl load-module module-null-sink sink_name=mic; pactl load-module module-null-sink sink_name=sale; pactl set-default-sink sale; pactl set-default-source mic.monitor; pactl info | tail -4")
HAZ = r'''
import sys, wave, array; sys.path[:0] = ["/usr/lib/onda/esparki", "/usr/lib/onda/voz"]; import voz; b = voz.Boca(); t = b.prepara()
for n, x in {"llama": "Oye Esparki", "orden": "Oye Esparki, abre la calculadora", "hora": "¿Qué hora es?", "nada": "Oye, es parte de la tarea de mañana y hay que entregarla temprano", "uno": "Hola, estoy probando el dictado de mi computador", "dos": "y parece que escribe muy rápido todo lo que digo", "tres": "punto y aparte", "cuatro": "esta es la segunda línea"}.items():
    a = t.generate(x, sid=0, speed=1.0); w = wave.open(f"/tmp/v-{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sample_rate); w.writeframes(array.array("h", (int(max(-1, min(1, s)) * 14000) for s in a.samples)).tobytes())
'''
P("cat > /tmp/haz.py <<'X'\n" + HAZ + "\nX\npython3 /tmp/haz.py; ls /tmp/v-*.wav | wc -l", 120); P("pkill -f esparki/servicio.py; sleep 1; systemd-run --user --quiet --unit=esp -E ONDA_PRUEBA=1 /usr/bin/python3 -I /usr/lib/onda/esparki/servicio.py"); time.sleep(20)
E = "gdbus call --session -d org.onda.Esparki -o /org/onda/Esparki -m org.onda.Esparki."
def di(*n): P("; ".join(f"paplay -d mic /tmp/v-{x}.wav" if isinstance(x, str) else f"sleep {x}" for x in n), 60)
def estado(): r = P(E + "Estado", calla=True); i, j = r.find("{"), r.rfind("}"); return js.loads(r[i:j + 1].replace("\\'", "'")) if i >= 0 and r.count("{") == r.count("}") else {"r": r}
def dijo(): return m.sh("H=$(getent passwd 1000 | cut -d: -f6); cat $H/.local/share/esparki/charla.json | tail -c 900", calla=True)
m.sh("journalctl --user-unit esp _UID=1000 --no-pager | tail -5"); di("nada", 2); time.sleep(4); print("CHARLA:", dijo()); va("no se engaña con una frase parecida", "tarea" not in dijo() and "temprano" not in dijo())
di("orden"); time.sleep(1); m.foto("oyo-la-orden"); time.sleep(9); print("CHARLA:", dijo()); va("con la orden pegada la cumple", m.sh("pgrep -c onda-calculado", calla=True).strip()[-1:] not in ("", "0")); m.foto("calculadora"); m.sh("pkill onda-calculado")
time.sleep(4); di("llama", .3); m.foto("la-llaman"); di("hora"); time.sleep(7); r = dijo(); va("la llaman y contesta la hora", bool(re.search(r"hora", r, re.I))); m.foto("contesto"); print(r[-400:]); time.sleep(8)
# --- dictado ---
P("echo > ~/dicta.txt"); m.abre("sh", "-c", "'kwrite ~/dicta.txt'"); time.sleep(14); m.foto("editor"); P(E + "Dicta"); time.sleep(1.5); P("systemd-run --user --quiet --collect sh -c 'paplay -d mic /tmp/v-uno.wav; sleep .4; paplay -d mic /tmp/v-dos.wav'; sleep 3.2"); m.foto("dictando"); time.sleep(7); di("tres", 1.6, "cuatro"); time.sleep(4); m.foto("dictado"); print(P(E + "Estado | grep -o 'fase[^,]*'")); P("python3 -I /usr/lib/onda/lector.py calla"); time.sleep(2)
m.tecla("ctrl", "a"); m.tecla("ctrl", "c"); time.sleep(1); r = P("wl-paste"); print("DICTADO:", r); va("el dictado escribe lo que se dijo", "dictado" in r.lower() and "rápido" in r.lower() and "segunda" in r.lower()); m.sh("pkill kwrite")
m.abre("google-chrome-stable", "--no-first-run", "about:blank"); time.sleep(14); m.tecla("ctrl", "l"); P(E + "Dicta"); time.sleep(1); di("uno"); time.sleep(5); m.foto("dictado-en-chrome"); P("python3 -I /usr/lib/onda/lector.py calla"); time.sleep(1); m.tecla("ctrl", "a"); m.tecla("ctrl", "c"); time.sleep(1); va("dicta en Chrome", "dictado" in P("wl-paste").lower()); m.sh("pkill chrome")
# --- el chat ---
m.abre("onda-esparki"); time.sleep(6); m.escribe("cuanto es 12 por 12"); m.tecla("ret"); t = time.time(); time.sleep(1.2); r = P("pactl list short sink-inputs; true"); m.foto("chat"); va("el chat contesta sin hablar", "144" in dijo() and not re.search(r"^\d+\t", r, re.M)); m.sh("pkill onda-esparki")
m.sh("journalctl _UID=1000 --no-pager | grep -E 'llamado |atento|trabaja|llamador|boca:|Traceback|Error' | tail -40 | cut -c1-200; ps -o rss,pcpu,args -C python3 | grep servicio"); fin()
