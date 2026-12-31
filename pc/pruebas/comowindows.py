"""Los atajos que alguien trae de Windows: a que llevan hoy, y que los principales abran lo de Onda."""
from pasos import *
import base64
va, fin = cuenta(); m = Maquina(disco("comowindows"), f"{AQUI}/onda.iso", "comowindows"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(45); m.sh("pkill onda-bienvenida"); al_dia(m)
if os.environ.get("ARREGLOS") == "si":
    m.sh("sh -x /usr/lib/onda/asienta.sh 2>&1 | tail -4", 400); m.sh("ls -la /usr/share/kglobalaccel | grep -v onda-; loginctl terminate-user onda; sleep 4; systemctl restart sddm", 60)
    for _ in range(3):
        time.sleep(40)
        if m.sh("pgrep -x plasmashell", 15, True): break
        m.sh("systemctl restart sddm", 40)
    time.sleep(45); m.sh("pkill onda-bienvenida")
P = mano(m); G = r"""
import dbus
b = dbus.SessionBus(); k = b.get_object("org.kde.kglobalaccel", "/kglobalaccel"); T = {}
for c in k.allComponents(dbus_interface="org.kde.KGlobalAccel"):
    for x in b.get_object("org.kde.kglobalaccel", c).allShortcutInfos(dbus_interface="org.kde.kglobalaccel.Component"):
        for n in x[6]:
            if int(n): T.setdefault(int(n), []).append(f"{x[3]}: {x[1]}")
S, C, A, M = 0x02000000, 0x04000000, 0x08000000, 0x10000000
E = dict(Coma=0x2c, Pausa=0x01000008, Inicio=0x01000010, Intro=0x01000004, Supr=0x01000007, F1=0x01000030, F5=0x01000034, F8=0x01000037, F11=0x0100003a, Tab=0x01000001, Esc=0x01000000, Impr=0x01000009, Izq=0x01000012, Arriba=0x01000013, Der=0x01000014, Abajo=0x01000015, F4=0x01000033, Mas=0x2b, Igual=0x3d, Menos=0x2d, Punto=0x2e, Espacio=0x20)
for l in "M+A M+B M+C M+D M+A+D M+E M+F M+G M+H M+I M+J M+K M+L M+M M+S+M M+N M+O M+P M+Q M+C+Q M+R M+S M+S+S M+S+T M+T M+U M+V M+C+V M+W M+X M+Y M+Z M+Punto M+Coma M+Pausa M+Espacio M+C+Espacio M+Tab M+Esc M+Inicio M+Mas M+Igual M+Menos M+Impr M+A+Impr M+A+R M+S+R M+S+V M+S+Z M+C+S+B M+C+C M+C+Intro M+C+O M+C+D M+C+F4 M+C+Izq M+C+Der M+C+F M+Izq M+Der M+Arriba M+Abajo M+S+Izq M+S+Der M+S+Arriba M+S+Abajo M+1 M+2 M+3 M+9 M+0 M+S+1 M+C+1 M+A+1 M+A+K C+Esc C+S+Esc C+A+Supr C+A+Tab A+Tab A+S+Tab A+Esc A+F4 A+Espacio A+F8 Impr A+Impr C+Impr M+F1 F1 F5 F11 A+Intro".split():
    *mo, t = l.split("+"); n = sum({"S": S, "C": C, "A": A, "M": M}[z] for z in mo) | (E.get(t) or ord(t)); print("ATAJO", l.replace("M+", "Win+", 1) if l[0] == "M" else l, "=>", " / ".join(T.get(n, ["(nada)"])))
"""
r = P(f"echo {base64.b64encode(G.encode()).decode()} | base64 -d > /tmp/g.py; python3 /tmp/g.py", 60, True); r = m.sh("cat /tmp/sal", 20, True); print(r)
Q = {"Win+Z": "Elegir div", "Win+S+Z": "una mano", "Win+S+M": "Traer lo", "Win+Inicio": "Dejar solo", "Win+W": "vistazo", "Win+Coma": "vistazo", "Win+Pausa": "Acerca", "Win+C+O": "Teclado en", "Win+C+C": "grises", "Win+C+S+B": "Destrabar", "Win+C+V": "Sonido", "Win+C+Q": "Ayuda", "Win+C+Intro": "Ayudas", "Win+S+1": "Abrir otra", "Win+S+Arriba": "vertical", "C+Esc": "", "C+A+Tab": "general", "A+Esc": "fondo", "A+Espacio": "Men", "Win+A+Impr": "Capturar la", "C+Impr": "Capturar toda", "Win+E": "Archivos", "Win+S": "Buscar", "Win+Q": "Buscar", "Win+R": "Buscar", "Win+A": "Panel r", "Win+N": "Hora", "Win+H": "Dictar", "Win+K": "Red", "Win+U": "Accesibilidad", "Win+X": "Herramientas", "Win+C": "Esparki", "Win+M": "KWin", "Win+Tab": "general", "Win+Arriba": "Maximizar", "Win+Abajo": "Minimizar", "Win+C+D": "Escritorio nuevo", "Win+C+F4": "Cerrar este", "Win+S+R": "Resumir", "C+S+Esc": "Tareas", "Win+Esc": "Tareas"}
for t, quiere in Q.items():
    l = next((l.split("=> ")[1] for l in r.splitlines() if f" {t} =>" in l), "(nada)"); va(f"{t} es de {quiere or 'su widget'} y de nadie mas", quiere.lower() in l.lower() and " / " not in l and "(nada)" not in l)
m.sh("ls -la /home/onda; find /home/onda -maxdepth 1 -name '$*' -printf '%f %u %TT\\n'; journalctl -b --no-pager | grep -i 'atajos' | tail -5 | cut -c1-200")
for t, quien in ((("meta_l", "e"), "bin/onda-archivos|onda-archivos"), (("ctrl", "shift", "esc"), "onda-tareas"), (("meta_l", "i"), "onda-ajustes")):
    m.tecla(*t); time.sleep(8); m.foto("-".join(t)); va("+".join(t) + " abre " + quien.split("|")[-1], m.sh(f"pgrep -f '[o]nda-{quien.split('onda-')[-1]}'", calla=True).strip() != ""); m.sh(f"pkill -f '[o]nda-{quien.split('onda-')[-1]}'"); time.sleep(2)
m.tecla("meta_l", "s"); time.sleep(4); m.escribe("mouse"); time.sleep(2); m.foto("buscar"); m.tecla("esc"); time.sleep(1); m.tecla("esc"); time.sleep(1)
for t in ("a", "n", "tab"): m.tecla("meta_l", t); time.sleep(4); m.foto("win-" + t); m.tecla("esc"); time.sleep(2)
m.abre("onda-calculadora"); time.sleep(6); m.tecla("meta_l", "up"); time.sleep(3); m.foto("arriba"); m.tecla("meta_l", "down"); time.sleep(3); m.foto("abajo"); m.sh("pkill -f '[o]nda-calculadora'")
D = lambda: P("busctl --user get-property org.kde.KWin /VirtualDesktopManager org.kde.KWin.VirtualDesktopManager count"); u = D(); m.tecla("meta_l", "ctrl", "d"); time.sleep(4); d = D(); m.tecla("meta_l", "ctrl", "f4"); time.sleep(4); t = D(); print(u, d, t); va("otro escritorio y cerrarlo", u.strip()[-1:] != d.strip()[-1:] and u.strip()[-1:] == t.strip()[-1:])
m.abre("onda-calculadora"); time.sleep(6); m.abre("onda-notas"); time.sleep(6); m.tecla("meta_l", "z"); time.sleep(3); m.foto("elegir-division"); m.clic(845, 135); time.sleep(4); m.foto("dividida"); m.tecla("esc"); time.sleep(1)
B = lambda: P("cat > /tmp/b.js <<'X'\nprint('BAJAS ' + workspace.windowList().filter(w => w.normalWindow && w.minimized && /onda-(calculadora|notas)/.test(w.resourceClass)).length)\nX\nI=$(qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/b.js b$RANDOM); qdbus6 org.kde.KWin /Scripting/Script$I org.kde.kwin.Script.run; sleep 1; journalctl -b --no-pager -o cat | grep 'BAJAS ' | tail -1")
m.tecla("meta_l", "m"); time.sleep(3); va("Win+M baja todo", "BAJAS 2" in B()); m.tecla("meta_l", "shift", "m"); time.sleep(3); va("Win+Shift+M lo trae", "BAJAS 0" in B()); m.tecla("meta_l", "home"); time.sleep(3); va("Win+Inicio deja una", "BAJAS 1" in B()); m.tecla("meta_l", "home"); time.sleep(2)
m.tecla("alt", "spc"); time.sleep(3); m.foto("alt-espacio"); m.tecla("esc"); m.tecla("meta_l", "ctrl", "c"); time.sleep(4); m.foto("grises"); m.tecla("meta_l", "ctrl", "c"); time.sleep(2); m.tecla("ctrl", "esc"); time.sleep(3); m.foto("ctrl-esc"); m.tecla("esc"); m.sh("pkill onda-notas; pkill onda-calculadora")
va("Dolphin no se abrio", m.sh("pgrep -x dolphin", calla=True).strip() == ""); m.abre("onda-bienvenida", "vienes"); time.sleep(9); m.foto("vienes"); m.apaga(True); fin()
