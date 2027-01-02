"""La ventana del instalador, como la usaria una persona: al lado de Windows, con el teclado y los botones. Y de paso, la isla que se recoge."""
from pasos import *
va, fin = cuenta(); d = disco("instalador", como_windows); m = Maquina(d, f"{AQUI}/onda.iso", "instalador"); al_instalador(m); P = mano(m)
toca, dice = robot(m, P)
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
