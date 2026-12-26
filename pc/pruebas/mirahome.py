"""Quien crea archivos raros en la carpeta personal al entrar, y si Windows + A abre el centro de control."""
from pasos import *
m = Maquina(disco("mirahome"), f"{AQUI}/onda.iso", "mirahome"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(50); m.sh("pkill onda-bienvenida"); P = mano(m)
m.sh("ls -la --time-style=full-iso /home/onda | cut -c1-120; uptime; ps -eo lstart,args --sort=start_time | grep -vE '\\]$' | awk '{print $4, substr($0,25,150)}' | tail -70", 30)
m.sh("apt-get update 2>&1 | tail -1; DEBIAN_FRONTEND=noninteractive apt-get install -y auditd 2>&1 | tail -1; rm -f '/home/onda/$f'; auditctl -w /home/onda -p wa -k casa; auditctl -l", 200)
if os.environ.get("ARREGLOS") == "si": al_dia(m)
m.sh("ls -la /home/onda | grep f$; loginctl terminate-user onda; sleep 4; systemctl restart sddm", 60)
for _ in range(3):
    time.sleep(40)
    if m.sh("pgrep -x plasmashell", 15, True): break
    m.sh("systemctl restart sddm", 40)
time.sleep(50); m.sh("pkill onda-bienvenida; ls -la /home/onda | grep f$; ausearch -k casa -i 2>/dev/null | grep -B12 -F 'name=$f' | grep -E 'SYSCALL|PROCTITLE|name=' | cut -c1-420 | tail -12", 60)
m.sh("ausearch -k casa -i 2>/dev/null | grep -A6 -B12 -F '$f' | cut -c1-420 | tail -30", 60)
import base64
G = """
import dbus
b = dbus.SessionBus(); k = b.get_object("org.kde.kglobalaccel", "/kglobalaccel")
for c in k.allComponents(dbus_interface="org.kde.KGlobalAccel"):
    for x in b.get_object("org.kde.kglobalaccel", c).allShortcutInfos(dbus_interface="org.kde.kglobalaccel.Component"):
        if "activ" in str(x[0]).lower() or 0x10000041 in [int(n) for n in x[6]]: print("INFO", str(x[2]), "|", str(x[0]), "|", str(x[1]), "|", [hex(int(n)) for n in x[6]], [hex(int(n)) for n in x[7]])
"""
g = f"echo {base64.b64encode(G.encode()).decode()} | base64 -d > /tmp/g.py; python3 /tmp/g.py"
P(g); P("rm -f ~/.config/onda/atajos; python3 -I /usr/lib/onda/atajos.py sesion; cat ~/.config/onda/atajos; " + g, 90)
P("busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s 'panels().forEach(p => p.widgets().forEach(x => print(x.type + \" = \" + x.globalShortcut + \"  \")))'")
for i in range(3): m.tecla("meta_l", "a"); time.sleep(3 + i); m.foto(f"win-a-{i}"); m.tecla("esc"); time.sleep(2)
m.sh("journalctl -b --no-pager | grep -iE 'estado/|atajos' | tail -8 | cut -c1-220"); m.apaga(True)
