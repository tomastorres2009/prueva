"""Al lado de Windows, en el hueco que se le dejo."""
from pasos import *
d = disco("junto", como_windows); m = Maquina(d, f"{AQUI}/onda.iso", "junto"); al_instalador(m)
for k, y in enumerate((325, 380, 435, 490)): m.clic(641, y); time.sleep(2); m.foto(f"opcion-{k}")
m.apaga(True)
