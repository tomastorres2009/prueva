"""Un robot toca todo Ajustes: cada interruptor tiene que quedarse como se puso, cada lista con lo elegido, y nada puede abrir ventanas de KDE. Tambien la ventana de instalar y la app Códigos."""
from pasos import *
import json as js
va, fin = cuenta(); m = Maquina(disco("ajustes"), f"{AQUI}/onda.iso", "ajustes"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("/usr/lib/onda/asienta.sh 2>&1 | tail -3", 200); P = mano(m); P("systemctl --user restart plasma-plasmashell"); time.sleep(20)
P("kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false; qdbus6 org.freedesktop.ScreenSaver /ScreenSaver configure"); m.trae_a("pruebas/ajustes_dentro.py", "/usr/local/bin/ajustes_dentro.py")
PAG = 'apariencia temas dock isla widgets animaciones estilo puntero encendido modos k-pc k-ventiladores k-potencia k-luces bateria rendimiento mando pantalla k-sonido red vpn n-inicio celular z-red cuenta familia frecuencia bloqueo d-inicio d-antivirus d-cuarentena d-red d-conexiones d-permisos d-integridad d-accesos d-volver d-copias d-privada d-apps d-equipo d-historial d-motores b-privacidad claude avisos apps instaladas b-limpieza teclado atajos gestos acceso z-arregla z-usb z-escaner z-color z-luego b-equipo general actualizar b-nucleo espacio nube fecha impresoras acerca b-proyecto'.split()
m.abre("sh", "-c", f"'python3 /usr/local/bin/ajustes_dentro.py /tmp/ajustes.json {','.join(PAG)} >/tmp/ajustes.txt 2>&1; touch /tmp/ajustes.fin'"); t = time.time(); van = 0; quieto = time.time()
while time.time() - t < 6000:
    time.sleep(20); r = m.sh("cat /tmp/ajustes.json 2>/dev/null | tr -d '\\n' | wc -c; ls /tmp/ajustes.fin 2>/dev/null; grep -c pagina /tmp/ajustes.txt", 20, True); n = int(re.findall(r"\d+", r)[-1]) if re.search(r"\d", r) else 0
    if n != van: van = n; quieto = time.time(); m.foto(f"pag-{n:02d}") if n % 4 == 0 else None
    if "ajustes.fin" in r: break
    if time.time() - quieto > 420: m.foto("trabada"); m.sh("tail -3 /tmp/ajustes.err; ps aux | grep -c onda-"); break
r = m.sh("cat /tmp/ajustes.txt", 60, True); malas = 0
for l in re.findall(r"\{.*\}", r):
    try: d = js.loads(l)
    except ValueError: continue
    print(f"{d['pagina']}: bien {d['bien']}", *["\n   MAL  " + x for x in d["mal"]], *["\n   raro " + x for x in d["raro"]], flush=True); malas += len(d["mal"])
va("recorre todas las paginas", van >= len(PAG)); va("nada se devuelve ni abre ventanas ajenas", malas == 0); m.sh("sort /tmp/ajustes.err | uniq -c | sort -rn | head -30"); m.sh("pkill onda-ajustes")
# --- Códigos, de punta a punta ---
C = "python3 -I /usr/lib/onda/codigos.py"; clave = "live"
print(m.sh("cat /etc/pam.d/passwd; systemctl status onda-pin.socket --no-pager | head -4")); P("echo mareazul72 > /tmp/x"); m.sh("echo \"$(getent passwd 1000 | cut -d: -f1):mareazul72\" | chpasswd")
r = P(f"""echo '{{"nueva":"secreto1","contrasena":"mareazul72"}}' | {C} activa"""); va("pone la proteccion", '"si": true' in r); r = P("""echo '{"actual":"mareazul72","nueva":"Sol de mayo 9"}' | python3 -I /usr/lib/onda/persona.py clave"""); va("sin codigo no cambia la clave", "código" in r.lower())
r = P("printf 'mareazul72\\nSol de mayo 9\\nSol de mayo 9\\n' | passwd"); va("ni por la terminal", "digo" in r and m.sh("echo mareazul72 | su $(id -nu 1000) -s /bin/true -c true; passwd -S $(id -nu 1000)", calla=True) != "")
P(f"""echo '{{"contrasena":"mareazul72","para":"Cambiar la contraseña"}}' | {C} pide"""); m.abre("onda-codigos"); time.sleep(4); m.foto("codigos-cerrada"); m.escribe("secreto1"); m.tecla("ret"); time.sleep(3); m.foto("codigos-abierta"); r = P(f"""echo '{{"clave":"secreto1"}}' | {C} abre"""); k = re.search(r'"codigo": "(\d{6})"', r); va("el codigo llega a la app", bool(k))
P(f"""echo '{{"codigo":"{k[1] if k else 0}"}}' | {C} confirma"""); time.sleep(5); m.foto("codigos-espera"); m.sh("sed -i 's/\"p\": [0-9.]*/\"p\": -4000/g' /var/lib/onda/codigos/1000.json"); r = P("""echo '{"actual":"mareazul72","nueva":"Sol de mayo 9"}' | python3 -I /usr/lib/onda/persona.py clave"""); va("pasada la hora si cambia", '"bien": true' in r)
# --- instalar mostrando ---
m.sh("pkill onda-codigos; cd /tmp && apt-get download sl 2>&1 | tail -1; chmod 644 /tmp/sl_*.deb"); m.abre("sh", "-c", "'onda-instala /tmp/sl_*.deb'"); time.sleep(8); m.foto("instala-deb"); m.sh("pkill onda-instala"); fin()
