"""En que se va la memoria y el encendido, con la sesion quieta."""
from pasos import *
m = Maquina(disco("memoria"), f"{AQUI}/onda.iso", "memoria"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m)
m.sh("systemctl stop sddm; for i in $(seq 40); do pgrep -u 1000 >/dev/null || break; sleep .5; done; systemctl daemon-reload; systemctl start sddm", 60); time.sleep(15); m.hasta("pgrep -x plasmashell", "escritorio otra vez", 200); time.sleep(30); m.sh("pkill onda-bienvenida"); time.sleep(210)
m.sh("free -m; for p in /proc/[0-9]*; do [ -r $p/smaps_rollup ] && awk -v u=\"$(stat -c %U $p)\" -v n=\"$(cat $p/comm)\" -v c=\"$(tr '\\0' ' ' < $p/cmdline | cut -c1-80)\" '/^Pss:/{s=$2} /^Private_Dirty:/{print \"PSS\", s, $2, u, n, c}' $p/smaps_rollup; done 2>/dev/null | sort -k2 -rn | head -60", 60)
m.sh("systemctl --user list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\\n' ' '; systemctl list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\\n' ' '", 20)
P = mano(m); P("systemctl --user list-units --type=service --state=running --no-legend | awk '{print \\$1}'"); m.sh("top -b -n 2 -d 20 | tail -n +1 | grep -A18 '^ *PID' | tail -18", 60); m.foto("quieta"); m.apaga(); print("listo")
