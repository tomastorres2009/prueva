"""A quien espera Frecuencia la primera vez que se abre: se anota todo lo que se dicen los programas por D-Bus y se buscan los silencios."""
from pasos import *
m = Maquina(disco("frecfrio"), f"{AQUI}/onda.iso", "frecfrio"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(25); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
subprocess.Popen(["python3", "-m", "http.server", "8125", "-d", f"{AQUI}/f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
m.sh("curl -fsS http://10.0.2.2:8125/frecuencia.deb -o /tmp/frecuencia.deb; dpkg -i /tmp/frecuencia.deb 2>&1 | tail -1", 180); m.sh("ps -eo etimes,args | grep -iE 'portal|kwallet|secret|notif' | grep -v grep | cut -c1-120; uptime")
m.abre("--unit=oye", "sh", "-c", "'dbus-monitor --session --profile > /tmp/bus 2>&1'"); m.abre("--unit=oye2", "sh", "-c", "'dbus-monitor --system --profile > /tmp/bus2 2>&1'"); time.sleep(2)
X = ("--setenv=XDG_CURRENT_DESKTOP=KDE", "--setenv=KDE_SESSION_VERSION=6", "--setenv=DISPLAY=:0", "--setenv=XAUTHORITY=$(ls /run/user/1000/xauth_* | head -1)", "--setenv=ELECTRON_ENABLE_LOGGING=1")
m.sh("date +%s.%N > /tmp/t0; which strace"); m.abre("--unit=frec", *X, "frecuencia", "--ozone-platform=x11", "--remote-debugging-port=9333")
for i in range(3): time.sleep(5); m.sh("P=$(pgrep -xo frecuencia); echo $P; cat /proc/$P/wchan; echo; for t in /proc/$P/task/*; do echo $(cat $t/comm) $(cat $t/wchan) $(cut -d' ' -f3 $t/stat); done | sort | uniq -c | sort -rn | head -14; cat /proc/$P/io | head -5; ss -xp 2>/dev/null | grep -c frecuencia; ps -eo pcpu,etimes,args --sort=-pcpu | head -5 | cut -c1-110; cat /proc/pressure/io | head -1", 30)
m.sh("for i in $(seq 600); do curl -fs http://127.0.0.1:9333/json 2>/dev/null | grep -q frecuencia.org && break; sleep .1; done; echo listo $(( $(date +%s) - $(cut -d. -f1 /tmp/t0) )) s", 90)
m.sh("journalctl -b --no-pager -o short-precise --since @$(cut -d. -f1 /tmp/t0) | grep -vE 'h264|vulkan|debug-shell' | cut -c1-210 | head -50")
m.sh(r"""for f in /tmp/bus /tmp/bus2; do echo == $f; python3 - $f <<'P'
import sys
t0=float(open('/tmp/t0').read()); v=[]
for l in open(sys.argv[1],errors='replace'):
    c=l.rstrip('\n').split('\t')
    try: v.append((float(c[1])-t0,c))
    except Exception: pass
pend={}
for t,c in v:
    if c[0]=='mc': pend[(c[3],c[2])]=(t,c)
    elif c[0] in('mr','err'):
        k=(c[4],c[3]) if len(c)>4 else None
        if k in pend:
            a=pend.pop(k)
            if t-a[0]>1: print('lento %.1f a %.1f'%(a[0],t),a[1][3:],c[0])
for k,(t,c) in pend.items():
    if t>-1: print('sin respuesta %.1f'%t,c[2:])
P
done""", 40); m.apaga()
