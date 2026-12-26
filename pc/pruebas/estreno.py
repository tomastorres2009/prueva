"""Ajustes como recien instalados: se cambia el aspecto, se piden nuevos, se vuelve a entrar y queda de fabrica; despues se vuelve a los de antes."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("estreno"), f"{AQUI}/onda.iso", "estreno"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(50); P = mano(m); m.sh("pkill onda-bienvenida"); al_dia(m); time.sleep(5)
def entra(n):
    m.sh("loginctl terminate-user onda; sleep 4; systemctl restart sddm", 40)
    for _ in range(3):   # a veces la sesion vieja se esta cerrando todavia y la entrada sola no sale
        time.sleep(40)
        if m.sh("pgrep -x plasmashell", 15, True): break
        m.sh("journalctl -u sddm --no-pager | tail -12 | cut -c1-200; systemctl restart sddm", 40)
    m.hasta("pgrep -x plasmashell", "otra vez el escritorio", 200); time.sleep(45); m.sh("pkill onda-bienvenida"); time.sleep(2); m.foto(n)
P("echo mio > ~/Documentos/mio.txt; onda aspecto claro; onda nota acuerdate de mi", 60); time.sleep(6); m.foto("claro"); m.abre("onda-ajustes", "general"); time.sleep(7); m.foto("general"); m.sh("pkill -f ^onda-ajustes")
P("onda --si ajustes nuevos; python3 -I /usr/lib/onda/estreno.py estado"); m.sh("cat /tmp/sal"); entra("nuevos"); x = m.sh("cat /home/onda/.config/kdeglobals | head -20; cat /home/onda/Documentos/mio.txt; ls /home/onda/.local/share/onda/ajustes-antes; cat /home/onda/.config/onda/estreno", 20)
va("los archivos siguen", "mio" in x); va("se guardaron los de antes", "2026" in x); m.abre("onda-ajustes", "general"); time.sleep(7); m.foto("general-despues"); m.sh("pkill -f ^onda-ajustes"); P("onda aspecto; onda nota | head -5; onda ajustes vuelve"); r = m.sh("cat /tmp/sal", calla=True); print(r); va("quedo de fabrica", "laro" not in r.splitlines()[0] if r.strip() else False); va("las notas siguen", "acuerdate" in r)
entra("los-de-antes"); P("onda aspecto"); va("volvieron los de antes", "laro" in m.sh("cat /tmp/sal"))
m.apaga(True); fin()
