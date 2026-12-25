"""En que se va la memoria y el encendido, con la sesion quieta."""
from pasos import *
m = Maquina(disco("memoria"), f"{AQUI}/onda.iso", "memoria"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(170)
m.sh("free -m; for p in /proc/[0-9]*; do [ -r $p/smaps_rollup ] && awk -v n=\"$(cat $p/comm)\" -v c=\"$(tr '\\0' ' ' < $p/cmdline | cut -c1-70)\" '/^Pss:/{print $2, n, c}' $p/smaps_rollup; done 2>/dev/null | sort -rn | head -45", 60)
m.sh("systemd-analyze; systemd-analyze blame | head -25; systemd-analyze critical-chain graphical.target | head -25", 40); m.sh("systemctl --user list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\\n' ' '", 20); m.apaga(); print("listo")
