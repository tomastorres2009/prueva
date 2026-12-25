"""El dock: crecer al pasar, nombre, vista previa, rebote al abrir, clic donde toca, sus ajustes, los temas y el menu de inicio."""
from nuevo import *
m = con_lo_nuevo("dock", ("qml6-module-org-kde-layershell", "gdb")); m.foto("quieto")
raton(m, 900, 700); raton(m, 1000, 1035); time.sleep(1.2); m.foto("crece"); raton(m, 740, 1035); time.sleep(1); m.foto("chrome"); raton(m, 660, 1035, 20); time.sleep(.6); m.foto("orilla"); raton(m, 1330, 1035); time.sleep(.6); m.foto("derecha"); raton(m, 900, 500); time.sleep(1); m.foto("se-fue")
raton(m, 1040, 1035); time.sleep(.6); m.clic(1040, 1035, 0)
for i in range(4): time.sleep(.12); m.foto(f"rebota-{i}")
time.sleep(7); raton(m, 700, 500); raton(m, 1040, 1035); time.sleep(3); m.foto("vista-previa"); m.sh("coredumpctl list --no-pager | tail -5; coredumpctl info --no-pager plasmashell 2>&1 | grep -E 'Signal|#[0-9]+ ' | head -40 | cut -c1-190", 90); m.sh("pkill dolphin"); raton(m, 300, 700)
m.abre("onda-ajustes", "dock"); time.sleep(7); m.foto("ajustes"); raton(m, 300, 700); raton(m, 930, 1035); time.sleep(1.2); m.foto("dos-abiertas"); time.sleep(1); m.foto("dos-abiertas-quieto"); raton(m, 1240, 1035); time.sleep(.8); m.foto("dos-abiertas-b"); raton(m, 300, 700)
for v in range(14):   # entrar y salir mirando cada instante: nunca dos juegos de iconos ni la barra vacia
    raton(m, 760 + v * 40, 1035, 2); m.foto(f"entra-{v:02}"); time.sleep(.05 * (v % 4)); m.foto(f"entra-{v:02}b"); raton(m, 760 + v * 40, 700, 2); m.foto(f"sale-{v:02}")
time.sleep(24); raton(m, 760, 1035, 3)   # tras un rato la capa ya se quito: la primera pasada la abre de nuevo
for v in range(6): m.foto(f"primera-{v}"); time.sleep(.08)
raton(m, 300, 700); m.clic(1047, 287); time.sleep(1); m.foto("sin-agrandar"); raton(m, 1000, 1035); time.sleep(1); m.foto("no-crece"); raton(m, 300, 700); m.clic(1047, 287); m.sh("pkill onda-ajustes")
for t in ("clasico", "minimo", "liquido"): m.como(f"python3 -I /usr/lib/onda/temas.py pon {t}"); time.sleep(4); raton(m, 960, 1040); time.sleep(1); m.foto(f"tema-{t}"); raton(m, 300, 700)
for v in range(2): m.sh("pkill -SEGV -x plasmashell"); time.sleep(14)
time.sleep(14); m.foto("seguro"); raton(m, 1040, 1035); time.sleep(1.5); m.foto("sin-efectos"); raton(m, 300, 700)
m.tecla("meta_l"); time.sleep(3); m.foto("inicio"); m.tecla("esc")
m.sh("journalctl -b --no-pager | grep -iE 'OndaDock|OndaSalto|org.onda|taskmanager.*(rror|annot|nable)|layershell|PDock' | sort -k5 | uniq -f5 | tail -14 | cut -c1-240"); m.sh("coredumpctl list --no-pager | tail -5"); m.apaga()
