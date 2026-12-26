"""Al lado de Windows, en el hueco que se le dejo: «Reemplazar una particion» y toca «Espacio libre»."""
from pasos import *
va, fin = cuenta(); d = disco("junto", como_windows); m = Maquina(d, f"{AQUI}/onda.iso", "junto"); al_instalador(m)
m.clic(641, 380); time.sleep(2); m.clic(1198, 584); time.sleep(3); m.foto("en-el-hueco"); usuario_e_instala(m); deja_consola(m)
r = m.sh("mount -t ntfs3 -o ro /dev/nvme0n1p3 /m && echo NTFS-BIEN && cat /m/Users/Tomas/nota.txt; umount /m; mount /dev/nvme0n1p1 /m; find /m -type f | head -20; umount /m"); va("los archivos de Windows siguen", "NTFS-BIEN" in r); va("el arranque de Windows sigue", "bootmgfw" in r.lower()); m.apaga()
m = Maquina(d, None, "junto"); m.n = 30; m.prende()
for i in range(4): time.sleep(2); m.foto(f"enciende-{i}")
m.hasta("systemctl is-active sddm | grep -x active", "pantalla de entrada", 120); time.sleep(15); m.foto("entrada"); r = m.sh("grep -E '^(menuentry|submenu)' /boot/grub/grub.cfg | cut -c1-90; efibootmgr"); n = [x.split("'")[1] if "'" in x else x.split('"')[1] for x in r.splitlines() if re.match(r"(menuentry|submenu) ", x)]; print(n)
va("Windows se ve junto a Onda", "Windows" in n[:3]); va("Windows sale una sola vez", n.count("Windows") == 1); m.apaga(); fin()
