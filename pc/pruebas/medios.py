"""Galeria y Musica en la ISO armada: listar, ver, editar, guardar, leer texto, tocar, letra, dos salidas y abrir desde el gestor de archivos."""
from pasos import *
m = Maquina(disco("medios"), f"{AQUI}/onda.iso", "medios"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(35); m.sh("pkill onda-bienvenida")
import base64
def P(orden, espera=60): return m.como(f"bash -c 'echo {base64.b64encode(orden.encode()).decode()} | base64 -d | bash'", espera=espera)
def V(orden): return m.abre("bash", "-c", f"'echo {base64.b64encode(orden.encode()).decode()} | base64 -d | bash'")
CREA = r'''
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
h = os.path.expanduser("~"); f = subprocess.run(["xdg-user-dir", "PICTURES"], capture_output=True, text=True).stdout.strip(); s = subprocess.run(["xdg-user-dir", "MUSIC"], capture_output=True, text=True).stdout.strip()
for d in (f, s): os.makedirs(d, exist_ok=True)
for i in range(30):
    im = Image.new("RGB", (4000, 3000) if i % 3 else (3000, 4000), ((i * 37) % 255, (i * 71) % 200, 160)); d = ImageDraw.Draw(im); d.ellipse((900, 700, 1900, 1700), fill="white"); p = f"{f}/IMG_{i:03}.jpg"; im.save(p, quality=88); os.utime(p, (1766000000 + i * 864000,) * 2)
im = Image.new("RGB", (1400, 800), "white"); ImageDraw.Draw(im).text((80, 120), "Cita el lunes\na las nueve", fill="black", font=ImageFont.load_default(90)); im.save(f"{f}/Nota.png")
for i, n in enumerate(("Uno", "Dos", "Tres")): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency={330 + i * 110}:duration=40", "-metadata", f"title={n}", "-metadata", "artist=Prueba", f"{s}/{n}.mp3"])
open(f"{s}/Uno.lrc", "w").write("[00:00.00]Primera\n[00:03.00]Segunda\n[00:06.00]Tercera\n[00:09.00]Cuarta\n")
'''
m.sh(f"echo {base64.b64encode(CREA.encode()).decode()} | base64 -d > /tmp/crea.py; chmod 644 /tmp/crea.py"); P("python3 /tmp/crea.py", 240)
P("time python3 -I /usr/lib/onda/galeria.py minis | wc -l; python3 -I /usr/lib/onda/galeria.py texto \"$(xdg-user-dir PICTURES)/Nota.png\"; xdg-mime query default image/jpeg; xdg-mime query default audio/mpeg; dpkg -l elisa gwenview 2>/dev/null | grep ^ii", 180)
m.abre("onda-galeria"); time.sleep(9); m.foto("galeria"); m.clic(740, 640); time.sleep(4); m.foto("visor"); m.sh("pkill onda-galeria")
V("onda-galeria \"$(xdg-user-dir PICTURES)/IMG_004.jpg\""); time.sleep(9); m.foto("desde-archivos"); m.tecla("right"); time.sleep(2); m.foto("siguiente")
P("python3 -I /usr/lib/onda/galeria.py guarda \"$(xdg-user-dir PICTURES)/IMG_004.jpg\" '{\"auto\":true,\"luz\":20,\"contraste\":0,\"color\":10,\"calor\":0,\"gira\":90,\"nivela\":3,\"espejo\":false,\"corta\":[0.1,0.1,0.8,0.8]}'"); m.sh("pkill onda-galeria")
MP = "qdbus6 org.mpris.MediaPlayer2.onda_musica /org/mpris/MediaPlayer2 org.mpris.MediaPlayer2.Player."
V("onda-musica \"$(xdg-user-dir MUSIC)/Uno.mp3\""); time.sleep(12); m.foto("musica"); P(f"{MP}PlaybackStatus; {MP}Position; {MP}Metadata | grep -E 'title|length'; {MP}Next; sleep 2; {MP}Metadata | grep title")
P("pactl load-module module-null-sink sink_name=a sink_properties=device.description=Parlante; pactl load-module module-null-sink sink_name=b sink_properties=device.description=Audifonos; python3 -I /usr/lib/onda/salidas.py pon a b; pactl info | grep 'Default Sink'; pactl list short sink-inputs | wc -l; python3 -I /usr/lib/onda/salidas.py pon a; pactl info | grep 'Default Sink'"); time.sleep(2); m.foto("salidas")
m.abre("onda-ajustes", "sonido"); time.sleep(6); m.foto("sonido"); m.sh("free -m | sed -n 2p; ps -C onda-musica,onda-galeria -o comm,rss,%cpu"); m.sh("journalctl -b --no-pager | grep -iE 'onda-(musica|galeria)|\\.qml:' | tail -12 | cut -c1-220; coredumpctl list --no-pager | tail -4"); m.apaga()
