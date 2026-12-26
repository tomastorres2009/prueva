"""Escritorio remoto: se prende, alguien entra de verdad (FreeRDP), la isla avisa, y al apagarlo no queda nada abierto. Tambien el codigo para mandar fallas y el arreglo del brillo."""
from pasos import *
def ve(f):
    """El centro de la ventana del cliente no puede ser negro."""
    r = subprocess.run(["convert", f, "-gravity", "center", "-crop", "40%x40%+0+0", "+repage", "-colorspace", "Gray", "-threshold", "10%", "-format", "%[fx:mean]", "info:"], capture_output=True, text=True).stdout; return float(r or 0) > .3
va, fin = cuenta(); m = Maquina(disco("remoto"), f"{AQUI}/onda.iso", "remoto"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(55); P = mano(m); m.sh("pkill onda-bienvenida"); al_dia(m); time.sleep(8)
sal = lambda: m.sh("cat /tmp/sal", calla=True)
m.sh("export DEBIAN_FRONTEND=noninteractive; apt-get update 2>&1 | tail -1; command -v krdpserver || apt-get install -y krdp 2>&1 | tail -1; systemctl --global mask app-org.kde.krdpserver.service; systemctl --user -M onda@ daemon-reload; systemctl --user -M onda@ stop app-org.kde.krdpserver.service; apt-get install -y --no-install-recommends freerdp3-x11 2>&1 | tail -1; ls /usr/bin/*freerdp*; systemctl --user -M onda@ status app-org.kde.krdpserver.service --no-pager | head -5", 400)
va("no viene prendido", "LISTEN" not in m.sh("ss -tlnp | grep 3389", calla=True)); P("onda remoto si; onda remoto --json | tail -1", 120); r = sal(); print(r); c = re.search(r"Clave\s+(\S+)", r); va("se prende y da una clave", bool(c)); m.sh("ufw status | grep 3389; ss -tlnp | grep 3389; ls -la /home/onda/.config/onda/remoto; journalctl _SYSTEMD_USER_UNIT=onda-remoto.service --no-pager | tail -15")
m.abre("onda-ajustes", "red"); time.sleep(9); m.foto("ajustes-red")
if c:
    ip = re.search(r"Dirección\s+(\S+)", r); m.sh(f"echo 'timeout 45 xfreerdp3 /v:{ip[1] if ip else '127.0.0.1'} /u:onda /p:{c[1]} /cert:ignore /gfx:AVC420 /size:1280x720 +auto-reconnect > /tmp/rdp.log 2>&1' > /tmp/rdp.sh; chmod 755 /tmp/rdp.sh"); m.abre("sh", "/tmp/rdp.sh"); time.sleep(6)
    m.foto("avisa"); m.sh("xfreerdp3 /buildconfig | tr ' ' '\\n' | grep -iE '264|ffmpeg|vaapi'; ps -o args= -C krdpserver | sed 's/--password [^ ]*//'", 20)
    for k in range(3): time.sleep(5); f = m.foto(f"entra-{k}")
    va("se ve la pantalla de verdad", ve(f))
    x = m.sh("ss -tn state established '( sport = :3389 )'; tail -12 /tmp/rdp.log; journalctl _SYSTEMD_USER_UNIT=onda-remoto.service --no-pager | tail -12; xwininfo -root -tree 2>/dev/null | grep -i rdp", 30); va("alguien puede entrar", "3389" in x and "ERRCONNECT" not in x)
    m.sh("sleep 12; pkill xfreerdp3")
    # a mano y contando todo, para saber donde se queda
    for n, extra, amb in (("plasma", "--plasma", ""), ("software", "--plasma", "KPIPEWIRE_FORCE_ENCODER=libx264"), ("libopenh264", "--plasma", "KPIPEWIRE_FORCE_ENCODER=libopenh264")):
        m.abre("env", "'QT_LOGGING_RULES=*krdp*=true;*kpipewire*=true;*pipewire*=true'", amb, "sh", "-c", f"'krdpserver {extra} --username a --password b --port 3390 > /tmp/k-{n}.log 2>&1'"); time.sleep(4)
        m.abre("sh", "-c", f"'timeout 16 xfreerdp3 /v:127.0.0.1:3390 /u:a /p:b /cert:ignore /gfx:AVC420 /size:1280x720 > /tmp/r-{n}.log 2>&1'"); time.sleep(12); f = m.foto("a-mano-" + n); print(n, "se ve:", ve(f), flush=True); m.sh(f"pkill krdpserver; tail -45 /tmp/k-{n}.log | cut -c1-230; tail -5 /tmp/r-{n}.log | cut -c1-200"); time.sleep(5)
P("onda remoto no", 60); va("al apagarlo no queda nada", "3389" not in m.sh("ss -tlnp | grep 3389; ufw status | grep 3389", calla=True))
P("onda equipo qr | tail -40", 60); m.foto("qr-terminal"); m.sh("python3 -I -B /usr/lib/onda/revisa.py qr | cut -c1-1300; python3 -I -B -c \"import sys; sys.path.insert(0,'/usr/lib/onda'); import revisa; print(revisa.discos())\"")
m.abre("onda-bienvenida", "equipo"); time.sleep(12); m.foto("equipo"); m.abre("onda-bienvenida", "codigo"); time.sleep(9); m.foto("equipo-codigo")
P("onda arregla brillo", 60); va("arregla brillo contesta", "luz" in sal()); m.abre("onda-herramientas", "arregla:brillo"); time.sleep(8); m.foto("brillo"); m.abre("onda-ajustes", "pantalla"); time.sleep(6); m.foto("pantalla")
m.errores() if hasattr(m, "errores") else m.sh("journalctl -b --no-pager | grep -iE '\\.qml:[0-9]+|Traceback|coredump\\[' | grep -v kde | cut -c1-230 | sort | uniq -c | head", 30)
m.apaga(True); fin()
