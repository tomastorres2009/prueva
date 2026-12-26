"""«Onda para reparar»: sale el menu en español, se mueve con las flechas, deja los ajustes como nuevos, y desde ahi se vuelve al escritorio."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("reparar"), f"{AQUI}/onda.iso", "reparar"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); al_dia(m)
m.sh("systemctl daemon-reload; systemctl --no-block isolate rescue.target", 20); time.sleep(20); m.foto("menu"); va("sale el menu y no la clave de root", m.sh("pgrep -f reparar.sh >/dev/null && pgrep -x whiptail", calla=True).strip() != "")
for _ in range(3): m.tecla("down"); time.sleep(.4)
m.foto("ajustes-elegido"); m.tecla("ret"); time.sleep(3); m.foto("ajustes-listo"); va("pide los ajustes nuevos", "nuevos" in m.sh("cat /home/onda/.config/onda/estreno; ls -l /home/onda/.config/onda/estreno")); m.tecla("ret"); time.sleep(2)
for _ in range(2): m.tecla("down"); time.sleep(.4)
m.tecla("ret"); time.sleep(3); m.foto("volver-sin-puntos"); m.tecla("ret"); time.sleep(2); m.foto("de-nuevo-el-menu"); m.tecla("ret"); time.sleep(8); m.foto("sigue")
m.hasta("pgrep -x plasmashell", "de vuelta en el escritorio", 200); time.sleep(40); m.foto("escritorio"); va("los ajustes quedaron nuevos", "2026" in m.sh("ls /home/onda/.local/share/onda/ajustes-antes")); m.apaga(True); fin()
