"""Los pasos que comparten las pruebas de instalacion."""
import subprocess, time
from maquina import *


def disco(nombre, listo=None):
    d = f"{AQUI}/{nombre}.qcow2"; subprocess.run(["qemu-img", "create", "-qf", "qcow2", d, "465G"], check=True)
    if listo: listo(d)
    return d


def al_instalador(m):
    m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(20); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
    m.como("cat .config/kxkbrc /home/onda/.config/kxkbrc 2>/dev/null; cat /etc/default/keyboard | grep LAYOUT")
    m.abre("onda-instalar"); m.hasta("pgrep -x calamares", "instalador", 90); time.sleep(12)
    m.tecla("alt", "s"); time.sleep(3); m.tecla("alt", "s"); time.sleep(3); m.foto("teclado"); m.tecla("alt", "s"); time.sleep(6); m.foto("particiones")


def usuario_e_instala(m, clave="onda1234"):
    m.tecla("alt", "s"); time.sleep(4); m.foto("usuario-vacio")
    # el primer campo es el nombre; el usuario y el nombre de la PC se llenan solos
    m.clic(1000, 325); m.escribe("tomas"); m.tecla("tab"); m.tecla("tab"); m.tecla("tab"); m.escribe(clave); m.tecla("tab"); m.escribe(clave); time.sleep(1.5); m.foto("usuario")
    m.tecla("alt", "s"); time.sleep(4); m.foto("resumen"); m.sh("tail -5 /root/.cache/calamares/session.log")
    m.tecla("alt", "i"); time.sleep(3); m.foto("confirma"); m.tecla("alt", "i"); time.sleep(2); m.tecla("ret"); time.sleep(20); m.foto("instalando")
    t = time.time()
    while time.time() - t < 1500:
        r = m.sh("grep -cE 'JobQueue.*finish|all jobs done|JobThread.*done|Terminar|\\[6\\].*finished' /root/.cache/calamares/session.log; tail -1 /root/.cache/calamares/session.log | cut -c1-160; df -h --output=used /tmp/calamares-root* 2>/dev/null | tail -1", 20)
        if not m.sh("mount | grep -c calamares-root", 10, True).startswith("0") : time.sleep(12); continue
        if time.time() - t > 60: break
        time.sleep(8)
    time.sleep(4); m.foto("termino"); m.sh("grep -nE 'ERROR|WARNING|failed|Starting job|\\[1\\]' /root/.cache/calamares/session.log | cut -c1-200 | tail -60", 30)


def deja_consola(m, raiz=None):
    """Para poder mirar por dentro del sistema instalado. Es lo unico que se le toca."""
    m.sh("lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTLABEL; D=$(lsblk -lnpo NAME,FSTYPE | awk '$2==\"ext4\"{print $1; exit}'); mkdir -p /m; mount " + (raiz or "$D") + " /m; ls /m; cat /m/etc/fstab /m/etc/adjtime /m/etc/default/keyboard /m/etc/default/locale /m/etc/hostname; mkdir -p /m/etc/systemd/system/debug-shell.service.d /m/etc/systemd/system/sysinit.target.wants; printf '[Service]\\nTTYPath=/dev/ttyS1\\n' > /m/etc/systemd/system/debug-shell.service.d/p.conf; ln -sf /usr/lib/systemd/system/debug-shell.service /m/etc/systemd/system/sysinit.target.wants/; grep -E 'linux|menuentry ' /m/boot/grub/grub.cfg | cut -c1-230; ls -R /m/boot/efi | head; umount /m; efibootmgr", 60)
