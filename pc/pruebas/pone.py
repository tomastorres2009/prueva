"""El motor del instalador propio, sin la ventana: borrar todo, al lado de Windows y cifrado. Que encienda, que entre y que Windows siga igual.
CASOS=todo,lado,cifra,falla"""
import base64, json, sys
from pasos import *
va, fin = cuenta(); CASOS = (os.environ.get("CASOS") or "lado,todo,cifra,falla").split(","); I = "python3 -I /usr/lib/onda/instalador.py"; CL = "mareazul72"
def vivo(n, d):
    m = Maquina(d, f"{AQUI}/onda.iso", n); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(25); m.sh("pkill onda-bienvenida; systemctl stop packagekit"); al_dia(m); return m
def mira(m):
    t = m.sh(f"{I} mira > /tmp/mira.json; echo; cat /tmp/mira.json", 90); return json.loads(next(l for l in t.splitlines() if l.startswith("{")))
def pone(m, **k):
    r = mira(m); d = r["discos"][0]; p = dict(disco=d["ruta"], huella=d["huella"], nombre="Tomás Torres", usuario="tomas", clave=CL, pc="onda-prueba", teclado={"disp": "latam", "var": ""}, zona="America/Bogota"); p.update(k)
    b = base64.b64encode(json.dumps(p).encode()).decode(); m.sh(f"echo {b} | base64 -d > /tmp/plan; (setsid {I} va < /tmp/plan > /tmp/va.log 2>&1 &) ; sleep 2; cat /tmp/va.log"); t = time.time()
    while time.time() - t < 1800:
        time.sleep(15); u = m.sh("tail -1 /tmp/va.log", 30, True)
        if '"listo"' in u or '"mal"' in u: break
    print(f"tardo {time.time() - t:.0f} s:", u[-900:], flush=True); return d, u
def mira_dentro(m, raiz):
    m.sh(f"mkdir -p /m; mount {raiz} /m; cat /m/etc/fstab /m/etc/crypttab /m/etc/hostname /m/etc/default/keyboard; ls /m/boot /m/home; grep -E 'menuentry ' /m/boot/grub/grub.cfg | cut -c1-150; mkdir -p /m/etc/systemd/system/debug-shell.service.d /m/etc/systemd/system/sysinit.target.wants; printf '[Service]\\nTTYPath=/dev/ttyS1\\n' > /m/etc/systemd/system/debug-shell.service.d/p.conf; ln -sf /usr/lib/systemd/system/debug-shell.service /m/etc/systemd/system/sysinit.target.wants/; umount /m; efibootmgr; lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTLABEL", 60)
def entra(n, d, antes=None):
    m = Maquina(d, None, n); m.n = 40; m.prende(); time.sleep(6)
    if antes: antes(m)
    m.hasta("systemctl is-active sddm | grep -x active", "entrada", 300); time.sleep(15); m.foto(f"{n}-entrada"); m.escribe(CL); m.tecla("ret"); m.hasta("pgrep -x plasmashell", "escritorio", 150); time.sleep(40); m.foto(f"{n}-adentro")
    r = m.sh("id tomas; hostname; cat /etc/fstab | grep -v '^#'; runuser -u tomas -- python3 -I /usr/lib/onda/pin.py estado; systemctl --failed --no-legend; dpkg -l | grep -cE '^ii +(calamares|live-)'; dpkg --audit | head -3; cat /home/tomas/.config/kxkbrc; readlink /etc/localtime; cat /etc/adjtime | tail -1; ls /boot; uname -r; cat /etc/apt/sources.list | head -3")
    va(f"{n}: el usuario es administrador", "sudo" in r and "docker" in r); va(f"{n}: nombre de la PC", "onda-prueba" in r); va(f"{n}: teclado latino", "latam" in r); va(f"{n}: sin servicios caidos", "failed" not in r); return m
if "lado" in CASOS:
    d = disco("lado", como_windows); m = vivo("lado", d); r = mira(m)["discos"][0]; va("lado: ve a Windows", r["windows"] and not r["lado"] and [p["que"] for p in r["partes"]] == ["efi", "sistema", "windows", "hueco", "sistema"]); print([(p["que"], p["dice"]) for p in r["partes"]])
    s = m.sh("sfdisk --dump $(ls /dev/nvme0n1 /dev/vda 2>/dev/null | head -1) | grep -v '^last' | sha256sum; mkdir -p /w; mount -t ntfs-3g -o ro /dev/disk/by-label/Windows /w; cat /w/Users/Tomas/nota.txt; umount /w", 60)
    # un plan viejo no toca nada
    _, u = pone(m, modo="lado", huella="otra"); va("lado: con el disco cambiado no hace nada", "cambió" in u and s.split()[0] in m.sh("sfdisk --dump $(ls /dev/nvme0n1 /dev/vda 2>/dev/null | head -1) | grep -v '^last' | sha256sum"))
    _, u = pone(m, modo="lado"); va("lado: instala", '"listo"' in u); m.sh("grep -E 'MAL|Mal|rror' /var/log/onda-instala.log | head; tail -5 /var/log/onda-instala.log")
    va("lado: Windows sigue", "mi archivo" in m.sh("mount -t ntfs-3g -o ro /dev/disk/by-label/Windows /w; cat /w/Users/Tomas/nota.txt; umount /w; mount -o ro $(lsblk -lnpo NAME,FSTYPE | awk '$2==\"vfat\"{print $1; exit}') /w; find /w -type f; cat /w/EFI/Boot/bootx64.efi; umount /w", 60)); mira_dentro(m, "$(lsblk -lnpo NAME,LABEL | awk '$2==\"Onda\"{print $1; exit}')"); m.apaga()
    m = entra("lado", d); va("lado: Windows esta en el menu", "indows" in m.sh("grep -E '^menuentry|^ *menuentry' /boot/grub/grub.cfg | cut -c1-120")); m.apaga(); os.remove(d)
if "todo" in CASOS:
    d = disco("todo"); m = vivo("todo", d); r = mira(m)["discos"][0]; va("todo: disco vacio", r["lado"] == "nada" and not r["todo"] and not r["usado"])
    _, u = pone(m, modo="todo"); va("todo: instala", '"listo"' in u); mira_dentro(m, "$(lsblk -lnpo NAME,LABEL | awk '$2==\"Onda\"{print $1; exit}')"); m.apaga(); entra("todo", d).apaga()
if "cifra" in CASOS:
    d = disco("cifra"); m = vivo("cifra", d); _, u = pone(m, modo="todo", cifra=True); va("cifra: instala", '"listo"' in u)
    m.sh(f"P=$(lsblk -lnpo NAME,FSTYPE | awk '$2==\"crypto_LUKS\"{{print $1; exit}}'); printf {CL} | cryptsetup open --key-file=- $P r"); mira_dentro(m, "/dev/mapper/r"); m.sh("cryptsetup close r"); m.apaga()
    def clave(m): m.foto("cifra-pide"); m.escribe(CL); m.tecla("ret"); time.sleep(90); m.foto("cifra-sigue")
    entra("cifra", d, clave).apaga(); os.remove(d)
if "falla" in CASOS:
    # se corta a la mitad al lado de Windows: el disco tiene que quedar como estaba
    d = disco("falla", como_windows); m = vivo("falla", d); H = "sfdisk --dump $(ls /dev/nvme0n1 /dev/vda 2>/dev/null | head -1) | grep -v '^last' | sha256sum"; s = m.sh(H).split()[0]; r = mira(m)["discos"][0]
    b = base64.b64encode(json.dumps(dict(modo="lado", disco=r["ruta"], huella=r["huella"], nombre="a", usuario="tomas", clave=CL, pc="onda", teclado={}, zona="")).encode()).decode()
    m.sh(f"echo {b} | base64 -d > /tmp/plan; (setsid {I} va < /tmp/plan > /tmp/va.log 2>&1 &) ; sleep 45; tail -1 /tmp/va.log; sfdisk --dump $(ls /dev/nvme0n1 /dev/vda 2>/dev/null | head -1) | tail -2; pkill -TERM -f 'instalador.py [v]a'; sleep 12; tail -1 /tmp/va.log; lsblk; findmnt | grep calamares", 120)
    u = m.sh("tail -1 /tmp/va.log", calla=True); va("falla: avisa y dice que quedo igual", '"mal"' in u and '"igual": true' in u); va("falla: el disco quedo como estaba", m.sh(H).split()[0] == s)
    va("falla: se puede volver a mirar", mira(m)["discos"][0]["hueco"] == r["hueco"]); m.apaga()
fin()
