"""La barra: poner y quitar carpetas y el tiempo no puede dejar la pantalla sin escritorio, aunque se toque rapido o se cierre Ajustes."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("barrita"), f"{AQUI}/onda.iso", "barrita"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("systemctl stop sddm; for i in $(seq 40); do pgrep -u 1000 >/dev/null || break; sleep .5; done; systemctl start sddm", 60); time.sleep(15); m.hasta("pgrep -x plasmashell", "escritorio otra vez", 200); time.sleep(40); m.sh("pkill onda-bienvenida"); P = mano(m)
B = "/usr/bin/python3 -I /usr/lib/onda/barra.py"; E = "systemctl --user show plasma-plasmashell -p ActiveState -p SubState -p Result -p NRestarts; pgrep -x plasmashell >/dev/null && echo VIVO; true"
def mira(q):
    for _ in range(30):
        r = P(E)
        if "VIVO" in r and "ActiveState=active" in r: break
        time.sleep(3)
    va(q, "VIVO" in r); m.foto(q.replace(" ", "-")[:30]); "VIVO" in r or m.sh("journalctl _UID=1000 --no-pager -n 400 | grep -E 'plasmashell|barra|systemd' | tail -40 | cut -c1-220")
P(f"time {B} carpeta ~/Descargas si"); mira("una carpeta")
m.abre("sh", "-c", f"'{B} carpeta ~/Documentos si & sleep 4; {B} carpeta ~/Descargas no & sleep 4; {B} carpeta ~/Descargas si & sleep 1; {B} clima no & sleep 5; {B} clima si'"); time.sleep(50); mira("varias seguidas")
m.abre("sh", "-c", f"'{B} carpeta ~/Documentos no; {B} carpeta ~/Documentos si & for i in $(seq 200); do systemctl --user is-active -q plasma-plasmashell || break; sleep .1; done; pkill -9 -f lib/onda/barra.py'"); time.sleep(40); mira("la matan a medias"); print(P(f"{B} estado")); r = P("python3 -I /usr/lib/onda/herramientas.py dns rapido; nmcli -t connection show --active; nmcli connection modify \"$(nmcli -t -f NAME connection show --active | head -1)\" ipv4.dns 1.1.1.1; python3 -I /usr/lib/onda/herramientas.py dns"); va("cambia el DNS", '"dns": "rapido"' in r); fin()
