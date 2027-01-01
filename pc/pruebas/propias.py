"""Las apps que reemplazan a las de KDE: Textos, PDF, Tienda y Reproductor. Que abran solas al tocar un archivo y hagan lo suyo."""
import re
from pasos import *
import json
va, fin = cuenta(); m = Maquina(disco("propias"), f"{AQUI}/onda.iso", "propias"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("sh /usr/lib/onda/asienta.sh 2>&1 | tail -3; apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $(cat /usr/share/onda/hacen-falta) 2>&1 | tail -3", 400); m.sh("systemctl stop sddm; for i in $(seq 40); do pgrep -u 1000 >/dev/null || break; sleep .5; done; systemctl start sddm", 60); time.sleep(15); m.hasta("pgrep -x plasmashell", "escritorio otra vez", 200); time.sleep(45); m.sh("pkill onda-bienvenida"); P = mano(m)
m.sh("dpkg -s qml6-module-qtquick-pdf qml6-module-org-kde-syntaxhighlighting | grep -E '^(Package|Status)'", 30)
viva = lambda n: m.sh(f"pgrep -f '^(/usr/bin/)?{n}( |$)' | head -1", 15, True).strip() != ""
for t, a in (("text/plain", "onda-textos"), ("text/x-python", "onda-textos"), ("application/pdf", "onda-pdf"), ("video/mp4", "onda-reproductor"), ("video/x-matroska", "onda-reproductor")):
    va(f"{t} es de {a}", f"{a}.desktop" in P(f"xdg-mime query default {t}"))
P("ls ~/Documentos ~/Videos ~/Vídeos 2>/dev/null; mkdir -p ~/p; printf 'uno\\ndos\\n' > ~/p/nota.txt; python3 -I /usr/lib/onda/pdf.py texto Prueba < ~/p/nota.txt; cp /usr/share/wallpapers/Onda-Videos/neon.mp4 ~/p/peli.mp4; printf '1\\n00:00:00,500 --> 00:01:00,000\\nHola Tomás\\n' > ~/p/peli.srt; find ~ -name '*.pdf' | head")
# Textos
P("xdg-open ~/p/nota.txt"); time.sleep(8); va("el texto abre en Textos", viva("onda-textos")); m.foto("textos"); m.tecla("ctrl", "end"); m.escribe("tres"); time.sleep(1); m.tecla("ctrl", "s"); time.sleep(2); va("guarda", "tres" in P("cat ~/p/nota.txt"))
m.escribe("cuatro"); time.sleep(3); m.tecla("alt", "f4"); time.sleep(3); va("no escribe lo que no se guardo", "cuatro" not in P("cat ~/p/nota.txt")); m.abre("onda-textos"); time.sleep(6); m.foto("textos-vuelve"); m.tecla("ctrl", "s"); time.sleep(2); va("lo no guardado seguia ahi", "trescuatro" in P("cat ~/p/nota.txt")); m.sh("pkill onda-textos")
# el que llamaba a Kate
m.abre("sh", "-c", "'gtk-launch org.kde.kate ~/p/nota.txt; sleep 25'"); time.sleep(8); va("quien llama a Kate abre Textos", viva("onda-textos") and not viva("kate")); m.sh("pkill onda-textos; pkill kate")
# PDF
P("F=$(find ~ -name '*.pdf' | head -1); [ -n \"$F\" ] || { soffice --headless --convert-to pdf --outdir ~/p ~/p/nota.txt >/dev/null 2>&1; F=~/p/nota.pdf; }; cp \"$F\" ~/p/x.pdf 2>/dev/null; ls -la ~/p; xdg-open ~/p/x.pdf", 90); time.sleep(10); va("el PDF abre en la app", viva("onda-pdf")); m.foto("pdf"); m.tecla("ctrl", "f"); time.sleep(1); m.escribe("dos"); time.sleep(4); m.foto("pdf-busca"); m.tecla("esc"); m.tecla("ctrl", "p"); time.sleep(3); m.foto("pdf-imprime"); m.sh("pkill onda-pdf")
# Video
P("xdg-open ~/p/peli.mp4"); time.sleep(9); va("el video abre en el Reproductor", viva("onda-reproductor")); m.foto("video")
MP = "qdbus6 org.mpris.MediaPlayer2.onda_reproductor /org/mpris/MediaPlayer2 org.mpris.MediaPlayer2.Player."
va("esta sonando", "Playing" in P(MP + "PlaybackStatus")); va("la pantalla no se apaga", "onda-reproductor" in P("busctl --user call org.kde.Solid.PowerManagement.PolicyAgent /org/kde/Solid/PowerManagement/PolicyAgent org.kde.Solid.PowerManagement.PolicyAgent ListInhibitions"))
m.tecla("f"); time.sleep(3); m.foto("video-lleno"); m.tecla("esc"); time.sleep(2); m.tecla("spc"); time.sleep(2); va("pausa con la barra", "Paused" in P(MP + "PlaybackStatus")); va("en pausa si se puede apagar", "onda-reproductor" not in P("busctl --user call org.kde.Solid.PowerManagement.PolicyAgent /org/kde/Solid/PowerManagement/PolicyAgent org.kde.Solid.PowerManagement.PolicyAgent ListInhibitions"))
m.tecla("meta_l", "shift", "p"); time.sleep(3); m.foto("ventanita"); m.sh("pkill -f onda-reproducto")
# Tienda
m.abre("onda-tienda"); time.sleep(25); m.foto("tienda"); r = P("python3 -I /usr/lib/onda/tienda.py lista | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d.get(\"l\", [])), d.get(\"error\"))'", 90)
if r.split()[:1] == ["0"] or "None" not in r: time.sleep(120); m.foto("tienda-trajo"); r = P("python3 -I /usr/lib/onda/tienda.py lista | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d.get(\"l\", [])), d.get(\"error\"))'", 90)
va("la Tienda tiene catalogo", r.split()[:1] != [] and r.split()[0].isdigit() and int(r.split()[0]) > 1000); m.abre("onda-tienda", "busca:dibujar"); time.sleep(6); m.foto("tienda-busca"); m.abre("onda-tienda", "appstream://org.gimp.GIMP"); time.sleep(12); m.foto("tienda-ficha"); r = P("python3 -I /usr/lib/onda/tienda.py ficha org.gimp.GIMP"); va("la ficha sale en español", "GIMP es" in r and not re.search("[\u0400-\u04ff]", r)); m.sh("pkill onda-tienda")
# Buscar, Archivos y Ajustes como los pidio Tomas
P("python3 -I /usr/lib/onda/atajos.py buscar"); time.sleep(3); m.foto("buscar"); m.escribe("calcu"); time.sleep(3); m.foto("buscar-calcu"); m.tecla("ret"); time.sleep(5); va("lo que se busca se abre", viva("onda-calculadora")); m.sh("pkill onda-calculador")
m.tecla("meta_l", "s"); time.sleep(3); m.foto("windows-s"); m.tecla("esc"); time.sleep(1)
m.abre("onda-archivos"); time.sleep(6); m.foto("archivos-inicio"); m.abre("onda-archivos", "equipo"); time.sleep(3); m.foto("archivos-equipo"); m.sh("pkill onda-archivos"); m.abre("onda-ajustes"); time.sleep(7); m.foto("ajustes-inicio"); m.abre("onda-ajustes", "acerca"); time.sleep(3); m.foto("ajustes-acerca"); m.sh("pkill onda-ajustes")
va("KDE Connect no se prende sin celular", not viva("kdeconnectd"))
# la barra
m.foto("barra"); print(P("grep -h launchers ~/.config/plasma-org.kde.plasma.desktop-appletsrc")); va("la barra ya no tiene la tienda de KDE", "org.kde.discover" not in P("grep -h launchers ~/.config/plasma-org.kde.plasma.desktop-appletsrc"))
m.sh("journalctl -b --no-pager -p 4 | grep -E 'qrc:|onda-(textos|pdf|tienda|reprod)' | sort | uniq -c | sort -rn | head -20 | cut -c1-220", 30); m.apaga(); fin()
