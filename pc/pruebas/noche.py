"""Lo nuevo de la 0.14 dentro de una PC completa, con internet: cada pieza se usa de verdad y al final se dice cual fallo."""
from pasos import *
import base64, re
m = Maquina(disco("noche"), f"{AQUI}/onda.iso", "noche"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(45); m.sh("pkill onda-bienvenida")
MAL = []
def V(o): return m.abre("bash", "-c", f"'echo {base64.b64encode(o.encode()).decode()} | base64 -d | bash'")
def P(dice, o, vale, espera=60):
    """Corre algo como la persona y mira que en lo que contesta este lo que debe."""
    m.sh("rm -f /tmp/sal /tmp/fin; true"); V(f"export NO_COLOR=1 QT_FORCE_STDERR_LOGGING=1; L=/usr/lib/onda; Y='python3 -I /usr/lib/onda'; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin"); r = m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; tail -c 1500 /tmp/sal", espera + 15) or ""
    bien = re.search(vale, r, re.S); bien or MAL.append(dice); print(("BIEN  " if bien else "MAL   ") + dice, flush=True); return r
def F(orden, dice, espera=8): V(orden); time.sleep(espera); m.foto(dice); m.sh(f"pkill {orden.split()[0][:15]}; true")
P("servicios", "systemctl --user is-active onda-vigia onda-limpieza.timer; systemctl --user --failed --no-legend", r"active\nactive")
m.sh("systemctl is-enabled onda-regresa onda-android; ls -la /dev/video20; systemctl --failed --no-pager | head; systemd-analyze; systemd-analyze blame | head -12")
P("estilo", "onda estilo; $Y/estilo.py iconos Papirus | head -c 60; $Y/estilo.py iconos Onda | head -c 60; $Y/estilo.py puntero Onda-puntero | head -c 60", r'puntero\s+Onda.*"iconos": "Papirus".*"iconos": "Onda"')
P("tema para compartir", "$Y/temas_comparte.py guarda /tmp/mio.ondatema; $Y/temas_comparte.py pon /tmp/mio.ondatema; $Y/temas_comparte.py vuelve; $Y/temas_comparte.py comunidad", r'"si": true.*"nombre": "mio".*"nombre": "antes"')
P("corre en Onda", "onda corre gta v; onda corre fortnite", r"Theft Auto.*(?:Anda|falla|antitrampas).*(?:Epic no deja|antitrampas)", 40)
P("otra voz", "$Y/voces.py baja es_MX-ald-medium | tail -1; $Y/voces.py prueba es_MX-ald-medium; $Y/voces.py pon onda | head -c 30", r'"cual": "es_MX-ald-medium".*"si": true', 240)
P("traductor portugues", "$Y/traductor.py baja pt | tail -1 | head -c 200; echo 'Hola, buenos días' | $Y/traductor.py traduce es pt", r'"a": "pt", "t": "[^"]*[Bb]om', 240)
P("calendario de afuera", "$Y/calendario.py suma https://calendars.icloud.com/holidays/co_es.ics; $Y/calendario.py entre 2026-12-20 2027-01-15 | head -c 700; $Y/calendario.py cuentas", r'"nombre": "[^"]+".*"afuera"', 60)
P("rutinas", """$Y/rutinas.py pon '{"nombre":"probando","pasos":["modo claro","volumen al 30"],"hora":"07:15","dias":[0,1]}'; systemctl --user list-timers --no-pager | grep rutina; onda rutina probando; sleep 9; onda aspecto | head -3; $Y/aspecto.py estado; onda aspecto oscuro""", r'onda-rutina.*"claro": true', 60)
P("fotos por contenido", "cp /usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg ~/Imágenes/a1.jpg; cp /usr/share/wallpapers/Onda-Neon/contents/images/1920x1080.jpg ~/Imágenes/a2.jpg; $Y/fotos_busca.py prepara | tail -1; $Y/fotos_busca.py indexa | tail -1; onda fotos un lago con montañas; $Y/fotos_busca.py grupos | head -c 200", r'"listas": \d.*a1\.jpg', 400)
P("cuenta de Frecuencia", "$Y/cuenta.py mira | cut -c1-200; echo '{\"quien\": \"nadie-de-prueba\", \"clave\": \"falsa\"}' | $Y/cuenta.py entra", r'"conectada": true, "entro": false.*no coinciden', 60)
P("desbloquear con el celular", "D=$Y/desbloquea.py; R=$XDG_RUNTIME_DIR; S=$(loginctl show-user $(id -u) -p Display --value); echo '{\"cel1\": \"Redmi\"}' > ~/.config/onda-desbloqueo.json; h() { loginctl show-session $S -p LockedHint --value; }; ls $R/onda-clave; $D cierra cel1; sleep 6; h; $D abre otro; $D abre cel1; sleep 3; echo tras=$(h); touch -d '2 days ago' $R/onda-clave; rm -f $R/onda-desbloqueo; $D cierra cel1; sleep 6; $D abre cel1; echo vieja=$(h); touch $R/onda-clave; $D abre cel1; sleep 2; echo fin=$(h)", r'yes.*no puede desbloquear.*"bien": true.*tras=no.*Hace más de un día.*vieja=yes.*fin=no', 90)
P("antivirus dormido", "D='busctl --system call org.onda.Defensa /org/onda/Defensa org.onda.Defensa Estado'; $D | cut -c1-400; systemctl is-active clamav-daemon.service; printf '%s%s' 'X5O!P%@AP[4\\PZX54(P^)7CC)7}$' 'EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*' > ~/Descargas/prueba.com; for i in $(seq 90); do [ -e ~/Descargas/prueba.com ] || break; sleep 1; done; ls ~/Descargas/prueba.com; $D | cut -c1-400; systemctl is-active clamav-daemon.service", r'dormido..: true.*inactive.*(?:No such|No existe|no se puede).*cuarentena..: 1.*\bactive', 130)
m.sh("""cat > /tmp/app.py <<'F'
import sys
from gi.repository import Gio, GLib
b = Gio.bus_get_sync(Gio.BusType.SESSION, None); L = GLib.MainLoop()
b.signal_subscribe(None, "org.freedesktop.Notifications", None, None, None, 0, lambda c, s, p, i, n, a: print("LLEGA", n, a.unpack(), flush=True))
b.call_sync("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications", "Notify", GLib.Variant("(susssasa{sv}i)", ("WhatsApp", 0, "whatsapp", "Laura", "Vienes hoy a comer?", ["inline-reply", "Responder"], {}, 0)), None, 0, 9000, None)
GLib.timeout_add_seconds(int(sys.argv[1]), L.quit); L.run()
F
true""")
P("contestar desde la isla por orden", "(python3 /tmp/app.py 12 > /tmp/a1.log 2>&1 &); sleep 5; onda responde ya voy; sleep 9; cat /tmp/a1.log", r"Enviado a Laura.*NotificationReplied.*ya voy", 60)
m.abre("python3", "/tmp/app.py", "40", ">", "/tmp/a2.log"); time.sleep(5); m.foto("mensaje"); m.clic(1130, 44); time.sleep(2); m.foto("mensaje-abierto"); m.escribe("salgo ya"); time.sleep(1); m.foto("mensaje-escrito"); m.tecla("ret"); time.sleep(3); m.foto("mensaje-enviado")
P("carpeta en la barra", "onda barra carpeta ~/Descargas; sleep 3; onda barra; grep AppletOrder ~/.config/plasma-org.kde.plasma.desktop-appletsrc", r"Carpetas +Descargas", 90)
P("grupo de ventanas", "(onda-notas &); (onda-calculadora &); sleep 7; onda trabajo guarda Tareas; onda trabajo esconde Tareas; sleep 1; $Y/ventanas.py ahora | head -c 700; onda trabajo abre Tareas; sleep 1; $Y/ventanas.py ahora | head -c 700; pkill onda-notas; pkill onda-calculadora", r'"min": true.*"min": false', 90)
P("proyectos", "$Y/proyecto.py nuevo python 'Hola mundo'; cd ~/Proyectos/hola-mundo 2>/dev/null || cd ~/Proyectos/hola; .venv/bin/python main.py", r"Hola desde", 60)
P("limpieza", "onda limpia ya; $Y/limpia.py cada no; $Y/limpia.py cada si", r"Liberé.*false.*true", 60)
P("firmar pdf", """printf '# Hola\\n' > /tmp/h.txt; cupsfilter /tmp/h.txt > /tmp/h.pdf 2>/dev/null || python3 -c "import cairo;s=cairo.PDFSurface('/tmp/h.pdf',400,500);c=cairo.Context(s);c.move_to(40,60);c.show_text('Contrato');c.show_page();s.finish()"; echo '{"trazos":[[[0,0],[20,30],[60,10],[90,40]]],"tinta":"azul"}' | $Y/pdf.py firma; echo '{"cosas":[{"pag":0,"x":0.1,"y":0.5,"an":0.4,"al":0.1,"que":"firma"}]}' | $Y/pdf.py guarda /tmp/h.pdf; ls -la /tmp/h*firmado.pdf""", r"h firmado\.pdf.*h firmado\.pdf")
P("editor de video", """ffmpeg -v error -y -f lavfi -i testsrc=s=640x360:d=3 -pix_fmt yuv420p /tmp/v1.mp4; echo '{"partes":[{"ruta":"/tmp/v1.mp4","de":0,"a":2,"texto":"Hola ñ"},{"ruta":"/tmp/v1.mp4","de":1,"a":3}],"forma":"ancho","calidad":720,"paso":1}' | $Y/video.py arma | tail -1""", r'"listo": "[^"]+\.mp4", "dura": 3\.5', 120)
P("carpeta privada", "echo clave1234 | $Y/privada.py crea; echo hola > ~/Privada/a.txt; $Y/privada.py cierra; ls ~/Privada; echo mala | $Y/privada.py abre; echo clave1234 | $Y/privada.py abre; cat ~/Privada/a.txt; $Y/privada.py cierra", r'"abierta": true.*"abierta": false.*error.*"abierta": true.*hola', 60)
P("claves", """echo '{"sitio":"ejemplo.com","usuario":"tomas","clave":"Prueba-1234567"}' | timeout 40 $Y/claves.py pon; timeout 20 $Y/claves.py lista | head -c 400; echo password | timeout 20 $Y/claves.py revisa""", r"(?:ejemplo\.com|sin instalarla)", 95)
P("diccionario", "$Y/pensar.py significa efímero | head -c 500; echo 'ola como estaz' | $Y/pensar.py corrige | head -c 300", r"(?:dura|breve|corta|pasajer)", 60)
P("leer en voz alta", "$Y/lector.py lee 'Hola, esto es una prueba'; sleep 2; $Y/lector.py estado; $Y/lector.py calla", r"\{", 60)
P("nubes", "$Y/nube.py estado; rclone version | head -1", r"rclone v")
P("Windows en el equipo", "$Y/windows.py discos", r"\{")
P("celular", "onda celular", r"No hay un celular")
P("revisar equipo", "onda-revisar", r"Internet")
P("comandos", "onda ayuda | wc -l; onda mira; sleep 1", r"\d\d")
time.sleep(1); m.foto("mira"); V("onda mira")
P("pilas", "cd ~/Descargas; touch a.jpg b.jpg c.pdf d.pdf; onda archivos ordena ~/Descargas; ls; onda archivos deshace; ls", r"Fotos.*a\.jpg")
# El control como teclado: un control de mentira escribe en Notas
import pathlib
b64 = base64.b64encode(pathlib.Path(__file__).with_name("mandovirtual.py").read_bytes()).decode()
m.sh(f"echo {b64} | base64 -d > /tmp/mv.py; rm -f /tmp/aprieta; systemd-run --quiet --collect python3 -u /tmp/mv.py; sleep 2; ls /dev/input/event*", 20); V("onda-notas nueva"); time.sleep(7)
P("control como teclado", "$Y/mandoteclas.py pon a H; $Y/mandoteclas.py pon b O; $Y/mandoteclas.py si | head -c 40; sleep 3; echo a b y x > /tmp/aprieta; sleep 4; $Y/mandoteclas.py no | head -c 40; sleep 1; cat ~/Documentos/Notas/Nota*.txt", r"ho[re]{2}", 40); m.foto("control-escribe"); m.sh("pkill onda-notas; echo fuera >> /tmp/aprieta")
# Invitado y tiempo de pantalla, como administrador
r = m.sh("/usr/lib/onda/invitado.sh si; id invitado; passwd -S invitado; ls -la /home/invitado | head -5; touch /home/invitado/secreto; systemctl start user@$(id -u invitado); ls /home/invitado/secreto; systemctl stop user@$(id -u invitado); ls -A /home/invitado | head -3; /usr/lib/onda/invitado.sh no; id invitado", 60) or ""
if r.count("No such file") + r.count("No existe") < 1 or "uid=" not in r: MAL.append("invitado")
r = m.sh("useradd -m -s /bin/bash nino; /usr/lib/onda/limites.py pon nino 60 07:00 21:00; systemctl is-active onda-limites.timer; /usr/lib/onda/limites.py mira; /usr/lib/onda/limites.py regala nino 30; /usr/lib/onda/limites.py cuida; /usr/lib/onda/limites.py mira; /usr/lib/onda/limites.py quita nino; systemctl is-active onda-limites.timer; userdel -r nino", 60) or ""
if '"min": 60' not in r or '"regalo": 30' not in r: MAL.append("tiempo de pantalla")
# El aviso de microfono: algo graba y la isla lo cuenta
V("pw-record --target auto /tmp/x.wav"); time.sleep(4); m.foto("aviso-microfono"); m.sh("pkill pw-record")
for o, d in (("onda-bienvenida", "bienvenida"), ("onda-bienvenida equipo", "equipo"), ("onda-bienvenida corre", "corre"), ("onda-galeria personas", "personas"), ("onda-pdf /tmp/h.pdf", "pdf"), ("onda-video /tmp/v1.mp4", "video"), ("onda-ajustes estilo", "estilo"), ("onda-ajustes temas", "temas"), ("onda-ajustes familia", "familia"), ("onda-ajustes celular", "celular"), ("onda-ajustes apariencia", "apariencia"), ("onda-esparki rutinas", "rutinas"), ("onda-calendario", "calendario"), ("onda-traductor", "traductor"), ("onda-notas nueva", "notas"), ("onda-claves", "claves"), ("onda-estudio", "estudio")): F(o, d)
P("modo claro", "onda aspecto claro; sleep 5", r"."); V("onda-ajustes"); time.sleep(8); m.foto("claro"); P("modo oscuro", "onda aspecto oscuro", r".")
m.sh("journalctl -b --no-pager | grep -E '\\.qml:|Traceback|onda-[a-z]+\\[.*(rror|segf)' | tail -25 | cut -c1-240; coredumpctl list --no-pager | tail -5; free -m | sed -n 2p"); m.apaga()
print("FALLARON: " + ", ".join(MAL) if MAL else "Todo lo comprobado salió bien")
if MAL: raise SystemExit(1)
