"""Sin USB: el disco que dejo «Preparar Onda» en un Windows de verdad. Arranca con su entrada, una sola vez y con el Arranque seguro prendido; instala en el hueco y vuelve a prender."""
import json, sys
from pasos import *
D = f"{AQUI}/sinusb.qcow2"; B = "/dev/nbd0"
subprocess.run(f"""set -e; sudo modprobe nbd max_part=16; sudo qemu-nbd -c {B} {D}; sleep 2; sudo partprobe {B}; sleep 1; sudo sgdisk -p {B}; lsblk -o NAME,SIZE,FSTYPE,LABEL {B}
mkdir -p /tmp/w; sudo mount /dev/disk/by-label/ONDA-ARR /tmp/w; find /tmp/w | head -40; sudo sed -i 's/onda.disco=1/onda.disco=1 systemd.debug_shell=ttyS1/' /tmp/w/boot/grub/grub.cfg; grep -m1 'boot=live' /tmp/w/boot/grub/grub.cfg; sudo umount /tmp/w; sync; sudo qemu-nbd -d {B}""", shell=True, check=True)
m = Maquina(D, None, "sinusb", seguro=True)
# La placa recibe exactamente lo que calculo el programa de Windows
G = "8be4df61-93ca-11d2-aa0d-00e098032b8c"; v = lambda n, h: {"name": n, "guid": G, "attr": 7, "data": h}
json.dump({"version": 2, "variables": [v("Boot0009", open(f"{AQUI}/entrada.bin", "rb").read().hex()), v("BootNext", "0900"), v("BootOrder", "0900")]}, open("/tmp/v.json", "w"))
subprocess.run(["virt-fw-vars", "--input", m.vars, "--output", m.vars + "2", "--set-json", "/tmp/v.json"], check=True); os.replace(m.vars + "2", m.vars)
m.prende()
for i in range(4): time.sleep(3); m.foto(f"enciende-{i}")
m.hasta("pgrep -x plasmashell", "escritorio", 420); m.sh("cat /proc/cmdline; findmnt -no SOURCE,FSTYPE,OPTIONS /run/live/medium; lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTTYPENAME,MOUNTPOINTS; efibootmgr; mokutil --sb-state")
if "BootCurrent: 0009" not in m.sh("efibootmgr", calla=True): subprocess.run(["bash", "-c", f"tr -d '\\r' < {AQUI}/sinusb-serie.log | grep -a BdsDxe"]); raise SystemExit("la placa no uso nuestra entrada")
if "exfat" not in m.sh("findmnt -no FSTYPE /run/live/medium", calla=True): raise SystemExit("no arranco desde el disco")
if "BootNext" in m.sh("efibootmgr", calla=True): raise SystemExit("la entrada no fue de una sola vez")
al_instalador(m, prende=False); m.sh("grep -iE 'erase|mounted|Removing|resizable|replaceable' /root/.cache/calamares/session.log | tail -20")
m.clic(641, 380); time.sleep(2); m.clic(1336, 496); time.sleep(3); m.foto("en-el-hueco")
if "solo-mira" in sys.argv: m.apaga(); raise SystemExit
usuario_e_instala(m); deja_consola(m, "$(lsblk -lnpo NAME,FSTYPE | awk '$2==\"ext4\"{print $1; exit}')")
m.sh("mount -t ntfs3 -o ro /dev/disk/by-label/Windows /m && cat /m/Users/Tomas/nota.txt; umount /m; lsblk -o NAME,SIZE,FSTYPE,LABEL"); m.apaga()
m = Maquina(D, None, "sinusb", seguro=True); m.n = 30; m.prende()
for i in range(4): time.sleep(2); m.foto(f"instalada-{i}")
m.hasta("systemctl is-active sddm | grep -x active", "pantalla de entrada", 180); time.sleep(15); m.foto("entrada"); m.sh("cat /proc/cmdline; findmnt -no SOURCE,FSTYPE /; grep -iE 'menuentry' /boot/grub/grub.cfg | cut -c1-120; efibootmgr; mokutil --sb-state")
if "onda.disco" in m.sh("cat /proc/cmdline", calla=True): raise SystemExit("prendio la copia y no la instalada")
m.apaga(); print("BIEN: sin USB, de punta a punta")
