"""La app Herramientas entera (con una USB de verdad que se borra y se graba), los emojis, Archivos y la revision del primer encendido."""
import base64, glob
from pasos import *
m = Maquina(disco("utiles"), f"{AQUI}/onda.iso", "utiles"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(60); m.foto("al-encender"); m.sh("pkill onda-bienvenida")
def P(o, espera=60, calla=False):
    """Como la persona, en su sesion y con salida a un archivo."""
    b = base64.b64encode(f"export NO_COLOR=1 LANG=es_CO.UTF-8; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin".encode()).decode(); m.sh("rm -f /tmp/sal /tmp/fin; true", calla=True); m.abre("bash", "-c", f"'echo {b} | base64 -d | bash'"); print("#", o[:150], flush=True)
    return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal | cut -c1-300 | tail -40", espera + 20)
malos = []
def va(dice, ok): print(("BIEN  " if ok else "MAL  ") + dice, flush=True); ok or malos.append(dice)
if os.environ.get("ARREGLOS") == "si":
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages"); subprocess.run(["tar", "-C", R, "--exclude=zz.tgz", "--exclude=./etc/calamares", "--exclude=./usr/share/wallpapers", "-czf", f"{AQUI}/zz.tgz", "."], check=True); os.replace(f"{AQUI}/zz.tgz", R + "/zz.tgz") if os.stat(AQUI).st_dev == os.stat(R).st_dev else subprocess.run(["mv", f"{AQUI}/zz.tgz", R + "/zz.tgz"], check=True); m.trae("zz.tgz")
    m.sh("tar -C / -xzf /zz.tgz --no-same-owner; python3 -I /usr/lib/onda/colores_claro.py /usr/share/plasma/plasmoids/org.onda.*; systemctl daemon-reload", 90)
    m.sh("cd /tmp; for p in onda-isla onda-ajustes; do F=$(curl -s http://10.0.2.2:8124/ | grep -o \"${p}_[0-9.]*_amd64.deb\" | head -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -1; done; apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq samba samba-common-bin wsdd2 fonts-crosextra-carlito fonts-crosextra-caladea 2>&1 | tail -2; systemctl disable --now smbd nmbd wsdd2 2>&1 | tail -1; pkill -x onda-isla", 400); m.abre("onda-isla")
m.sh("printf 'polkit.addRule(function(a, s) { if (a.id == \"org.onda.raiz\") return polkit.Result.YES; });' > /etc/polkit-1/rules.d/01-prueba.rules; echo test > /etc/sane.d/dll.d/prueba.conf; fc-match Calibri; fc-match Cambria; systemctl is-active smbd wsdd2; ss -ltn | grep 445"); time.sleep(3)
va("Word: Calibri y Cambria", "Carlito" in m.sh("fc-match Calibri", calla=True) and "Caladea" in m.sh("fc-match Cambria", calla=True)); va("la red de carpetas viene apagada", "445" not in m.sh("ss -ltn", calla=True))
# --- primer encendido: se daña a proposito y se vuelve a revisar
print("== PRIMER ENCENDIDO", flush=True); m.sh("cat /var/lib/onda/primera.json; echo; cat /home/onda/.config/onda/primera; journalctl -b -u onda-primera --no-pager | tail -5")
P("pactl set-sink-volume @DEFAULT_SINK@ 0%; pactl set-sink-mute @DEFAULT_SINK@ 1; rm -f ~/.config/onda/primera; pkill -x onda-isla; echo ya")
m.sh("systemctl stop cups.socket cups.service; systemctl mask cups.socket; systemctl stop power-profiles-daemon udisks2; rm -f /var/lib/onda/primera.json; python3 -I /usr/lib/onda/primera.py raiz; cat /var/lib/onda/primera.json; systemctl is-active cups.socket udisks2", 200)
r = P("python3 -I /usr/lib/onda/primera.py sesion", 120); time.sleep(1); m.foto("todo-funciona"); va("el primer encendido arregla el sonido y la isla", "el sonido" in r and "la isla" in r); va("y los servicios", "active\nactive" in m.sh("systemctl is-active cups.socket udisks2", calla=True)); P("pactl get-sink-mute @DEFAULT_SINK@; pactl get-sink-volume @DEFAULT_SINK@")
# --- arreglar
print("== ARREGLAR", flush=True)
for q in ("internet", "sonido", "bluetooth", "impresora", "programas"): r = P(f"onda arregla {q}", 120); va("arregla " + q, "✗" not in r and len(r) > 10)
P("nmcli networking off; sleep 2; onda arregla internet", 120); va("internet vuelve sola", "Encendí la red" in m.sh("cat /tmp/sal", calla=True) and "Tienes internet" in m.sh("cat /tmp/sal", calla=True))
P("pactl set-sink-mute @DEFAULT_SINK@ 1; onda arregla sonido", 60); va("quita el silencio", "Quité el silencio" in m.sh("cat /tmp/sal", calla=True))
P("onda dns familia; nmcli dev show | grep DNS; onda dns auto; nmcli dev show | grep DNS", 60); va("dns", "1.1.1.3" in m.sh("cat /tmp/sal", calla=True))
m.abre("onda-herramientas"); time.sleep(6); m.foto("arreglar"); m.abre("onda-herramientas", "arregla:internet"); time.sleep(14); m.foto("arreglar-internet")
# --- USB
print("== USB", flush=True); subprocess.run(["qemu-img", "create", "-qf", "raw", f"{AQUI}/usb.img", "2G"], check=True)
print(m.qmp("blockdev-add", **{"driver": "raw", "node-name": "pen", "file": {"driver": "file", "filename": f"{AQUI}/usb.img"}})); print(m.qmp("device_add", driver="usb-storage", drive="pen", id="pen1", removable=True, serial="PEN1")); time.sleep(6)
P("onda usb; onda --json usb"); m.abre("onda-herramientas", "usb"); time.sleep(5); m.foto("usb")
P("onda --si usb formatea 1 todo 'Fotos de Tomás'; lsblk -o NAME,FSTYPE,LABEL,MOUNTPOINT", 120); va("formatea exFAT", "exfat" in (z := m.sh("cat /tmp/sal", calla=True)) and "Fotos de Tom" in z); m.foto("usb-formateada")
P("onda --si usb formatea 1 linux Datos; lsblk -o NAME,FSTYPE,LABEL,MOUNTPOINT; D=$(lsblk -no MOUNTPOINT /dev/disk/by-label/Datos); echo hola > \"$D/a.txt\" && cat \"$D/a.txt\"", 120); va("formatea ext4 y se puede escribir", "hola" in m.sh("cat /tmp/sal", calla=True))
P("onda --si usb formatea 1 fat 'Música'; lsblk -o NAME,FSTYPE,LABEL", 120); va("formatea FAT", "vfat" in m.sh("cat /tmp/sal", calla=True))
m.sh("cd /tmp; mkdir -p i/a; echo contenido > i/a/leeme.txt; dd if=/dev/urandom of=i/grande bs=1M count=120 status=none; which xorriso genisoimage; xorriso -as mkisofs -o /tmp/prueba.iso -V DISCO -isohybrid-mbr /usr/lib/ISOLINUX/isohdpfx.bin i 2>&1 | tail -1 || true; [ -s /tmp/prueba.iso ] || genisoimage -quiet -r -V DISCO -o /tmp/prueba.iso i; ls -la /tmp/prueba.iso; printf '\\x55\\xaa' | dd of=/tmp/prueba.iso bs=1 seek=510 conv=notrunc status=none; chmod 644 /tmp/prueba.iso", 90)
P("onda usb abre /tmp/prueba.iso", 60); va("abre una imagen como disco", "Abierta" in m.sh("cat /tmp/sal", calla=True)); m.abre("onda-archivos", "/tmp"); time.sleep(6); m.foto("archivos-con-disco")
m.abre("onda-herramientas", "usb:/tmp/prueba.iso"); time.sleep(4); m.foto("usb-grabar"); P("onda --si usb graba 1 /tmp/prueba.iso", 240); m.sh("sync"); n = int(m.sh("stat -c %s /tmp/prueba.iso", calla=True) or 0); h = m.sh("sha256sum /tmp/prueba.iso | cut -c1-64", calla=True)
import hashlib
with open(f"{AQUI}/usb.img", "rb") as f: va("la USB quedó igual a la imagen", n > 1000 and hashlib.sha256(f.read(n)).hexdigest() == h)
P("onda usb formatea 1 todo X </dev/null; onda --si usb formatea 9 todo X"); va("sin confirmar no borra", "confirmar" in m.sh("cat /tmp/sal", calla=True) or "No hay" in m.sh("cat /tmp/sal", calla=True))
# --- escaner de mentira (el de prueba que trae SANE)
print("== ESCANER", flush=True); P("scanimage -L; python3 -I /usr/lib/onda/herramientas.py escaner", 90); P("onda escanea; ls -la ~/Documentos; file ~/Documentos/*.pdf", 120); va("escanea a PDF", "Escaneo" in m.sh("cat /tmp/sal", calla=True)); m.abre("onda-herramientas", "escaner"); time.sleep(12); m.foto("escaner")
# --- carpetas en la red
print("== RED", flush=True); P("mkdir -p ~/Compartida; echo hola > ~/Compartida/uno.txt; printf 'clavedered1' | onda red comparte ~/Compartida; onda red; smbclient -N -L //127.0.0.1 2>&1 | tail -5; smbclient //127.0.0.1/Compartida -U onda%clavedered1 -c 'ls; put /etc/hostname dos.txt; ls' 2>&1 | tail; smbclient //127.0.0.1/Compartida -U onda%mala -c ls 2>&1 | tail -2; ls -la ~/Compartida", 120)
z = m.sh("cat /tmp/sal", calla=True); va("comparte con clave", "uno.txt" in z and "dos.txt" in z and "LOGON_FAILURE" in z); m.sh("ufw status | grep -E '445|3702'; cat /etc/samba/onda.conf; journalctl -b --no-pager | grep -iE 'smbd|wsdd2' | tail -5 | cut -c1-200"); m.abre("onda-herramientas", "red"); time.sleep(5); m.foto("red")
P("printf 'x1234567' | onda red comparte /etc; onda red comparte ~/.ssh </dev/null; onda red quita Compartida; systemctl is-active smbd"); z = m.sh("cat /tmp/sal", calla=True); va("no comparte lo que no es tuyo, y se apaga sola", "Solo se comparten" in z and "inactive" in z); m.sh("ufw status | grep -c 445")
# --- luego, despierta, color
print("== LUEGO", flush=True); P("onda luego apaga 45; onda despierta 60; sleep 2; busctl --user call org.freedesktop.PowerManagement /org/freedesktop/PowerManagement/Inhibit org.freedesktop.PowerManagement.Inhibit HasInhibit; onda luego; onda luego nada; onda luego; onda despierta no", 60); z = m.sh("cat /tmp/sal", calla=True); va("apagar luego", "45 min" in z and "No hay nada programado" in z); m.abre("onda-herramientas", "luego"); time.sleep(4); m.foto("luego")
m.sh("sed -i 's/float(minutos) \\* 60/float(minutos) * 3/' /usr/lib/onda/herramientas.py"); P("onda luego suspende 24; sleep 4", 30); m.foto("aviso-de-apagado"); P("onda luego nada")
m.abre("onda-herramientas", "color"); time.sleep(5); m.foto("color"); m.clic(300, 900); m.abre("/usr/bin/onda", "color"); time.sleep(3); m.clic(200, 500); time.sleep(3); m.foto("color-sacado"); P("wl-paste; echo; cat ~/.config/onda/colores.json"); va("saca un color", "#" in m.sh("cat ~onda/.config/onda/colores.json", calla=True)); m.sh("pkill -x onda-herramientas")
# --- emojis y atajos
print("== EMOJIS", flush=True); m.tecla("meta_l", "dot"); time.sleep(6); m.foto("emojis"); m.escribe("corazon"); time.sleep(2); m.foto("emojis-buscar"); m.tecla("ret"); time.sleep(1); m.foto("emojis-elegido"); P("wl-paste"); va("Windows + punto", m.sh("pgrep -x onda-portapapeles", calla=True) != ""); m.tecla("esc"); time.sleep(2); m.abre("onda-portapapeles", "simbolos"); time.sleep(4); m.foto("simbolos"); m.tecla("esc"); time.sleep(1)
m.tecla("meta_l", "i"); time.sleep(6); m.foto("ajustes-con-atajo"); va("Windows + I", m.sh("pgrep -x onda-ajustes", calla=True) != ""); m.sh("pkill -x onda-ajustes; pkill -x onda-archivos"); m.abre("onda-ajustes", "red"); time.sleep(6); m.foto("ajustes-red"); m.sh("pkill -x onda-ajustes")
# --- archivos: varios nombres y tamaño
print("== ARCHIVOS", flush=True); P("mkdir -p ~/f; cd ~/f; for i in 1 2 3; do ffmpeg -loglevel error -f lavfi -i testsrc=s=2400x1600:d=1 -frames:v 1 -y IMG_$i.jpg; done; python3 -I /usr/lib/onda/archivos.py nombres Paseo ~/f/IMG_*.jpg; ls; python3 -I /usr/lib/onda/archivos.py nombres Paseo ~/f/Paseo\\ 3.jpg ~/f/Paseo\\ 1.jpg ~/f/Paseo\\ 2.jpg; ls; python3 -I /usr/lib/onda/archivos.py deshace; python3 -I /usr/lib/onda/archivos.py deshace; ls; python3 -I /usr/lib/onda/convertir.py mide 800 ~/f/IMG_1.jpg; ls", 60); z = m.sh("cat /tmp/sal", calla=True); va("varios nombres y deshacer", "Paseo 1.jpg" in z and "IMG_2.jpg" in z and "800x533" in z)
m.sh("journalctl -b --no-pager | grep -iE '\\.qml:[0-9]+|Traceback|coredump\\[' | grep -v 'kde' | cut -c1-230 | sort | uniq | tail -25"); print("MALOS:", malos, flush=True); m.apaga()
if malos: raise SystemExit("fallaron: " + ", ".join(malos))
