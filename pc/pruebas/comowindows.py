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
E = dict(Tab=0x01000001, Esc=0x01000000, Impr=0x01000009, Izq=0x01000012, Arriba=0x01000013, Der=0x01000014, Abajo=0x01000015, F4=0x01000033, Mas=0x2b, Igual=0x3d, Menos=0x2d, Punto=0x2e, Espacio=0x20)
for l in "M+E M+D M+L M+Tab M+M M+R M+P M+X M+I M+S M+A M+K M+N M+Q M+H M+U M+V M+G M+C M+W M+Punto M+Espacio M+Esc M+S+S M+Izq M+Der M+Arriba M+Abajo M+S+Izq M+S+Der M+C+D M+C+Izq M+C+Der M+C+F4 A+F4 A+Tab C+S+Esc Impr M+Impr A+Impr M+Mas M+Igual M+Menos M+1 M+2 M+9".split():
    *mo, t = l.split("+"); n = sum({"S": S, "C": C, "A": A, "M": M}[z] for z in mo) | (E.get(t) or ord(t)); print("ATAJO", l.replace("M+", "Win+", 1) if l[0] == "M" else l, "=>", " / ".join(T.get(n, ["(nada)"])))
"""
r = P(f"echo {base64.b64encode(G.encode()).decode()} | base64 -d > /tmp/g.py; python3 /tmp/g.py", 60, True); r = m.sh("cat /tmp/sal", 20, True); print(r)
va("Windows + E es de Archivos y de nadie mas", "Win+E => Archivos: Archivos" in r and "/" not in next((l for l in r.splitlines() if "Win+E =>" in l), "/"))
for t, quien in ((("meta_l", "e"), "bin/onda-archivos|onda-archivos"), (("ctrl", "shift", "esc"), "onda-tareas"), (("meta_l", "i"), "onda-ajustes")):
    m.tecla(*t); time.sleep(8); m.foto("-".join(t)); va("+".join(t) + " abre " + quien.split("|")[-1], m.sh(f"pgrep -f '[o]nda-{quien.split('onda-')[-1]}'", calla=True).strip() != ""); m.sh(f"pkill -f '[o]nda-{quien.split('onda-')[-1]}'"); time.sleep(2)
va("Dolphin no se abrio", m.sh("pgrep -x dolphin", calla=True).strip() == ""); m.abre("onda-bienvenida", "vienes"); time.sleep(9); m.foto("vienes"); m.apaga(True); fin()
