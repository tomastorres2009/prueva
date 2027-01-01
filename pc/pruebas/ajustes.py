"""Un robot toca todo Ajustes: cada interruptor tiene que quedarse como se puso, cada lista con lo elegido, y nada puede abrir ventanas de KDE. Va en cuatro partes (ajustes, ajustes2, 3 y 4)."""
from pasos import *
import json as js
va, fin = cuenta(); m = Maquina(disco("ajustes"), f"{AQUI}/onda.iso", "ajustes"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("/usr/lib/onda/asienta.sh 2>&1 | tail -3", 200); m.sh("cd /tmp; F=$(curl -s http://10.0.2.2:8124/ | grep -o 'onda-vidrio_[0-9.]*_amd64.deb' | sort -V | tail -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F | tail -1; systemctl stop sddm; for i in $(seq 40); do pgrep -u 1000 >/dev/null || break; sleep .5; done; systemctl start sddm", 120); time.sleep(15); m.hasta("pgrep -x plasmashell", "escritorio otra vez", 200); time.sleep(40); m.sh("pkill onda-bienvenida"); P = mano(m)
P("kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false; qdbus6 org.freedesktop.ScreenSaver /ScreenSaver configure"); m.sh("systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target 2>&1 | tail -1; loginctl unlock-sessions"); m.trae_a("pruebas/ajustes_dentro.py", "/usr/local/bin/ajustes_dentro.py")
PAG = 'apariencia temas dock isla widgets animaciones estilo puntero encendido modos k-pc k-ventiladores k-potencia k-luces bateria rendimiento mando pantalla k-sonido red vpn n-inicio celular z-red cuenta familia frecuencia bloqueo d-inicio d-antivirus d-cuarentena d-red d-conexiones d-permisos d-integridad d-accesos d-volver d-copias d-privada d-apps d-equipo d-historial d-motores b-privacidad claude avisos apps instaladas b-limpieza teclado atajos gestos acceso z-arregla z-usb z-escaner z-color z-luego b-equipo general actualizar b-nucleo espacio nube fecha impresoras acerca b-proyecto'.split(); PARTE = int(os.environ.get("PARTE", "1")); PAG = os.environ["PAGINAS"].split() if os.environ.get("PAGINAS") else PAG[PARTE - 1::4]
m.abre("sh", "-c", f"'python3 /usr/local/bin/ajustes_dentro.py /tmp/ajustes.json {','.join(PAG)} >/tmp/ajustes.txt 2>&1; touch /tmp/ajustes.fin'"); t = time.time(); van = 0; quieto = time.time()
malas = 0
while time.time() - t < 4200:
    time.sleep(25); r = m.sh("cat /tmp/ajustes.json 2>/dev/null; echo; ls /tmp/ajustes.fin 2>/dev/null; loginctl unlock-sessions", 30, True)
    for d in [js.loads(x) for x in re.findall(r'\{"pagina": [^{}]*\}', r)][van:]:
        van += 1; quieto = time.time(); print(f"{d['pagina']}: bien {d['bien']}", *["\n   MAL  " + x for x in d["mal"]], *["\n   raro " + x for x in d["raro"]], flush=True); malas += len(d["mal"])
        if van % 4 == 0 or d["mal"]: m.foto(f"pag-{d['pagina']}")
    if "ajustes.fin" in r: break
    if time.time() - quieto > 900: m.foto("trabada"); m.sh("tail -3 /tmp/ajustes.err; free -m; ps aux --sort=-rss | head -5 | cut -c1-150"); break
va("recorre todas las paginas", van >= len(PAG)); va("nada se devuelve ni abre ventanas ajenas", malas == 0); m.sh("sort /tmp/ajustes.err | uniq -c | sort -rn | head -30"); m.sh("pkill onda-ajustes")
fin()
