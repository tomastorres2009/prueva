"""La division de pantalla en el escritorio de verdad: arrastrar, elegir cuadro, llenar huecos, estirar con vecinas y sacar una ventana."""
from nuevo import *
m = con_lo_nuevo("division", ("qml6-module-qtmultimedia", "python3-mutagen", "python3-pil"))
def boton(si): m.qmp("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": si}}])
def arrastra(x, y, a, b, foto=None): raton(m, x, y); time.sleep(.5); boton(True); time.sleep(.2); raton(m, a, b, 24); time.sleep(.9); foto and m.foto(foto); boton(False); time.sleep(2.5)
for a in ("onda-musica", "onda-galeria", "onda-ajustes"): m.abre(a); time.sleep(6)
m.foto("abiertas")
arrastra(960, 212, 960 + 144 - 40, 110, "barra"); m.foto("que-va-aqui")
m.clic(1300, 200); time.sleep(3); m.foto("segunda"); m.clic(1300, 700); time.sleep(3); m.foto("llenas")
arrastra(1149, 300, 1000, 300); m.foto("estirada")
arrastra(600, 45, 760, 600); m.foto("sacada")
m.abre("onda-ajustes", "teclado"); time.sleep(4); m.foto("ajuste")
m.sh("journalctl -b --no-pager | grep -iE 'onda-division|onda-(musica|galeria)' | tail -12 | cut -c1-260; coredumpctl list --no-pager | tail -4"); m.apaga()
