"""Al lado de Windows, en el hueco que se le dejo: «Reemplazar una particion» y toca «Espacio libre»."""
from pasos import *
d = disco("junto", como_windows); m = Maquina(d, f"{AQUI}/onda.iso", "junto"); al_instalador(m)
m.clic(641, 380); time.sleep(2); m.clic(1198, 584); time.sleep(3); m.foto("en-el-hueco"); usuario_e_instala(m); deja_consola(m)
m.sh("mount -t ntfs3 -o ro /dev/nvme0n1p3 /m && cat /m/Users/Tomas/nota.txt; umount /m; mount /dev/nvme0n1p1 /m; find /m -type f | head -20; umount /m"); m.apaga()
m = Maquina(d, None, "junto"); m.n = 30; m.prende()
for i in range(4): time.sleep(2); m.foto(f"enciende-{i}")
m.hasta("systemctl is-active sddm | grep -x active", "pantalla de entrada", 120); time.sleep(15); m.foto("entrada"); m.sh("grep -iE 'menuentry' /boot/grub/grub.cfg | cut -c1-120; efibootmgr")
m.apaga()
