"""Primera mirada: abre el instalador y toma fotos de cada pagina."""
import subprocess, time
from maquina import *
subprocess.run(["qemu-img", "create", "-qf", "qcow2", f"{AQUI}/d.qcow2", "465G"], check=True)
m = Maquina(f"{AQUI}/d.qcow2", f"{AQUI}/onda.iso", "mira"); m.prende(vivo=True)
m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(12); m.foto("escritorio")
m.sh("pkill onda-bienvenida; systemctl --failed --no-legend; lsblk; free -m")
m.abre("onda-instalar"); m.hasta("pgrep -x calamares", "instalador", 90); time.sleep(15); m.foto("abierto"); m.sh("journalctl -b --no-pager | grep -i calamares | tail -5")
for i in range(5):
    m.tecla("alt", "s"); time.sleep(5); m.foto(f"pagina-{i + 2}")
m.sh("ps -eo user,args | grep -i calamares | grep -v grep; find / -name session.log -path '*alamares*' 2>/dev/null | head")
m.apaga(True)
