"""Los pasos que comparten las pruebas de instalacion."""
import subprocess, time
from maquina import *


def disco(nombre, listo=None):
    d = f"{AQUI}/{nombre}.qcow2"; subprocess.run(["qemu-img", "create", "-qf", "qcow2", d, "465G"], check=True)
    if listo: listo(d)
    return d


def al_instalador(m, prende=True):
    if prende: m.prende(vivo=True)
    m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(20); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
    m.como("cat .config/kxkbrc /home/onda/.config/kxkbrc 2>/dev/null; cat /etc/default/keyboard | grep LAYOUT")
    m.abre("onda-instalar"); m.hasta("pgrep -x calamares", "instalador", 90); time.sleep(12)
    m.tecla("alt", "s"); time.sleep(3); m.tecla("alt", "s"); time.sleep(3); m.foto("teclado"); m.tecla("alt", "s"); time.sleep(6); m.foto("particiones")


def usuario_e_instala(m, clave="mareazul72"):
    m.tecla("alt", "s"); time.sleep(4); m.foto("usuario-vacio")
    # el primer campo es el nombre; el usuario y el nombre de la PC se llenan solos
    m.clic(1000, 325); m.escribe("tomas"); m.tecla("tab"); m.tecla("tab"); m.tecla("tab"); m.escribe(clave); m.tecla("tab"); m.escribe(clave); time.sleep(1.5); m.foto("usuario")
    m.tecla("alt", "s"); time.sleep(4); m.foto("resumen"); m.sh("tail -5 /root/.cache/calamares/session.log")
    m.tecla("alt", "i"); time.sleep(3); m.foto("confirma"); m.tecla("alt", "i"); time.sleep(2); m.tecla("ret"); time.sleep(20); m.foto("instalando")
    if not m.sh("mount | grep calamares-root | head -1", 15): raise SystemExit("no empezo a instalar")
    t = time.time(); k = 0
    while time.time() - t < 1500 and m.sh("mount | grep -c calamares-root", 15, True) != "0":
        time.sleep(10); k += 1
        if k % 6 == 0: m.foto(f"va-{k // 6}")
    print(f"tardo {time.time() - t:.0f} s")
    time.sleep(4); m.foto("termino"); m.sh("grep -nE 'ERROR|WARNING|failed' /root/.cache/calamares/session.log | grep -v libpwquality | cut -c1-200 | tail -25", 30)


def deja_consola(m, raiz=None):
    """Para poder mirar por dentro del sistema instalado. Es lo unico que se le toca."""
    m.sh("lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTLABEL; D=$(lsblk -lnpo NAME,FSTYPE | awk '$2==\"ext4\"{print $1; exit}'); mkdir -p /m; mount " + (raiz or "$D") + " /m; ls /m; cat /m/etc/fstab /m/etc/adjtime /m/etc/default/keyboard /m/etc/default/locale /m/etc/hostname; mkdir -p /m/etc/systemd/system/debug-shell.service.d /m/etc/systemd/system/sysinit.target.wants; printf '[Service]\\nTTYPath=/dev/ttyS1\\n' > /m/etc/systemd/system/debug-shell.service.d/p.conf; ln -sf /usr/lib/systemd/system/debug-shell.service /m/etc/systemd/system/sysinit.target.wants/; grep -E 'linux|menuentry ' /m/boot/grub/grub.cfg | cut -c1-230; ls -R /m/boot/efi | head; umount /m; efibootmgr", 60)


def como_windows(d):
    """Reparte el disco como una portatil con Windows ya achicado: EFI, reservada, C:, hueco libre y recuperacion."""
    subprocess.run(f"""set -e; sudo modprobe nbd max_part=16; sudo qemu-nbd -c /dev/nbd0 {d}; sleep 1
sudo sgdisk -n1:2048:+260M -t1:ef00 -c1:'EFI system partition' -n2:0:+16M -t2:0c01 -c2:'Microsoft reserved partition' -n3:0:+120G -t3:0700 -c3:'Basic data partition' -n4:-1G:0 -t4:2700 -c4:Recuperacion /dev/nbd0
sudo partprobe /dev/nbd0; sleep 1; sudo mkfs.vfat -F32 -n SYSTEM /dev/nbd0p1; sudo mkntfs -Q -L Windows /dev/nbd0p3; sudo mkntfs -Q -L WinRE /dev/nbd0p4
mkdir -p /tmp/w; sudo mount /dev/nbd0p1 /tmp/w; sudo mkdir -p /tmp/w/EFI/Microsoft/Boot /tmp/w/EFI/Boot; echo windows | sudo tee /tmp/w/EFI/Microsoft/Boot/bootmgfw.efi /tmp/w/EFI/Microsoft/Boot/BCD /tmp/w/EFI/Boot/bootx64.efi >/dev/null; sudo umount /tmp/w
sudo mount -t ntfs-3g /dev/nbd0p3 /tmp/w; sudo mkdir -p /tmp/w/Windows/System32 /tmp/w/Users/Tomas; echo 'mi archivo' | sudo tee /tmp/w/Users/Tomas/nota.txt; sudo touch /tmp/w/Windows/System32/winload.efi; sudo umount /tmp/w; sync; sudo qemu-nbd -d /dev/nbd0""", shell=True, check=True)
