"""Frecuencia como app propia dentro de Onda: se instala el paquete, se abre desde la barra y se mira la ventana, el icono y el lugar al lado del reloj."""
from pasos import *
m = Maquina(disco("frecuencia"), f"{AQUI}/onda.iso", "frecuencia"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(20); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
subprocess.Popen(["python3", "-m", "http.server", "8125", "-d", f"{AQUI}/f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); m.trae("usr/share/applications/onda-frecuencia.desktop"); m.sh("chmod 644 /usr/share/applications/onda-frecuencia.desktop")
m.sh("curl -fsS http://10.0.2.2:8125/frecuencia.deb -o /tmp/frecuencia.deb; dpkg -i /tmp/frecuencia.deb 2>&1 | tail -5; dpkg -s frecuencia | grep -E 'Status|Depends'; dpkg-divert --quiet --local --rename --divert /usr/share/onda/frecuencia.desktop.paquete --add /usr/share/applications/frecuencia.desktop; ls -la /opt/Frecuencia/frecuencia /opt/Frecuencia/chrome-sandbox", 180)
m.como("kbuildsycoca6 2>&1 | tail -1"); time.sleep(3); # Cuanto tarda en estar lista, abierta como desde la barra (escritorio KDE), con y sin el llavero
m.sh("curl -fsS http://10.0.2.2:8125/senal.py -o /tmp/s.py; cat /home/onda/.config/kwalletrc $(ls -d /home/*/.config/kwalletrc) 2>/dev/null | head; ps -eo args | grep '[k]wallet'")
for que in ("", "--password-store=basic"):
    m.abre("--setenv=XDG_CURRENT_DESKTOP=KDE", "--setenv=KDE_SESSION_VERSION=6", "--setenv=DISPLAY=:0", "--setenv=XAUTHORITY=$(ls /run/user/1000/xauth_* | head -1)", "frecuencia", "--ozone-platform=x11", "--remote-debugging-port=9333", que)
    m.sh("a=$(date +%s%N); for i in $(seq 800); do curl -fs http://127.0.0.1:9333/json 2>/dev/null | grep -q frecuencia.org && break; sleep .1; done; echo tardo_ms $(( ($(date +%s%N) - a) / 1000000 ))", 100); m.foto("lista" + ("-sin-llavero" if que else "")); m.sh("journalctl -b --no-pager | grep -iE 'wallet|frecuencia\\[' | tail -8 | cut -c1-200; pkill -x frecuencia"); time.sleep(4)
m.clic(662, 1045); m.hasta("pgrep -x frecuencia | head -1", "Frecuencia", 60); time.sleep(4); m.foto("abierta"); time.sleep(10); m.foto("cargada")
m.sh("ps -eo args | grep '[f]recuencia' | cut -c1-140 | head -4; coredumpctl list --no-pager 2>/dev/null | tail -3")
m.tecla("alt", "f4"); time.sleep(4); m.foto("cerrada")
if not m.sh("pgrep -x frecuencia | head -1"): raise SystemExit("se cerro del todo")
m.clic(662, 1045); time.sleep(5); m.foto("abre-otra-vez"); m.sh("pkill -x frecuencia"); time.sleep(3)
# Escondida, le llegan un mensaje y una llamada por las mismas señales que usa la web
m.sh("curl -fsS http://10.0.2.2:8125/señal.py -o /tmp/s.py".replace("ñ", "n")); m.abre("--setenv=DISPLAY=:0", "--setenv=WAYLAND_DISPLAY=wayland-0", "--setenv=XAUTHORITY=$(ls /run/user/1000/xauth_* | head -1)", "frecuencia", "--ozone-platform=x11", "--oculta", "--remote-debugging-port=9333"); time.sleep(25); m.foto("oculta")
D = "document.dispatchEvent(new CustomEvent('frecuencia:%s',{detail:%s}))"
def di(js): m.sh("python3 /tmp/s.py " + __import__("base64").b64encode(js.encode()).decode(), 30)
di(D % ("mensaje-en-otra-sala", "{id:'1',room_id:'a__b',sender_id:'a',sender_name:'Laura',type:'text',content:'Hola, ya llegaste?'}")); time.sleep(3); m.foto("mensaje")
di("document.getElementById('incomingCallOverlay').classList.add('on');" + D % ("llamada-entrante", "{fromName:'Laura',video:true,roomId:'a__b'}")); time.sleep(4); m.foto("llamada")
m.apaga()
