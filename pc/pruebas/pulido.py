"""Como se ve todo despues de pulir: lectura sobre el vidrio con dos fondos, Ajustes agrupado, la fecha una vez y los iconos de la barra al pasar a claro."""
import glob
from pasos import *
m = Maquina(disco("pulido"), f"{AQUI}/onda.iso", "pulido"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(45); m.sh("pkill onda-bienvenida")
if os.environ.get("ARREGLOS") == "si":
    R = os.path.join(AQUI, "../config/includes.chroot_after_packages") if os.path.isdir(os.path.join(AQUI, "../config")) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages")
    m.trae("usr/lib/onda/aspecto.py", *[os.path.relpath(x, R) for x in glob.glob(R + "/usr/share/plasma/plasmoids/org.onda.*/contents/ui/*.qml")])
    m.trae("usr/share/icons/Onda/scalable/apps/mic-on.svg", "usr/share/icons/Onda/scalable/apps/mic-ready.svg"); m.sh("python3 -I /usr/lib/onda/colores_claro.py /usr/share/plasma/plasmoids/org.onda.*; rm -f /usr/share/icons/Onda*/icon-theme.cache; true")
    m.sh("cd /tmp; for p in onda-isla onda-ajustes; do F=$(curl -s http://10.0.2.2:8124/ | grep -o \"${p}_[0-9.]*_amd64.deb\" | head -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -1; done; pkill -x onda-isla; pkill -x plasmashell; sleep 2", 120); m.abre("onda-isla"); m.abre("plasmashell"); time.sleep(25)
m.foto("escritorio")
def pags(d, l):
    for p in l: m.abre("onda-ajustes", p); time.sleep(5); m.foto(f"{d}-{p or 'inicio'}")
pags("tarde", ("", "apariencia", "temas", "isla", "dock"))
m.sh("pkill onda-ajustes; true"); m.abre("onda-notas"); time.sleep(6); m.foto("tarde-notas"); m.sh("pkill onda-notas; true")
m.abre("bash", "-c", "'busctl --user call org.onda.Isla /org/onda/Isla org.onda.Isla Barra'"); time.sleep(4); m.foto("barra-de-juego"); m.tecla("esc"); time.sleep(2)
m.abre("plasma-apply-wallpaperimage", "/usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg"); time.sleep(6); pags("lago", ("", "temas", "modos"))
m.abre("python3", "-I", "/usr/lib/onda/aspecto.py", "claro"); time.sleep(14); pags("claro", ("apariencia", "temas")); m.sh("cat ~onda/.config/Kvantum/kvantum.kvconfig /home/*/.config/Kvantum/kvantum.kvconfig")
m.abre("python3", "-I", "/usr/lib/onda/aspecto.py", "oscuro"); time.sleep(12); m.foto("oscuro-otra-vez")
m.sh("journalctl -b --no-pager | grep -iE '\\.qml:' | grep -v kde | tail -14 | cut -c1-240"); m.apaga()
