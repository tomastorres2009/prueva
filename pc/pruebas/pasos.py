"""Los pasos que comparten las pruebas de instalacion."""
import os, subprocess, time
from maquina import *


def disco(nombre, listo=None):
    d = f"{AQUI}/{nombre}.qcow2"; subprocess.run(["qemu-img", "create", "-qf", "qcow2", d, "465G"], check=True)
    if listo: listo(d)
    return d


I = "python3 -I /usr/lib/onda/instalador.py"


def al_instalador(m, prende=True):
    """La sesion de prueba, lista para instalar. Con ARREGLOS=si el instalador es el de la receta de hoy, aunque la ISO sea vieja."""
    if prende: m.prende(vivo=True)
    m.hasta("pgrep -x plasmashell", "escritorio"); time.sleep(25); m.sh("pkill onda-bienvenida; systemctl stop packagekit"); al_dia(m)


def mira_discos(m):
    import json
    t = m.sh(f"{I} mira > /tmp/mira.json; echo; cat /tmp/mira.json", 90); return json.loads(next(l for l in t.splitlines() if l.startswith("{")))


def instala(m, modo="todo", clave="mareazul72", **k):
    """Instala con el motor de Onda, sin la ventana (esa la prueba instalador.py). Devuelve lo ultimo que dijo."""
    import base64, json
    d = mira_discos(m)["discos"][0]; p = dict(modo=modo, disco=d["ruta"], huella=d["huella"], nombre="tomas", usuario="tomas", clave=clave, pc="onda-prueba", teclado={"disp": "latam", "var": ""}, zona="America/Bogota"); p.update(k)
    b = base64.b64encode(json.dumps(p).encode()).decode(); m.sh(f"echo {b} | base64 -d > /tmp/plan; (setsid {I} va < /tmp/plan > /tmp/va.log 2>&1 &) ; sleep 2; cat /tmp/va.log"); t = time.time(); u = ""
    while time.time() - t < 1800:
        time.sleep(15); u = m.sh("tail -1 /tmp/va.log", 30, True)
        if '"listo"' in u or '"mal"' in u: break
    print(f"tardo {time.time() - t:.0f} s:", u[-900:], flush=True); return u


def usuario_e_instala(m, clave="mareazul72", modo="todo", **k):
    if '"listo"' not in instala(m, modo, clave, **k): raise SystemExit("no se instalo")


ROBOT = r'''
import sys, time, gi
gi.require_version("Atspi", "2.0"); from gi.repository import Atspi
def todo(n, h=0):
    yield n
    if h < 30:
        for i in range(n.get_child_count()):
            c = n.get_child_at_index(i)
            if c: yield from todo(c, h + 1)
def app():
    d = Atspi.get_desktop(0)
    for i in range(d.get_child_count()):
        a = d.get_child_at_index(i)
        if a and sys.argv[1] in (a.get_name() or ""): return a
a = app(); ve = lambda n: n.get_state_set().contains(Atspi.StateType.SHOWING)
if sys.argv[2] == "toca":
    for n in todo(a):
        if (n.get_name() or "") == sys.argv[3] and ve(n) and n.get_n_actions():
            l = [(n.get_action_name(i) or "").lower() for i in range(n.get_n_actions())]; print("toque", n.do_action(next((l.index(q) for q in ("press", "click", "toggle") if q in l), 0))); break
    else: print("NO ESTA", sys.argv[3])
else: print(" | ".join(x for x in dict.fromkeys((n.get_name() or "").strip() for n in todo(a) if ve(n)) if x))
'''


def robot(m, P, quien="nstala"):
    """(toca, dice): aprieta un boton del instalador por su nombre, y cuenta lo que hay a la vista, como lo oiria un lector de pantalla."""
    import base64
    m.sh(f"echo {base64.b64encode(ROBOT.encode()).decode()} | base64 -d > /tmp/robot.py; chmod 644 /tmp/robot.py")
    P("gsettings set org.gnome.desktop.interface toolkit-accessibility true; busctl --user set-property org.a11y.Bus /org/a11y/bus org.a11y.Status IsEnabled b true")
    return (lambda n: P(f"python3 /tmp/robot.py {quien} toca '{n}'")), (lambda: P(f"python3 /tmp/robot.py {quien} dice"))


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


def mano(m):
    """P(orden): la corre como la persona, dentro de su sesion, y devuelve lo que dijo."""
    import base64
    def P(o, espera=60, calla=False):
        b = base64.b64encode(f"export NO_COLOR=1 LANG=es_CO.UTF-8; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin".encode()).decode(); m.sh("rm -f /tmp/sal /tmp/fin; true", calla=True); m.abre("bash", "-c", f"'echo {b} | base64 -d | bash'"); print("#", o[:150], flush=True)
        return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal | cut -c1-3000 | tail -40", espera + 20, calla)
    return P
def cuenta():
    malos = []
    def va(dice, ok): print(("BIEN  " if ok else "MAL  ") + dice, flush=True); ok or malos.append(dice)
    def fin():
        print("MALOS:", malos, flush=True)
        if malos: raise SystemExit("fallaron: " + ", ".join(malos))
    return va, fin
def al_dia(m):
    """Pone encima de la ISO los archivos y programas mas nuevos de la receta."""
    if os.environ.get("ARREGLOS") != "si": return
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages"); subprocess.run(["tar", "-C", R, "--exclude=zz.tgz", "--exclude=./etc/calamares", "--exclude=./usr/share/wallpapers", "-czf", f"{AQUI}/zz.tgz", "."], check=True); subprocess.run(["mv", f"{AQUI}/zz.tgz", R + "/zz.tgz"], check=True); m.trae("zz.tgz")
    m.sh("tar -C / -xzf /zz.tgz --no-same-owner; python3 -I /usr/lib/onda/colores_claro.py /usr/share/plasma/plasmoids/org.onda.cajon /usr/share/plasma/plasmoids/org.onda.estado /usr/share/plasma/plasmoids/org.onda.hora; systemctl daemon-reload", 90)
    m.sh("cd /tmp; for p in onda-isla onda-ajustes; do F=$(curl -s http://10.0.2.2:8124/ | grep -o \"${p}_[0-9.]*_amd64.deb\" | sort -V | tail -1); curl -fsS http://10.0.2.2:8124/$F -o $F && dpkg -i $F 2>&1 | tail -1; done; pkill -x onda-isla; pkill -f 'onda/[e]sparki'", 200); m.abre("onda-isla"); m.abre("/usr/bin/python3", "-I", "/usr/lib/onda/esparki/servicio.py")
    m.como("dbus-send --session --type=method_call --dest=org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript string:onda-isla"); m.como("dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure")
