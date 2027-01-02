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
va, fin = cuenta(); d = disco("bitlocker", con_bitlocker); m = Maquina(d, f"{AQUI}/onda.iso", "bitlocker"); al_instalador(m, True)
# Como en una instalada: con clave, y sin los permisos de regalo de la sesion de prueba
m.sh("echo onda:mareazul72 | chpasswd; grep -rl onda /etc/sudoers.d; rm -f /etc/sudoers.d/live /etc/sudoers.d/*onda* ; grep -rlE 'live|sudo|onda' /etc/polkit-1 /usr/share/polkit-1/rules.d /var/lib/polkit-1 2>/dev/null; cat /etc/polkit-1/rules.d/*live* 2>/dev/null; rm -f /etc/polkit-1/rules.d/*live*; systemctl restart polkit; sleep 2")
P = mano(m); W = "python3 -I /usr/lib/onda/windows.py"
N = "/dev/nvme0n1p3"; P(f"{W} discos")
m.abre("bash", "-c", f"'echo {RP} | udisksctl unlock -b {N} --key-file /dev/stdin --read-only >/tmp/u.txt 2>&1; echo codigo $? >> /tmp/u.txt'"); time.sleep(12); m.foto("antes"); m.sh("cat /tmp/u.txt; journalctl -b -u udisks2 -u polkit --no-pager | tail -8")
m.escribe("mareazul72"); m.tecla("ret"); time.sleep(10); m.foto("antes-con-clave"); m.sh("cat /tmp/u.txt; lsblk -o NAME,FSTYPE,MOUNTPOINT; journalctl -b -u udisks2 --no-pager | tail -5"); m.tecla("esc")
m.sh(f"echo {RP} | cryptsetup open --type bitlk --readonly {N} zz; echo codigo $?; cryptsetup bitlkDump {N}; mkdir -p /m; mount -t ntfs3 -o ro /dev/mapper/zz /m && find /m/Users | head; umount /m; cryptsetup close zz")
m.apaga(True); fin()
