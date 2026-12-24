"""El dock maltratado: pasar mil veces, abrir y cerrar apps mientras crece. Si el escritorio se cae, dice donde."""
from nuevo import *
m = con_lo_nuevo("fuerte", ("qml6-module-org-kde-layershell", "gdb"))
pid = lambda: m.sh("pgrep -x plasmashell", 10, True).split("\n")[-1]
def mira(cuando):
    global p
    n = pid(); print(cuando, "igual" if n == p else f"SE CAYO {p} -> {n}", flush=True)
    if n != p: m.sh("coredumpctl list --no-pager | tail -5; coredumpctl info --no-pager plasmashell 2>&1 | grep -E 'Timestamp|Signal|Command|#[0-9]+ ' | head -45 | cut -c1-200", 60); p = n
m.sh("coredumpctl list --no-pager | tail"); p = pid(); m.sh("journalctl -b --no-pager | grep -iE 'drkonqi|segfault|coredump' | tail -4 | cut -c1-200")
for v in range(25): raton(m, 660 + v % 3 * 60, 1035, 4); raton(m, 1330, 1035, 14); raton(m, 900, 700, 3); time.sleep(.25)
mira("pasar")
import random
for v in range(26):
    x = random.choice((1040, 1330, 1255)); raton(m, x, 1035); m.clic(x, 1035, random.uniform(.05, .5)); raton(m, 760, 1035, 6); raton(m, 1200, 1035, 12); time.sleep(random.uniform(1.5, 5)); raton(m, 1040, 1035); time.sleep(2); m.sh("pkill dolphin; pkill onda-ajustes; pkill konsole", calla=True); time.sleep(1); raton(m, 900, 600); time.sleep(1)
    mira(f"abrir y cerrar {v}")
for v in range(3): raton(m, 1040, 1035); m.clic(1040, 1035, 4); raton(m, 900, 1035, 5); raton(m, 1040, 1035, 5); time.sleep(2.5); m.foto(f"vista-{v}"); m.clic(1040, 1035, 1); raton(m, 700, 400); time.sleep(2); mira(f"vista previa {v}")
m.sh("free -m | head -2; ps -o rss,etime -C plasmashell"); m.apaga()
