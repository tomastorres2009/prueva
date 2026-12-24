"""La USB de verdad, por su propio menu y con el Arranque seguro prendido (llaves de Microsoft), como sale una portatil de fabrica."""
from pasos import *
m = Maquina(disco("seguro"), f"{AQUI}/onda.iso", "seguro", seguro=True); m.prende(usb=True)
for i in range(5): time.sleep(5); m.foto(f"enciende-{i}")
time.sleep(60); m.foto("escritorio"); time.sleep(20); m.foto("escritorio-2")
# la terminal con Ctrl+Alt+T, para preguntarle al sistema si el arranque seguro esta prendido
m.tecla("ctrl", "alt", "t"); time.sleep(8); m.escribe("mokutil "); m.tecla("slash"); m.tecla("slash"); m.escribe("sb"); m.tecla("slash"); m.escribe("state"); m.tecla("ret"); time.sleep(3); m.foto("mokutil"); m.apaga(True)
