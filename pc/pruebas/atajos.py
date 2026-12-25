"""Que pasa al apretar Windows + V y Windows + Mayus + T."""
from pasos import *
import base64
m = Maquina(disco("atajos"), f"{AQUI}/onda.iso", "atajos"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(70); m.sh("pkill onda-bienvenida")
def V(o): return m.abre("bash", "-c", f"'echo {base64.b64encode(o.encode()).decode()} | base64 -d | bash'")
if os.environ.get("ARREGLOS") == "si":   # el arreglo encima de una imagen vieja: los atajos los lee KWin al empezar la sesion
    m.sh("sed -i /^NoDisplay=true/d /usr/share/kglobalaccel/onda-*; H=$(getent passwd 1000 | cut -d: -f6); grep -v GridX /etc/xdg/kglobalshortcutsrc > $H/.config/kglobalshortcutsrc; chown 1000:1000 $H/.config/kglobalshortcutsrc; systemctl restart sddm"); time.sleep(20); m.hasta("pgrep -x plasmashell", "escritorio otra vez", 120); time.sleep(60); m.sh("pkill onda-bienvenida")
def P(o, espera=60):
    m.sh("rm -f /tmp/sal /tmp/fin; true"); V(f"export NO_COLOR=1; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin"); return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal", espera + 15)
P("echo -n uno | wl-copy; sleep 1; echo -n dos | wl-copy; sleep 1; ls -l /usr/share/kglobalaccel; for c in onda_portapapeles_atajo_desktop onda_recoge_atajo_desktop onda_tareas_atajo_desktop; do busctl --user call org.kde.kglobalaccel /component/$c org.kde.kglobalaccel.Component shortcutNames; done; busctl --user tree org.kde.kglobalaccel | grep -i onda")
for t in (("meta_l", "v"), ("meta_l", "shift", "t"), ("ctrl", "shift", "esc"), ("meta_l", "spc"), ("meta_l", "g"), ("meta_l", "ctrl", "l")):
    m.tecla(*t); 
    for i in range(3): time.sleep(2.5); m.sh("ps -eo etimes,args | grep -E 'portapapeles|spectacle|onda-tareas' | grep -v 'grep\\|wl-paste\\|--watch'"); m.foto("-".join(t) + f"-{i}")
    m.tecla("esc"); time.sleep(1); m.sh("pkill -x onda-tareas; pkill spectacle; true")
m.abre("onda-portapapeles"); time.sleep(9); m.foto("a-mano"); m.sh("ps -eo args | grep portapap"); m.tecla("esc")
P("(sleep 6; ls -la /tmp/x.png) & timeout 20 spectacle -b -n -r -o /tmp/x.png; echo salio $?; ls -la /tmp/x.png", 40); m.foto("spectacle")
V("timeout 25 spectacle -b -n -r -o /tmp/y.png"); time.sleep(5); m.foto("spectacle-region"); m.sh("journalctl -b --no-pager | grep -iE 'portapapeles|spectacle|kglobalaccel|onda-recoge' | tail -40 | cut -c1-260"); m.apaga()
