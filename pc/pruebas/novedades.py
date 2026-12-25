"""Lo nuevo de la 0.12 en la ISO armada: comandos, Archivos, media pantalla, sonido, Centro de tu PC, Tareas y la cuenta."""
from pasos import *
import base64
m = Maquina(disco("novedades"), f"{AQUI}/onda.iso", "novedades"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(35); m.sh("pkill onda-bienvenida")
def V(o): return m.abre("bash", "-c", f"'echo {base64.b64encode(o.encode()).decode()} | base64 -d | bash'")
# Con la sesion completa (el servicio de sonido la necesita): lo escrito queda en un archivo.
def P(o, espera=60):
    m.sh("rm -f /tmp/sal /tmp/fin; true"); V(f"export NO_COLOR=1; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin"); m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal", espera + 15)
P('cd; mkdir -p Descargas Documentos/Tareas "Imágenes/Viajes"; for i in 1 2 10; do echo hola > "Documentos/tarea $i.txt"; done; python3 -c "from PIL import Image; [Image.new(\'RGB\',(1600,1100),(40*i%255,90,200-20*i)).save(f\'/tmp/f{i}.jpg\') for i in range(8)]"; mv /tmp/f*.jpg Imágenes/; (cd Imágenes; bsdtar -a -cf ../Descargas/Fotos.zip f1.jpg f2.jpg); ls -R | head -30')
P("xdg-mime query default inode/directory; xdg-open ~/Imágenes; sleep 9; onda archivos deshace; qdbus6 org.freedesktop.FileManager1 /org/freedesktop/FileManager1 org.freedesktop.FileManager1.ShowItems file:///etc/hostname x"); time.sleep(4); m.foto("ver-en-carpeta")
P("onda archivos ~/Descargas; sleep 4"); m.foto("archivos")
P("onda archivos espacio; sleep 6"); m.foto("espacio")
P("onda animaciones; onda animaciones ligeras; onda animaciones completas; onda escritorio pon clima mediano; onda escritorio; onda tareas; onda sonido cine; onda sonido; systemctl --user is-active onda-sonido; wpctl status | grep -iE 'onda|sonido'; onda sonido normal; systemctl --user is-active onda-sonido; onda luces; onda ayuda | head -5", 90)
P('python3 /usr/lib/onda/sonido.py pon \'{"si": true, "ruido": true}\'; pactl get-default-source; systemctl --user --no-pager status onda-sonido | head -8; python3 /usr/lib/onda/sonido.py pon \'{"si": false, "ruido": false}\'; pactl get-default-source')
V("onda-galeria"); time.sleep(8); P("onda divide archivos con galeria; sleep 4"); m.foto("lado-a-lado"); P("onda repisa ~/Imágenes/f1.jpg ~/Imágenes/f2.jpg; sleep 2"); m.foto("repisa"); m.tecla("meta_l", "left"); time.sleep(3); m.foto("media")
m.sh("pkill onda-galeria"); V("onda-centro"); time.sleep(9); m.foto("centro"); V("onda-centro ventiladores"); time.sleep(4); m.foto("ventiladores"); V("onda-centro sonido"); time.sleep(4); m.foto("sonido"); P("pkexec /usr/lib/onda/notebook.py aplica; echo permiso $?; pkill onda-centro"); V("onda-tareas"); time.sleep(10); m.foto("tareas")
m.sh("pkill onda-tareas"); V("onda-ajustes frecuencia"); time.sleep(8); m.foto("cuenta"); P('onda esparki "divide la pantalla"; onda esparki "qué está gastando más"; onda esparki "pon el sonido para música"; onda sonido normal', 60)
m.sh("journalctl -b --no-pager | grep -E '\\.qml:|onda-[a-z]+\\[' | tail -15 | cut -c1-220; systemctl --failed --no-pager | head -5; coredumpctl list --no-pager | tail -4; free -m | sed -n 2p"); m.apaga()
