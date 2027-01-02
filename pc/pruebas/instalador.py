"""La ventana del instalador, como la usaria una persona: al lado de Windows, con el teclado y los botones. Y de paso, la isla que se recoge."""
from pasos import *
ROBOT = r'''
import sys, time, gi
gi.require_version("Atspi", "2.0"); from gi.repository import Atspi
def todo(n, h=0):
    yield n
    if h < 30:
        for i in range(n.get_child_count()):
            c = n.get_child_at_index(i)
            if c: yield from todo(c, h + 1)
def app():
    d = Atspi.get_desktop(0)
    for i in range(d.get_child_count()):
        a = d.get_child_at_index(i)
        if a and "nstala" in (a.get_name() or ""): return a
a = app(); ve = lambda n: n.get_state_set().contains(Atspi.StateType.SHOWING)
if sys.argv[1] == "toca":
    for n in todo(a):
        if (n.get_name() or "") == sys.argv[2] and ve(n) and n.get_n_actions():
            l = [(n.get_action_name(i) or "").lower() for i in range(n.get_n_actions())]; print("toque", n.do_action(next((l.index(q) for q in ("press", "click", "toggle") if q in l), 0))); break
    else: print("NO ESTA", sys.argv[2])
else: print(" | ".join(x for x in dict.fromkeys((n.get_name() or "").strip() for n in todo(a) if ve(n)) if x))
'''
va, fin = cuenta(); d = disco("instalador", como_windows); m = Maquina(d, f"{AQUI}/onda.iso", "instalador"); al_instalador(m); P = mano(m)
import base64
m.sh(f"echo {base64.b64encode(ROBOT.encode()).decode()} | base64 -d > /tmp/robot.py; chmod 644 /tmp/robot.py")
P("gsettings set org.gnome.desktop.interface toolkit-accessibility true; busctl --user set-property org.a11y.Bus /org/a11y/bus org.a11y.Status IsEnabled b true")
toca = lambda n: P(f"python3 /tmp/robot.py toca '{n}'"); dice = lambda: P("python3 /tmp/robot.py dice")
# la isla, antes de abrir nada y con una ventana que llega arriba
from nuevo import raton
m.foto("isla-sola"); m.abre("onda-archivos"); time.sleep(7); m.tecla("meta_l", "up"); time.sleep(3); raton(m, 960, 700); time.sleep(1.5); m.foto("isla-recogida"); raton(m, 960, 2); m.pelicula("isla-baja", 9, .25) if hasattr(m, "pelicula") else None; time.sleep(1); m.foto("isla-asoma"); time.sleep(2); m.foto("isla-sigue"); raton(m, 960, 700); time.sleep(2.5); m.foto("isla-vuelve"); m.sh("pkill onda-archivos"); time.sleep(2); m.foto("isla-sola-otra-vez")
m.abre("onda-instalar"); time.sleep(12); t = dice(); m.foto("donde"); va("se abre y ve a Windows", "Al lado de Windows" in t and "Borrar todo el disco" in t)
toca("Siguiente"); va("sin elegir no deja seguir", "¿Dónde va Onda?" in dice()); toca("Al lado de Windows"); time.sleep(1.5); m.foto("al-lado"); toca("Siguiente"); time.sleep(1.5)
m.escribe("Tomas Torres"); m.tecla("tab"); m.tecla("tab"); m.escribe("mareazul72"); m.tecla("tab"); m.escribe("mareazul7"); time.sleep(1); t = dice(); m.foto("cuenta"); va("avisa si no son iguales", "no son iguales" in t); m.escribe("2"); time.sleep(.6)
toca("Siguiente"); time.sleep(1.5); t = dice(); m.foto("revisar"); va("el resumen dice que no borra nada", "Nada" in t and "pc-de-tomas" in t); toca("Instalar"); time.sleep(12); m.foto("instalando")
va("empezo", m.sh("mount | grep -c calamares-root", 15, True).strip() != "0"); m.tecla("alt", "f4"); time.sleep(3); va("cerrarla no corta la instalacion", m.sh("pgrep -f 'instalador.py va' | head -1", 15, True).strip() != "")
t0 = time.time(); k = 0
while time.time() - t0 < 1800 and m.sh("pgrep -f 'instalador.py [v]a' | head -1", 15, True).strip():
    time.sleep(15); k += 1
    if k % 8 == 0: m.foto(f"va-{k // 8}")
print(f"tardo {time.time() - t0:.0f} s"); time.sleep(4); m.foto("termino"); va("termino bien", "Onda está lista" in dice()); m.sh("tail -3 /var/log/onda-instala.log"); deja_consola(m, "$(lsblk -lnpo NAME,LABEL | awk '$2==\"Onda\"{print $1; exit}')"); m.apaga()
m = Maquina(d, None, "instalador"); m.n = 60; m.prende(); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 300); time.sleep(15); m.escribe("mareazul72"); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 150); time.sleep(40); m.foto("adentro"); va("entra la cuenta que se escribio", "Tomas Torres" in m.sh("getent passwd tomas; hostname"))
m.apaga(); fin()
