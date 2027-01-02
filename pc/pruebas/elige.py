"""La ventana de Onda para abrir y guardar, en programas que no son de Onda: Firefox, Chrome, LibreOffice, Kate y uno de GTK. No solo que salga: que el archivo elegido llegue."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("elige"), f"{AQUI}/onda.iso", "elige"); al_instalador(m); P = mano(m)
esta = lambda: m.sh("pgrep -f '[o]nda-elegir' | head -1", 15, True).strip() != ""
def sale(t=25):
    a = time.time()
    while time.time() - a < t:
        if esta(): time.sleep(7); return True
        time.sleep(1)
    return False
def escribe_y_acepta(n): m.escribe(n); time.sleep(1); m.tecla("ret"); time.sleep(4)
m.sh("loginctl unlock-sessions"); P("mkdir -p ~/Documentos; echo 'hola de Onda' > ~/Documentos/carta.txt; cp ~/Documentos/carta.txt ~/; cp ~/Documentos/carta.txt ~/Escritorio/; kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false")
H = P("echo $HOME").strip().splitlines()[-1]
P("echo '<input type=file id=f autofocus style=\"font-size:60px;margin:200px\" onchange=\"document.title=f.files[0].name+f.files[0].size\">' > ~/s.html")
K = "var l = workspace.windowList(); for (var i = 0; i < l.length; i++) if (String(l[i].resourceClass).indexOf('elegir') >= 0) console.info('PEGADA ' + l[i].transient + ' ' + l[i].skipTaskbar);"
def pegada():
    import base64
    m.sh(f"echo {base64.b64encode(K.encode()).decode()} | base64 -d > /tmp/k.js; chmod 644 /tmp/k.js"); P("qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/k.js zzk; qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.start; sleep 1; qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript zzk"); return m.sh("journalctl --since -20s --no-pager | grep -o 'PEGADA.*' | tail -1")
m.abre("firefox-esr", "--headless"); time.sleep(20); m.sh("pkill -f firefox; pkill -f onda/portal.py"); time.sleep(3)
for n, orden in (("firefox", ("firefox-esr", "--new-window")), ("chrome", ("google-chrome-stable", "--no-first-run"))):
    m.abre(*orden, f"file://{H}/s.html"); time.sleep(28); m.foto(f"{n}-pagina"); m.clic(*((644, 372) if n == "firefox" else (1006, 372))); ok = sale(); print(m.sh("pgrep -af '[o]nda-elegir' | grep -o 'padre.\\{60\\}'", 15, True)); m.foto(f"{n}-abrir"); va(f"{n} abre con la ventana de Onda", ok); va(f"{n}: pegada a su programa y sin icono suelto", "true true" in pegada())
    if ok: escribe_y_acepta("carta"); m.foto(f"{n}-elegido"); va(f"{n}: la ventana se cerro al elegir", not esta())
    m.tecla("ctrl", "s"); ok = sale(12); m.foto(f"{n}-guardar"); va(f"{n} guarda con la ventana de Onda", ok)
    if ok: m.tecla("ret"); time.sleep(5); print(m.sh(f"ls -la {H} {H}/Descargas {H}/Documentos | grep -i html"))
    m.sh("pkill -f firefox; pkill -f chrome"); time.sleep(4)
m.abre("libreoffice", "--writer", "--nologo"); time.sleep(40); m.tecla("esc"); m.escribe("Prueba de Onda"); m.tecla("ctrl", "g"); ok = sale(); m.foto("libreoffice-guardar"); va("LibreOffice guarda con la ventana de Onda", ok)
if ok: m.tecla("ctrl", "a"); m.escribe("informe"); m.tecla("ret"); time.sleep(7); m.foto("libreoffice-guardado"); va("y el documento quedo", "informe.odt" in m.sh(f"find {H} -name 'informe*'"))
m.tecla("ctrl", "o"); ok = sale(); m.foto("libreoffice-abrir"); va("LibreOffice abre con la ventana de Onda", ok); m.tecla("esc"); time.sleep(2); m.sh("pkill soffice; true"); time.sleep(3)
m.abre("kate", "-b"); time.sleep(16); m.tecla("ctrl", "o"); va("Kate abre con la ventana de Onda", sale()); escribe_y_acepta("carta"); m.foto("kate-abierto"); m.sh("pkill kate")
open("/tmp/g.py", "w").write("""import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk
d = Gtk.FileChooserNative.new('Abrir', None, Gtk.FileChooserAction.OPEN, None, None); r = d.run(); open('/tmp/gtk.txt', 'w').write(str(d.get_filename()))
"""); import base64
m.sh("echo " + base64.b64encode(open("/tmp/g.py", "rb").read()).decode() + " | base64 -d > /tmp/g.py"); m.abre("python3", "/tmp/g.py"); ok = sale(); m.foto("gtk-abrir"); va("los de GTK abren con la ventana de Onda", ok)
if ok: escribe_y_acepta("carta"); va("y el archivo elegido llega al programa", "carta.txt" in m.sh("cat /tmp/gtk.txt"))
m.apaga(); fin()
