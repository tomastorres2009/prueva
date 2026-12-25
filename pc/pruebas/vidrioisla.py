"""La isla con el vidrio de verdad: quieta, con mensaje, abierta y con Esparki, sobre el fondo y sobre una ventana blanca; y solida al apagar el vidrio."""
from pasos import *
m = Maquina(disco("vidrioisla"), f"{AQUI}/onda.iso", "vidrioisla"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(45); m.sh("pkill onda-bienvenida")
if os.environ.get("ARREGLOS") == "si":
    m.trae("usr/lib/onda/vidrio.sh", "usr/share/kwin/scripts/onda-isla/contents/code/main.js")
    m.sh("cd /tmp; for p in onda-isla onda-ajustes; do F=$(curl -s http://10.0.2.2:8124/ | grep -o \"${p}_[0-9.]*_amd64.deb\" | head -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -1; done; pkill -x onda-isla; sleep 1", 120); m.abre("onda-isla"); time.sleep(6)
    G = "busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting"; m.abre("bash", "-c", f"'{G} unloadScript s onda-isla; {G} loadScript ss /usr/share/kwin/scripts/onda-isla/contents/code/main.js onda-isla; {G} start'"); time.sleep(3)
m.sh("""cat > /tmp/app.py <<'F'
import sys
from gi.repository import Gio, GLib
b = Gio.bus_get_sync(Gio.BusType.SESSION, None); L = GLib.MainLoop()
b.call_sync("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications", "Notify", GLib.Variant("(susssasa{sv}i)", ("WhatsApp", 0, "whatsapp", "Laura", "¿Vienes hoy a comer?", ["inline-reply", "Responder"], {}, 0)), None, 0, -1, None)
GLib.timeout_add_seconds(int(sys.argv[1]), L.quit); L.run()
F
cat > /tmp/blanco.html <<'F'
<body style="margin:0;background:#fff;font:26px sans-serif;color:#111"><script>for(let i=0;i<60;i++)document.write('Una pagina blanca con letras negras detras de la isla para ver si se lee. ')</script>
F
true""")


def vueltas(donde):
    m.foto(f"{donde}-quieta"); m.abre("python3", "/tmp/app.py", "14"); time.sleep(4); m.foto(f"{donde}-mensaje"); m.clic(1130, 44); time.sleep(2); m.escribe("ya voy"); time.sleep(1); m.foto(f"{donde}-escribe"); m.tecla("esc"); time.sleep(14)
    m.clic(960, 32); time.sleep(2.5); m.foto(f"{donde}-abierta"); m.clic(300, 700); time.sleep(3)


vueltas("fondo")
m.abre("google-chrome-stable", "--no-first-run", "--start-maximized", "--app=file:///tmp/blanco.html"); time.sleep(25); vueltas("blanco"); m.sh("pkill -f chrome; true"); time.sleep(3)
m.abre("/usr/lib/onda/vidrio.sh", "no"); time.sleep(5); m.foto("sin-vidrio"); m.abre("/usr/lib/onda/vidrio.sh", "si"); time.sleep(5); m.foto("otra-vez-vidrio")
m.sh("journalctl -b --no-pager | grep -iE 'Isla.qml|onda-isla' | tail -8 | cut -c1-220"); m.apaga()
