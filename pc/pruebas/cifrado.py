"""Borrar todo con el disco cifrado: que pida la clave y encienda."""
from pasos import *
d = disco("cifrado"); m = Maquina(d, f"{AQUI}/onda.iso", "cifrado"); al_instalador(m)
m.clic(641, 325); time.sleep(3); m.clic(641, 568); time.sleep(2); m.foto("cifrar"); m.tecla("tab"); m.escribe("mareazul72"); m.tecla("tab"); m.escribe("mareazul72"); time.sleep(2); m.foto("con-clave")
usuario_e_instala(m)
m.sh("lsblk -o NAME,SIZE,FSTYPE; P=$(lsblk -lnpo NAME,FSTYPE | awk '$2==\"crypto_LUKS\"{print $1; exit}'); printf mareazul72 | cryptsetup open $P r -; cryptsetup luksDump $P | grep -E 'Version|PBKDF|Key Slot|Iter' | head; mkdir -p /m; mount /dev/mapper/r /m; cat /m/etc/crypttab /m/etc/fstab | grep -v '^#'; grep -rn CRYPTODISK /m/etc/default/grub* ; mkdir -p /m/etc/systemd/system/debug-shell.service.d /m/etc/systemd/system/sysinit.target.wants; printf '[Service]\\nTTYPath=/dev/ttyS1\\n' > /m/etc/systemd/system/debug-shell.service.d/p.conf; ln -sf /usr/lib/systemd/system/debug-shell.service /m/etc/systemd/system/sysinit.target.wants/; umount /m; cryptsetup close r", 60)
m.apaga(); m = Maquina(d, None, "cifrado"); m.n = 30; m.prende(); time.sleep(6); m.foto("pide-clave-1"); m.escribe("mareazul72"); m.tecla("ret")
for i in range(8): time.sleep(5); m.foto(f"sigue-{i}")
m.escribe("mareazul72"); m.tecla("ret"); m.hasta("systemctl is-active sddm | grep -x active", "entrada", 120); time.sleep(15); m.foto("entrada"); m.sh("lsblk; cat /proc/cmdline; ls -l /boot/grub/onda.env; grep -c onda.env /boot/grub/grub.cfg"); m.apaga()
