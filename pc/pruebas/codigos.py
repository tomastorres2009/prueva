"""La app Códigos de punta a punta, y la ventana de instalar."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("codigos"), f"{AQUI}/onda.iso", "codigos"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("/usr/lib/onda/asienta.sh 2>&1 | tail -3", 200); P = mano(m); P("systemctl --user restart plasma-plasmashell"); time.sleep(20)
P("kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false; qdbus6 org.freedesktop.ScreenSaver /ScreenSaver configure"); m.sh("systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target 2>&1 | tail -1; loginctl unlock-sessions")
# --- Códigos, de punta a punta ---
C = "python3 -I /usr/lib/onda/codigos.py"; clave = "live"
print(m.sh("cat /etc/pam.d/passwd; systemctl status onda-pin.socket --no-pager | head -4")); P("echo mareazul72 > /tmp/x"); m.sh("echo \"$(getent passwd 1000 | cut -d: -f1):mareazul72\" | chpasswd")
r = P(f"""echo '{{"nueva":"secreto1","contrasena":"mareazul72"}}' | {C} activa"""); va("pone la proteccion", '"si": true' in r); r = P("""echo '{"actual":"mareazul72","nueva":"Sol de mayo 9"}' | python3 -I /usr/lib/onda/persona.py clave"""); va("sin codigo no cambia la clave", "código" in r.lower())
r = P("printf 'mareazul72\\nSol de mayo 9\\nSol de mayo 9\\n' | passwd"); va("ni por la terminal", "digo" in r and m.sh("echo mareazul72 | su $(id -nu 1000) -s /bin/true -c true; passwd -S $(id -nu 1000)", calla=True) != "")
P(f"""echo '{{"contrasena":"mareazul72","para":"Cambiar la contraseña"}}' | {C} pide"""); m.abre("onda-codigos"); time.sleep(4); m.foto("codigos-cerrada"); m.escribe("secreto1"); m.tecla("ret"); time.sleep(3); m.foto("codigos-abierta"); r = P(f"""echo '{{"clave":"secreto1"}}' | {C} abre"""); k = re.search(r'"codigo": "(\d{6})"', r); va("el codigo llega a la app", bool(k))
P(f"""echo '{{"codigo":"{k[1] if k else 0}"}}' | {C} confirma"""); time.sleep(5); m.foto("codigos-espera"); m.sh("sed -i 's/\"p\": [0-9.]*/\"p\": -4000/g' /var/lib/onda/codigos/1000.json"); r = P("""echo '{"actual":"mareazul72","nueva":"Sol de mayo 9"}' | python3 -I /usr/lib/onda/persona.py clave"""); va("pasada la hora si cambia", '"bien": true' in r)
# --- instalar mostrando ---
m.sh("pkill onda-codigos; cd /tmp && apt-get download sl 2>&1 | tail -1; chmod 644 /tmp/sl_*.deb"); m.abre("sh", "-c", "'onda-instala /tmp/sl_*.deb'"); time.sleep(8); m.foto("instala-deb"); m.sh("pkill onda-instala"); fin()
