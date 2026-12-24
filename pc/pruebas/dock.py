"""El dock: crecer al pasar, nombre, vista previa, rebote al abrir y clic donde toca."""
from nuevo import *
m = con_lo_nuevo("dock", ("qml6-module-org-kde-layershell",)); m.foto("quieto")
raton(m, 900, 700); raton(m, 1000, 1035); time.sleep(1.2); m.foto("crece"); raton(m, 760, 1035); time.sleep(1); m.foto("otro"); raton(m, 640, 1035, 20); time.sleep(.6); m.foto("orilla"); raton(m, 900, 500); time.sleep(1); m.foto("se-fue")
raton(m, 1040, 1035); time.sleep(.6); m.clic(1040, 1035, 0)
for i in range(5): time.sleep(.12); m.foto(f"rebota-{i}")
time.sleep(7); m.foto("abierta"); raton(m, 700, 500); raton(m, 1040, 1035); time.sleep(3); m.foto("vista-previa")
m.clic(1040, 1035); time.sleep(1); m.sh("journalctl -b --no-pager | grep -iE 'OndaDock|OndaSalto|taskmanager.*(rror|annot|nable)|layershell' | tail -12 | cut -c1-220"); m.apaga()
