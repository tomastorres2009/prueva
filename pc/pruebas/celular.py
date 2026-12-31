"""El celular de Android: que abra con su cuerpo, que la pantalla quede en el hueco, girar, las teclas, cerrar y que vuelva a la forma de ventanas."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("celular"), f"{AQUI}/onda.iso", "celular"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(50); m.sh("pkill onda-bienvenida"); al_dia(m)
if os.environ.get("ARREGLOS") == "si":      # el complemento de KWin solo entra al empezar la sesion
    m.sh("cd /tmp; F=$(curl -s http://10.0.2.2:8124/ | grep -o 'onda-vidrio_[0-9.]*_amd64.deb' | sort -V | tail -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F | tail -1; loginctl terminate-user onda; sleep 4; systemctl restart sddm", 90)
    for _ in range(3):
        time.sleep(40)
        if m.sh("pgrep -x plasmashell", 15, True): break
        m.sh("systemctl restart sddm", 40)
    time.sleep(45); m.sh("pkill onda-bienvenida")
P = mano(m)
P("cat > /tmp/v.js <<'X'\nfor (const w of workspace.windowList()) if (/waydroid|onda-celular/i.test(w.resourceClass)) print('VENTANA', w.resourceClass, JSON.stringify(w.frameGeometry), w.minimized, w.active);\nX\ntrue")
def ve():
    r = P("I=$(qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/v.js v$RANDOM); T=$(date '+%F %T'); qdbus6 org.kde.KWin /Scripting/Script$I org.kde.kwin.Script.run; sleep 2; journalctl -b --no-pager --since \"$T\" -o cat | grep VENTANA | sort -u")
    d = {}
    for l in r.splitlines():
        q = re.search(r"VENTANA (\S+) (\{.*?\})", l)
        if q: d["cuerpo" if "celular" in q[1] else "android"] = json.loads(q[2])
    print(d, flush=True); return d
def dentro(d): return len(d) == 2 and abs(d["android"]["x"] - d["cuerpo"]["x"] - 12) < 2 and abs(d["android"]["y"] - d["cuerpo"]["y"] - 16) < 2 and abs(d["cuerpo"]["width"] - d["android"]["width"] - 86) < 2
import json, re
m.abre("onda-celular"); time.sleep(6); m.foto("despertando")
for _ in range(30):
    time.sleep(10); d = ve()
    if len(d) == 2: break
time.sleep(25); m.foto("abierto"); d = ve(); va("la pantalla queda en el hueco", dentro(d)); va("es de celular", len(d) == 2 and d["android"]["height"] > d["android"]["width"] * 1.8); m.sh("waydroid shell -- wm size; waydroid shell -- wm density", 40)
c = d.get("cuerpo") or {"x": 0, "y": 0, "width": 480, "height": 900}; E = 1920 / 1828.57
def boton(n): m.clic(int((c["x"] + c["width"] - 27) * E), int((c["y"] + n) * E))
P("onda android"); m.clic(int((c["x"] + 60) * E), int((c["y"] + c["height"] - 110) * E)); time.sleep(9); m.foto("app"); P("qdbus6 org.kde.KWin /org/onda/Dedos org.onda.Dedos.CelularTecla 172"); time.sleep(4); m.foto("inicio")
boton(18 + 8 + 86 + 5 + 88 + 21); time.sleep(12); m.foto("girado"); d = ve(); va("girado entra acostado", dentro(d) and d["android"]["width"] > d["android"]["height"] * 1.6); m.sh("waydroid shell -- wm size", 30)
ANTES = d
for k in range(4):      # ida y vuelta varias veces: antes fallaba de a ratos
    c = ANTES.get("cuerpo") or c; boton(18 + 8 + 86 + 5 + 88 + 21); time.sleep(6); d = ve(); eran = ANTES["android"]["width"] > ANTES["android"]["height"]; va(f"gira otra vez {k + 1}", dentro(d) and (d["android"]["width"] > d["android"]["height"]) != eran); ANTES = d
P("I=$(qdbus6 org.kde.KWin /org/onda/Dedos org.onda.Dedos.CelularEntera)"); time.sleep(8); m.foto("entera"); P("qdbus6 org.kde.KWin /org/onda/Dedos org.onda.Dedos.CelularEntera"); time.sleep(8); d = ve(); va("vuelve al telefono", dentro(d))
P("pkill -x onda-celular"); time.sleep(5); m.foto("cerrado"); d = ve(); va("se cierran juntas", not d)
P("onda android; /usr/lib/onda/android.py forma ventanas; /usr/lib/onda/android.py abre com.android.settings; sleep 20", 300); m.foto("en-ventana"); m.sh("free -m; journalctl -b --no-pager | grep -iE 'kwin.*(crash|segf)|onda-celular' | tail -5 | cut -c1-200"); m.apaga(True); fin()
