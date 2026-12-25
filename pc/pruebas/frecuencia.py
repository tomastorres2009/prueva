"""Frecuencia como app propia dentro de Onda: se instala el paquete, se abre desde la barra y se mira la ventana, el icono y el lugar al lado del reloj."""
from pasos import *
m = Maquina(disco("frecuencia"), f"{AQUI}/onda.iso", "frecuencia"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(20); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
subprocess.Popen(["python3", "-m", "http.server", "8125", "-d", f"{AQUI}/f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); m.trae("usr/share/applications/onda-frecuencia.desktop"); m.sh("chmod 644 /usr/share/applications/onda-frecuencia.desktop")
m.sh("curl -fsS http://10.0.2.2:8125/frecuencia.deb -o /tmp/frecuencia.deb; dpkg -i /tmp/frecuencia.deb 2>&1 | tail -5; dpkg -s frecuencia | grep -E 'Status|Depends'; dpkg-divert --quiet --local --rename --divert /usr/share/onda/frecuencia.desktop.paquete --add /usr/share/applications/frecuencia.desktop; ls -la /opt/Frecuencia/frecuencia /opt/Frecuencia/chrome-sandbox", 180)
m.como("kbuildsycoca6 2>&1 | tail -1"); time.sleep(3); m.clic(662, 1045); m.hasta("pgrep -x frecuencia | head -1", "Frecuencia", 60); time.sleep(25); m.foto("abierta")
m.sh("ps -eo args | grep -c '[t]ype=renderer'; ps -eo args | grep '[f]recuencia' | cut -c1-140 | head -4; coredumpctl list --no-pager 2>/dev/null | tail -3; journalctl -b --no-pager | grep -iE 'frecuencia' | grep -v 'onda-basico' | tail -12 | cut -c1-200")
m.clic(662, 1045); time.sleep(3); m.foto("tocar-esconde"); m.clic(662, 1045); time.sleep(3); m.foto("vuelve"); m.tecla("alt", "f4"); time.sleep(4); m.foto("cerrada")
if not m.sh("pgrep -x frecuencia | head -1"): raise SystemExit("se cerro del todo")
m.clic(662, 1045); time.sleep(5); m.foto("abre-otra-vez"); m.apaga()
