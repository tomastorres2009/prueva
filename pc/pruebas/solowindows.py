"""«Quedarme solo con Onda»: se instala al lado de Windows, prende tres veces, borra Windows y la mudanza pasa las carpetas."""
import json
from pasos import *
d = disco("solo", como_windows); m = Maquina(d, f"{AQUI}/onda.iso", "solo"); al_instalador(m)
m.clic(641, 380); time.sleep(2); m.clic(1198, 584); time.sleep(3); m.foto("en-el-hueco"); usuario_e_instala(m); deja_consola(m); m.apaga()
m = Maquina(d, None, "solo"); m.n = 30
def prende(dice):
    m.prende(); time.sleep(40); m.hasta("systemctl is-active sddm | grep -x active", dice, 400); time.sleep(6)
for i in range(3):
    prende(f"vez {i + 1}")
    if i == 0: m.sh("head -c 300000000 /dev/urandom > /home/tomas/foto.bin; chown 1000:1000 /home/tomas/foto.bin; sha256sum /home/tomas/foto.bin > /root/suma; ln -s foto.bin /home/tomas/enlace; sync")
    if i < 2: m.apaga()
m.trae("usr/lib/onda/solo.py", "usr/lib/systemd/system/onda-mudanza.service"); m.sh("systemctl daemon-reload; chmod 755 /usr/lib/onda/solo.py; lsblk -o NAME,SIZE,FSTYPE,LABEL; /usr/lib/onda/solo.py mira")
r = json.loads(m.sh("/usr/lib/onda/solo.py mira", calla=True).strip().splitlines()[-1]); n = ",".join(str(x["n"]) for x in r["l"] if x["marca"]); print("borra", n, r["encendidas"])
m.sh(f"/usr/lib/onda/solo.py hazlo BORRAR {n}; lsblk -o NAME,SIZE,FSTYPE,LABEL; df -h /; efibootmgr; ls /boot/efi/EFI /boot/efi/EFI/*", 300); m.apaga()
prende("despues de borrar"); m.foto("sin-windows"); m.sh("journalctl -b -u onda-mudanza --no-pager | tail; cat /etc/fstab; findmnt /home; df -h / /home; cd /; sha256sum -c /root/suma; ls -la /home/tomas | head; ls -d /home-antes")
if "onda-datos" not in m.sh("findmnt -no LABEL /home", calla=True) or "OK" not in m.sh("sha256sum -c /root/suma", calla=True): raise SystemExit("la mudanza no quedo bien")
m.apaga(); prende("otra vez"); m.sh("ls -d /home-antes; findmnt /home; systemctl --failed --no-pager; sha256sum -c /root/suma")
if "/home-antes" in m.sh("ls -d /home-antes 2>/dev/null; true", calla=True): raise SystemExit("quedo la carpeta vieja")
m.apaga(); print("BIEN: solo Onda")
