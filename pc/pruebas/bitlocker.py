"""Traer lo de un Windows protegido con BitLocker de verdad (los discos de prueba del proyecto cryptsetup, hechos con Windows). La sesion va sin privilegios, como una instalada."""
import urllib.request, tarfile
from pasos import *
RP = "235818-357951-253979-013365-241120-245575-342914-591910"; URL = "https://raw.githubusercontent.com/mbroz/cryptsetup/main/tests/bitlk-images.tar.xz"
def con_bitlocker(d):
    como_windows(d); f = f"{AQUI}/bitlk.tar.xz"; urllib.request.urlretrieve(URL, f)
    with tarfile.open(f) as t: open(f"{AQUI}/bl.img", "wb").write(t.extractfile("bitlk-images/bitlk-aes-xts-128.img").read())
    # Los discos del proyecto traen la proteccion de verdad y el contenido borrado: adentro se pone un NTFS nuevo
    subprocess.run(f"""set -e; sudo apt-get install -y -qq cryptsetup-bin >/dev/null; sudo modprobe nbd max_part=16; sudo qemu-nbd -c /dev/nbd0 {d}; sleep 1; sudo partprobe /dev/nbd0; sleep 1
sudo dd if={AQUI}/bl.img of=/dev/nbd0p3 bs=4M conv=fsync status=none; echo {RP} | sudo cryptsetup open --type bitlk /dev/nbd0p3 bl; mkdir -p /tmp/w; sudo mkntfs -Q -F -L Windows /dev/mapper/bl >/dev/null; sudo mount -t ntfs-3g /dev/mapper/bl /tmp/w
U=/tmp/w/Users/Tomas; sudo mkdir -p $U/Desktop $U/Documents/Colegio $U/Downloads "$U/OneDrive - Colegio/Imágenes" /tmp/w/Windows/System32; echo 'mi tarea de Windows' | sudo tee $U/Documents/Colegio/tarea.txt; echo foto | sudo tee "$U/OneDrive - Colegio/Imágenes/foto.jpg"; echo bajado | sudo tee $U/Downloads/algo.pdf; sudo touch $U/NTUSER.DAT
sudo umount /tmp/w; sync; echo 3 | sudo tee /proc/sys/vm/drop_caches >/dev/null; sudo mount -t ntfs-3g -o ro /dev/mapper/bl /tmp/w; cat $U/Documents/Colegio/tarea.txt; sudo umount /tmp/w; sudo cryptsetup close bl; sync; sudo qemu-nbd -d /dev/nbd0""", shell=True, check=True)
va, fin = cuenta(); d = disco("bitlocker", con_bitlocker); m = Maquina(d, f"{AQUI}/onda.iso", "bitlocker"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio"); time.sleep(25); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
# Como en una instalada: con clave, y sin los permisos de regalo de la sesion de prueba
m.sh("echo onda:mareazul72 | chpasswd; grep -rl onda /etc/sudoers.d; rm -f /etc/sudoers.d/live /etc/sudoers.d/*onda* ; grep -rlE 'live|sudo|onda' /etc/polkit-1 /usr/share/polkit-1/rules.d /var/lib/polkit-1 2>/dev/null; cat /etc/polkit-1/rules.d/*live* 2>/dev/null; rm -f /etc/polkit-1/rules.d/*live* /usr/share/polkit-1/rules.d/sudo_on_live.rules; systemctl restart polkit; sleep 2")
P = mano(m); W = "python3 -I /usr/lib/onda/windows.py"
N = "/dev/nvme0n1p3"; P(f"{W} discos")
if os.environ.get("ARREGLOS") == "si":
    m.abre("bash", "-c", f"'echo {RP} | {W} abre {N} > /tmp/u.txt 2>&1'"); time.sleep(12); m.foto("antes"); m.sh("cat /tmp/u.txt")
    m.escribe("mareazul72"); m.tecla("ret"); time.sleep(12); m.foto("antes-con-clave"); m.sh("cat /tmp/u.txt; journalctl -b -u udisks2 --no-pager | tail -4 | cut -c1-200; umount /dev/mapper/* 2>/dev/null; for x in $(lsblk -lnpo NAME,TYPE | awk '$2==\"crypt\"{print $1}'); do cryptsetup close $x; done; lsblk -o NAME,FSTYPE,MOUNTPOINT | grep -A2 p3"); m.tecla("esc"); time.sleep(2); al_dia(m); m.sh("systemctl restart polkit; sleep 2")
from nuevo import raton
m.abre("onda-ajustes", "windows"); time.sleep(9); m.foto("pagina")
toca, dice = robot(m, P, "ustes")
t = dice(); va("ve el Windows protegido", "protegido con BitLocker" in t or "Windows" in t); R = "Windows"; print("renglon:", R)
toca(R); time.sleep(5); m.foto("pide-clave-de-onda"); m.escribe("mareazul72"); m.tecla("ret"); time.sleep(6); t = dice(); m.foto("identificador"); va("dice cual clave es", "64311DEA" in m.sh("cat /tmp/sal") or "64311DEA" in t)
m.escribe(RP.replace("013365", "013356")); time.sleep(1); t = dice(); m.foto("mal-copiada"); va("avisa el grupo mal copiado", "Revisa el grupo 4" in t)
m.tecla("ctrl", "a"); m.escribe("235818-357951-253979-013365-241120-245575-342914-591921"); m.tecla("ret"); time.sleep(8); t = dice(); m.foto("otra-clave"); va("una clave que no es: lo dice", "no abre este disco" in t)
m.tecla("ctrl", "a"); m.escribe(RP.replace("-", "")); m.tecla("ret"); time.sleep(12); t = dice(); m.foto("abierto"); va("la buena abre, sin guiones", "Documentos" in t and "Traer" in t)
va("queda solo para leer", " ro," in m.sh("grep /run/media /proc/mounts") or "ro," in m.sh("grep /run/media /proc/mounts"))
toca(next((x.strip() for x in t.split("|") if x.strip().startswith("Traer ") and "Windows" not in x), "Traer 1 MB")); time.sleep(12); m.foto("traido"); H = m.sh("find /home/onda -name tarea.txt -o -name foto.jpg -o -name algo.pdf; cat /home/onda/Documentos/Colegio/tarea.txt")
va("trae los documentos", "mi tarea de Windows" in H); va("trae lo que OneDrive se llevó", "foto.jpg" in H); va("trae las descargas", "algo.pdf" in H)
P("lsblk -o NAME,TYPE,FSTYPE,LABEL,MOUNTPOINT,PARTTYPENAME; python3 -I /usr/lib/onda/archivos.py lugares"); L = m.sh("runuser -u onda -- python3 -I /usr/lib/onda/archivos.py lugares"); va("en Archivos sale una sola vez", L.count('"nombre": "Windows"') == 1); m.abre("onda-archivos"); time.sleep(7); m.foto("archivos"); m.sh("pkill onda-archivos; pkill onda-ajustes"); time.sleep(2)
m.abre("onda-ajustes", "windows"); time.sleep(9); t = dice(); toca("Windows"); time.sleep(8); t = dice(); m.foto("otra-vez"); va("si ya esta abierto no pide la clave", "Qué traer" in t or "Documentos" in t and "Traer" in t)
m.sh("umount /run/media/onda/Windows; pkill onda-ajustes"); time.sleep(1); m.abre("onda-ajustes", "windows"); time.sleep(9); toca("Windows"); time.sleep(5); m.foto("sin-montar"); m.escribe("mareazul72"); m.tecla("ret"); time.sleep(8); t = dice(); va("abierto y sin montar tambien entra", "Documentos" in t and "Traer" in t); print(m.sh("journalctl -b --no-pager | grep -iE 'windows_raiz|windows.py' | grep -c 591910")); m.sh("python3 -I /usr/lib/onda/windows_raiz.py cierra /dev/nvme0n1p3; lsblk -o NAME,FSTYPE,MOUNTPOINT | grep -A1 p3; ls /run/media/onda"); m.apaga(True); fin()
