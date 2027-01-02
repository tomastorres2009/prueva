#!/usr/bin/python3 -I
"""El motor del instalador de Onda. La ventana es onda-instalador; esto hace el trabajo, como administrador y solo desde la USB.

instalador.py mira        que discos hay, que tienen y que se puede hacer en cada uno. No cambia nada
instalador.py va          instala. El plan llega por la entrada, en JSON (ahi viene la clave: nunca por la linea de ordenes). Va diciendo una linea JSON por paso

Plan: {modo: lado|todo|parte, disco, parte, huella, nombre, usuario, clave, pc, cifra, teclado: {disp, var}, zona}
Lo que no se negocia:
- `huella` es la tabla del disco tal como se le mostro a la persona. Si cambio desde entonces, no se toca nada.
- Al lado de otro sistema solo se usa espacio vacio. Si algo falla, se quitan las particiones que se hicieron y el disco queda como estaba.
- El disco desde el que corre este Onda no se ofrece para borrar.
"""
import fcntl, hashlib, json, os, re, signal, subprocess, sys, tempfile, time
os.environ.update(PATH="/usr/sbin:/usr/bin:/sbin:/bin", LC_ALL="C.UTF-8", DEBIAN_FRONTEND="noninteractive")
T = "/tmp/calamares-root-onda"                 # con este nombre la encuentran nucleo.sh y equipos.py
CUADRO = os.environ.get("ONDA_CUADRO") or "/run/live/medium/live/filesystem.squashfs"
REG = "/var/log/onda-instala.log"; EFI = os.path.isdir("/sys/firmware/efi")
MINIMO = 25_000_000_000; MIB = 1 << 20
ESP = "C12A7328-F81F-11D2-BA4B-00A0C93EC93B"; LINUX = "0FC63DAF-8483-4772-8E79-3D69D8477DE4"; BIOS = "21686148-6449-6E6F-744E-656564454649"; RESERVA = "E3C9E316-0B5C-4DB8-817D-F92DF00215AE"; RECUPERA = "DE94BBA4-06D1-4D40-A16A-BFD50179D6AC"
GRUPOS = "cdrom floppy sudo audio dip video plugdev netdev lpadmin scanner bluetooth docker kvm dialout users".split()


class Mal(Exception): pass
def anota(t):
    try:
        with open(REG, "a") as f: f.write(time.strftime("%T ") + t.rstrip() + "\n")
    except OSError: pass
def corre(*o, dato=None, espera=600):
    try: r = subprocess.run(o, input=dato, stdin=None if dato is not None else subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=espera)
    except FileNotFoundError: return 127, "", "falta " + o[0]
    except subprocess.TimeoutExpired: return 124, "", "se demoro demasiado"
    return r.returncode, r.stdout, r.stderr
def hace(falla, *o, **k):
    """Corre algo que tiene que salir bien. Queda en el registro, sin los datos que entran (pueden llevar la clave)."""
    c, a, b = corre(*o, **k); anota(f"$ {' '.join(o)} -> {c}\n{(a + b)[-3000:]}")
    if c: raise Mal(falla)
    return a
def di(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def va(n, t): anota(f"[{n}] {t}"); di(va=n, dice=t)
def lee(r):
    try:
        with open(r, encoding="utf-8", errors="replace") as f: return f.read()
    except OSError: return ""


# --- mirar ---
def arbol():
    c, t, _ = corre("lsblk", "-J", "-b", "-o", "PATH,NAME,TYPE,SIZE,MODEL,VENDOR,TRAN,RM,RO,FSTYPE,LABEL,PARTLABEL,PARTTYPE,PARTN,START,MOUNTPOINTS,PTTYPE,PKNAME,LOG-SEC")
    try: return json.loads(t).get("blockdevices", [])
    except ValueError: return []
def todos(d):
    yield d
    for h in d.get("children") or []: yield from todos(h)
def montados(d): return [m for x in todos(d) for m in x.get("mountpoints") or [] if m]
def es_del_vivo(d):
    """Si este Onda corre desde ahi: la USB, o la copia que dejo el instalador sin USB."""
    return any(m.startswith(("/run/live", "/usr/lib/live", "/lib/live")) for m in montados(d))
def huella(disco): return hashlib.sha256(corre("sfdisk", "--dump", disco)[1].encode() + corre("blockdev", "--getsize64", disco)[1].encode()).hexdigest()[:24]
def huecos(disco):
    """Los espacios vacios: (sector donde empieza, sectores, bytes)."""
    t = corre("sfdisk", "--list-free", "--bytes", disco)[1]
    return [(int(m[1]), int(m[3]), int(m[4])) for m in re.finditer(r"^\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$", t, re.M)]
def con_abierta(nodo, tipo, f):
    """Mira adentro de una particion sin escribirle nada."""
    d = tempfile.mkdtemp(prefix="onda-mira-")
    o = {"ntfs": ["-t", "ntfs3", "-o", "ro"], "ext4": ["-o", "ro,noload"]}.get(tipo, ["-o", "ro"])
    try:
        c = corre("mount", *o, nodo, d, espera=20)[0]
        if c and tipo == "ntfs": c = corre("mount", "-t", "ntfs-3g", "-o", "ro", nodo, d, espera=20)[0]
        if c: return None
        try: return f(d)
        finally: corre("umount", d) if not corre("mountpoint", "-q", d)[0] else None
    finally:
        try: os.rmdir(d)
        except OSError: pass
def libre_en(p):
    for m in p.get("mountpoints") or []:
        if m: s = os.statvfs(m); return s.f_bavail * s.f_frsize
    return con_abierta(p["path"], p.get("fstype") or "", lambda d: (lambda s: s.f_bavail * s.f_frsize)(os.statvfs(d)))
def que_es(p):
    """De una particion: que es, y como se le dice a la persona."""
    t = (p.get("parttype") or "").upper(); f = p.get("fstype") or ""; n = int(p.get("size") or 0); e = p.get("label") or ""
    if t == ESP or t == "0XEF": return "efi", "Arranque"
    if t == RESERVA: return "sistema", "Reservada de Windows"
    if t == RECUPERA or f == "ntfs" and re.search(r"recovery|winre|recuper", (e + " " + (p.get("partlabel") or "")).lower()): return "sistema", "Recuperación de Windows"
    if f == "BitLocker": return "windows", "Windows"
    if f == "ntfs":
        w = con_abierta(p["path"], f, lambda d: os.path.isdir(d + "/Windows/System32")) if n > 15e9 else False
        return ("windows", "Windows") if w else ("datos", e or "Archivos de Windows")
    if f in ("ext4", "btrfs", "xfs"):
        def quien(d):
            for b in (d, d + "/@"):
                if (m := re.search(r'^PRETTY_NAME="?([^"\n]+)', lee(b + "/usr/lib/os-release") or lee(b + "/etc/os-release"), re.M)): return m[1]
        q = con_abierta(p["path"], f, quien)
        if q and q.startswith("Onda"): return "onda", re.sub(r"\s*\(.*", "", q)
        return ("linux", re.sub(r"\s*\(.*", "", q)) if q else ("datos", e or "Archivos")
    if f == "crypto_LUKS": return "cifrada", "Cifrada"
    if f == "swap": return "sistema", "Memoria de apoyo"
    return "datos", e or ("Archivos" if f else "Sin formato")
def mira():
    sale = []
    for d in arbol():
        if d.get("type") != "disk" or not int(d.get("size") or 0) or d.get("ro") or re.match(r"/dev/(zram|ram|loop|fd|sr|nbd)", d["path"]): continue
        vivo = es_del_vivo(d); h = d.get("children") or []; total = int(d["size"])
        if vivo and (d.get("rm") or d.get("tran") == "usb"): continue      # la USB de la que se encendio
        sec = int(d.get("log-sec") or 512); partes = []
        for p in h:
            if p.get("type") != "part": continue
            if (p.get("parttype") or "").lower() in ("0x5", "0xf", "0x85"): continue     # la extendida es solo una caja
            q, dice = ("vivo", "Este instalador") if es_del_vivo(p) else que_es(p)
            partes.append({"ruta": p["path"], "n": p.get("partn"), "que": q, "dice": dice, "bytes": int(p["size"]), "inicio": int(p.get("start") or 0) * 512, "tipo": p.get("fstype") or "", "bitlocker": p.get("fstype") == "BitLocker"})
        vacios = [{"que": "hueco", "dice": "Vacío", "inicio": a * sec, "bytes": b} for a, _, b in huecos(d["path"])] if partes else []
        for v in vacios:
            if v["bytes"] > 50e6: partes.append(v)
        partes.sort(key=lambda x: x["inicio"]); tabla = d.get("pttype") or ""
        # lo que se puede hacer, y si no, por que
        hueco = max([v["bytes"] for v in vacios], default=0); esp = [p for p in h if (p.get("parttype") or "").upper() in (ESP, "0XEF")]; win = [p for p in partes if p["que"] == "windows"]
        lado = ""
        if not [p for p in partes if p["que"] != "hueco"]: lado = "nada"           # disco vacio: no hay al lado de que
        elif hueco < MINIMO: lado = "lleno"
        elif tabla not in ("gpt", "dos"): lado = "Este disco está repartido de una forma que no conozco"
        elif tabla == "dos" and EFI: lado = "Este disco usa un arranque viejo. Enciende la PC en modo «Legacy» o usa el disco entero"
        elif tabla == "dos" and sum(1 for p in h if int(p.get("partn") or 9) <= 4) >= 4: lado = "Este disco ya tiene las cuatro partes que admite"
        entero = "Este Onda está corriendo desde ese disco" if vivo else "Hacen falta 25 GB y este disco es más chico" if total < MINIMO else ""
        for p in partes:
            p["sirve"] = p["que"] in ("windows", "datos", "linux", "onda", "cifrada") and p["bytes"] >= MINIMO and (not EFI or bool(esp) or hueco > 600e6) and (tabla == "gpt" or not EFI)
        sale.append({"ruta": d["path"], "nombre": " ".join((d.get("model") or d.get("vendor") or "Disco").replace("_", " ").split()), "bytes": total, "usb": d.get("tran") == "usb" or bool(d.get("rm")), "partes": partes, "hueco": hueco, "lado": lado, "todo": entero, "usado": bool(h or d.get("fstype")),
                     "windows": bool(win), "bitlocker": any(p["bitlocker"] for p in win), "huella": huella(d["path"])})
    sale.sort(key=lambda x: (x["usb"], -x["bytes"]))
    k = dict(re.findall(r'^(XKB\w+)="?([^"\n]*)', lee("/etc/default/keyboard"), re.M)); z = os.path.realpath("/etc/localtime").split("zoneinfo/")[-1]
    b = [lee(x + "/type").strip() for x in (os.path.join("/sys/class/power_supply", y) for y in (os.listdir("/sys/class/power_supply") if os.path.isdir("/sys/class/power_supply") else []))]
    return {"discos": sale, "efi": EFI, "listo": os.path.exists(CUADRO), "teclado": {"disp": k.get("XKBLAYOUT", "latam"), "var": k.get("XKBVARIANT", "")}, "zona": z, "portatil": "Battery" in b,
            "enchufada": any(lee(f"/sys/class/power_supply/{y}/online").strip() == "1" for y in (os.listdir("/sys/class/power_supply") if os.path.isdir("/sys/class/power_supply") else [])), "modelo": " ".join(lee("/sys/class/dmi/id/product_name").split())}


# --- instalar ---
class Obra:
    def __init__(o, p): o.p = p; o.hechas = []; o.disco = p["disco"]; o.raiz = o.efi = ""; o.luks = ""; o.cuadro = ""; o.borrado = False; o.sec = 512
    def nodos(o):
        for d in arbol():
            if d["path"] == o.disco: return {x["path"]: x for x in d.get("children") or [] if x.get("type") == "part"}
        return {}
    def parte(o, inicio, sectores, tipo, nombre, ultima=False):
        """Hace una particion en un espacio vacio y devuelve su ruta."""
        antes = set(o.nodos()); l = f"start={inicio}, size={sectores}, type={tipo}" + (f', name="{nombre}"' if o.tabla == "gpt" else "")
        hace("No pude hacerle lugar a Onda en el disco", "sfdisk", "--append", "--no-reread", "--no-tell-kernel", "--wipe", "never", "--wipe-partitions", "always", o.disco, dato=l + "\n")
        corre("partx", "-u", o.disco); corre("partx", "-a", o.disco); corre("udevadm", "settle", "--timeout=15")
        for _ in range(20):
            n = set(o.nodos()) - antes
            if n: break
            time.sleep(.5)
        if len(n) != 1: raise Mal("El disco no mostró la parte nueva")
        r = n.pop(); o.hechas.append(r); corre("wipefs", "-a", r); return r
    def suelta_disco(o, d):
        for m in sorted(set(montados(d)), key=len, reverse=True):
            if m.startswith("["): continue
            if corre("umount", m)[0]: raise Mal("El disco está en uso. Cierra lo que tengas abierto de ese disco")
        for x in reversed(list(todos(d))):
            if x.get("fstype") == "swap": corre("swapoff", x["path"])
            if x.get("type") == "lvm": corre("lvchange", "-an", x["path"])
            if x.get("type") == "crypt": corre("cryptsetup", "close", x["path"])

    def reparte(o):
        p = o.p; d = next((x for x in arbol() if x["path"] == o.disco and x.get("type") == "disk"), None)
        if not d: raise Mal("Ese disco ya no está")
        if huella(o.disco) != p.get("huella"): raise Mal("El disco cambió desde que lo elegiste. Vuelve atrás y míralo otra vez")
        o.sec = int(d.get("log-sec") or 512); u = MIB // o.sec; hijos = [x for x in d.get("children") or [] if x.get("type") == "part"]
        hace("No pude leer el disco", "sh", "-c", 'sfdisk --dump "$1" > /var/log/onda-disco-antes.txt || true', "sh", o.disco)
        if p["modo"] == "todo":
            if es_del_vivo(d): raise Mal("Este Onda está corriendo desde ese disco")
            o.suelta_disco(d); o.borrado = True
            for x in hijos: corre("wipefs", "-a", x["path"])
            hace("No pude borrar el disco", "wipefs", "-a", o.disco); hace("No pude preparar el disco", "sfdisk", "--no-reread", "--force", o.disco, dato="label: gpt\n"); corre("partprobe", o.disco); o.tabla = "gpt"
            fin = int(corre("blockdev", "--getsz", o.disco)[1]) * 512 // o.sec; a = u
            if EFI: o.efi = o.parte(a, 512 * u, ESP, "EFI"); hace("No pude preparar el arranque", "mkfs.vfat", "-F32", "-n", "ONDA-EFI", o.efi); a += 512 * u
            else: o.parte(a, u, BIOS, "arranque"); a += u
            o.raiz = o.parte(a, (fin - a - 2 * u) // u * u, LINUX, "Onda"); return
        o.tabla = d.get("pttype") or ""; esp = [x for x in hijos if (x.get("parttype") or "").upper() in (ESP, "0XEF") and x.get("fstype") == "vfat"]
        if o.tabla not in ("gpt", "dos") or o.tabla == "dos" and EFI: raise Mal("En ese disco no puedo poner Onda al lado")
        h = max(huecos(o.disco), key=lambda x: x[2], default=(0, 0, 0)); a = -(-h[0] // u) * u; z = (h[0] + h[1]) // u * u      # de mebibyte en mebibyte
        def toma(n):
            nonlocal a
            if z - a < n: raise Mal("No hay espacio vacío para el arranque")
            b = a; a += n; return b
        if EFI:
            buena = next((x for x in esp if (libre_en(x) or 0) > 30e6), None)
            if buena: o.efi = buena["path"]
            else: o.efi = o.parte(toma(512 * u), 512 * u, ESP, "EFI"); hace("No pude preparar el arranque", "mkfs.vfat", "-F32", "-n", "ONDA-EFI", o.efi)
        elif o.tabla == "gpt" and not any((x.get("parttype") or "").upper() == BIOS for x in hijos): o.parte(toma(u), u, BIOS, "arranque")
        if p["modo"] == "lado":
            if (z - a) * o.sec < MINIMO - 700 * MIB: raise Mal("Hacen falta 25 GB vacíos")
            o.raiz = o.parte(a, z - a, LINUX if o.tabla == "gpt" else "83", "Onda")
        else:
            x = next((x for x in hijos if x["path"] == p.get("parte")), None)
            if not x: raise Mal("Esa parte del disco ya no está")
            if es_del_vivo(x) or que_es(x)[0] in ("efi", "sistema") or int(x["size"]) < MINIMO: raise Mal("Ahí no se puede poner Onda")
            o.suelta_disco(x); o.borrado = True; hace("No pude borrar esa parte", "wipefs", "-a", x["path"]); corre("sfdisk", "--no-reread", "--force", "--part-type", o.disco, str(x["partn"]), LINUX if o.tabla == "gpt" else "83"); o.raiz = x["path"]

    def formatea(o):
        n = o.raiz
        if o.p.get("cifra"):
            # Igual que siempre en Onda: GRUB abre el disco y la llave viaja adentro del arranque, para no pedir la clave dos veces
            hace("No pude cifrar el disco", "cryptsetup", "luksFormat", "--type", "luks1", "--batch-mode", "--key-file=-", n, dato=o.p["clave"])
            o.uuid = corre("blkid", "-o", "value", "-s", "UUID", n)[1].strip() or corre("cryptsetup", "luksUUID", n)[1].strip(); o.luks = "luks-" + o.uuid
            hace("No pude abrir el disco cifrado", "cryptsetup", "open", "--key-file=-", n, o.luks, dato=o.p["clave"]); n = "/dev/mapper/" + o.luks
        hace("No pude preparar el disco", "mkfs.ext4", "-F", "-q", "-L", "Onda", n); corre("udevadm", "settle", "--timeout=15"); o.nodo = n
        os.makedirs(T, exist_ok=True); hace("No pude abrir el disco nuevo", "mount", "-o", "noatime", n, T)

    def copia(o):
        o.cuadro = tempfile.mkdtemp(prefix="onda-cuadro-"); hace("No pude abrir el sistema de la USB", "mount", "-o", "ro,loop", CUADRO, o.cuadro)
        pide = sum(int(x) for x in re.findall(r"^(\d+)", lee(os.path.dirname(CUADRO) + "/filesystem.size"))[:1]); s = os.statvfs(T)
        if pide and s.f_bavail * s.f_frsize < pide + 1.5e9: raise Mal(f"Onda necesita {round((pide + 1.5e9) / 1e9)} GB y ahí no caben")
        with open(REG, "ab") as reg:
            p = subprocess.Popen(["rsync", "-aHAXS", "--info=progress2", "--no-inc-recursive", o.cuadro + "/", T + "/"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=reg); o.hijo = p; resto = b""; u = -1
            while (b := os.read(p.stdout.fileno(), 4096)):
                *l, resto = re.split(rb"[\r\n]", resto + b)
                for x in l:
                    if (m := re.search(rb"(\d+)%", x)) and int(m[1]) != u: u = int(m[1]); va(6 + u * 62 // 100, "Copiando Onda")
            c = p.wait(); o.hijo = None
        if c: raise Mal("No terminó de copiarse. Puede ser la USB: prueba en otro puerto")
        corre("umount", o.cuadro); os.rmdir(o.cuadro); o.cuadro = ""

    def dentro(o, falla, *c, **k): return hace(falla, "chroot", T, *c, **k)
    def escribe(o, r, t, modo=0o644):
        os.makedirs(os.path.dirname(T + r), exist_ok=True)
        if os.path.islink(T + r): os.unlink(T + r)
        with open(T + r, "w", encoding="utf-8") as f: f.write(t)
        os.chmod(T + r, modo)
    def persona(o):
        p = o.p; u = p["usuario"]; id_ = lambda n: corre("blkid", "-o", "value", "-s", "UUID", n)[1].strip()
        f = f"# Los discos de esta PC\nUUID={id_(o.nodo)} / ext4 defaults,noatime 0 1\n"
        if o.efi: f += f"UUID={id_(o.efi)} /boot/efi vfat umask=0077 0 2\n"
        o.escribe("/etc/fstab", f)
        if o.luks:
            c = T + "/crypto_keyfile.bin"
            with open(os.open(c, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as g: g.write(os.urandom(2048))
            hace("No pude guardar la llave del disco", "cryptsetup", "luksAddKey", "--key-file=-", o.raiz, c, dato=p["clave"])
            o.escribe("/etc/crypttab", f"{o.luks} UUID={o.uuid} /crypto_keyfile.bin luks,initramfs\n"); o.escribe("/etc/cryptsetup-initramfs/conf-hook", "KEYFILE_PATTERN=\"/crypto_keyfile.bin\"\n"); o.escribe("/etc/initramfs-tools/conf.d/initramfs-permissions", "UMASK=0077\n")
            g = lee(T + "/etc/default/grub"); g = re.sub(r"^GRUB_ENABLE_CRYPTODISK=.*\n", "", g, flags=re.M).rstrip("\n") + "\nGRUB_ENABLE_CRYPTODISK=y\n"; o.escribe("/etc/default/grub", g)
        pc = p["pc"]; o.escribe("/etc/hostname", pc + "\n"); o.escribe("/etc/hosts", f"127.0.0.1\tlocalhost\n127.0.1.1\t{pc}\n\n::1\tlocalhost ip6-localhost ip6-loopback\nff02::1\tip6-allnodes\nff02::2\tip6-allrouters\n")
        for r in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
            if os.path.lexists(T + r): os.unlink(T + r)
        hace("No pude darle identidad a la PC", "systemd-machine-id-setup", "--root=" + T); os.makedirs(T + "/var/lib/dbus", exist_ok=True); os.symlink("/etc/machine-id", T + "/var/lib/dbus/machine-id")
        t = p["teclado"]; o.escribe("/etc/default/keyboard", f'XKBMODEL="pc105"\nXKBLAYOUT="{t["disp"]}"\nXKBVARIANT="{t["var"]}"\nXKBOPTIONS=""\n\nBACKSPACE="guess"\n')
        v = f'        Option "XkbVariant" "{t["var"]}"\n' if t["var"] else ""
        o.escribe("/etc/X11/xorg.conf.d/00-keyboard.conf", f'Section "InputClass"\n        Identifier "system-keyboard"\n        MatchIsKeyboard "on"\n        Option "XkbLayout" "{t["disp"]}"\n        Option "XkbModel" "pc105"\n{v}EndSection\n')
        if os.path.exists(f"{T}/usr/share/zoneinfo/{p['zona']}"):
            if os.path.lexists(T + "/etc/localtime"): os.unlink(T + "/etc/localtime")
            os.symlink("/usr/share/zoneinfo/" + p["zona"], T + "/etc/localtime"); o.escribe("/etc/timezone", p["zona"] + "\n")
        hay = {x.split(":")[0] for x in lee(T + "/etc/group").splitlines()}
        o.dentro("No pude crear tu usuario", "useradd", "-m", "-U", "-s", "/usr/bin/zsh" if os.path.exists(T + "/usr/bin/zsh") else "/bin/bash", "-c", p["nombre"], "-G", ",".join(g for g in GRUPOS if g in hay), u); o.dentro("No pude poner tu clave", "chpasswd", dato=f"{u}:{p['clave']}\n")
        # El wifi que se uso para instalar sigue puesto
        d = "/etc/NetworkManager/system-connections"; os.makedirs(T + d, mode=0o700, exist_ok=True)
        for n in os.listdir(d) if os.path.isdir(d) else []:
            if os.path.isfile(f"{d}/{n}"): o.escribe(f"{d}/{n}", re.sub(r"^permissions=.*$", "permissions=", lee(f"{d}/{n}"), flags=re.M), 0o600)

    def arranque(o):
        for x in ("dev", "proc", "sys"):
            os.makedirs(f"{T}/{x}", exist_ok=True); hace("No pude preparar el encendido", "mount", "--rbind", "/" + x, f"{T}/{x}"); corre("mount", "--make-rslave", f"{T}/{x}")
        for x in ("run", "tmp"): os.makedirs(f"{T}/{x}", exist_ok=True)
        os.chmod(T + "/tmp", 0o1777); hace("No pude preparar el encendido", "mount", "-t", "tmpfs", "run", T + "/run"); os.makedirs(T + "/run/udev", exist_ok=True); corre("mount", "--bind", "/run/udev", T + "/run/udev")
        if o.efi: os.makedirs(T + "/boot/efi", exist_ok=True); hace("No pude abrir la parte de arranque", "mount", "-o", "umask=0077", o.efi, T + "/boot/efi")
        va(74, "Preparando el encendido"); c, a, b = corre("sh", T + "/usr/lib/onda/nucleo.sh", "instala", espera=1200); anota(a + b)
        va(81, "Quitando lo que solo usa la USB")
        q = [x.split()[1] for x in corre("chroot", T, "dpkg-query", "-W", "-f", "${db:Status-Status} ${Package}\\n", "live-*", "calamares", "calamares-settings-debian")[1].splitlines() if x.startswith("installed ")]
        if q: o.dentro("No pude quitar las piezas del instalador", "apt-get", "-y", "--no-download", "purge", *q, espera=900)
        va(86, "Armando el arranque"); o.dentro("No pude armar el arranque", "update-initramfs", "-u", "-k", "all", espera=1500)
        if o.luks:      # sin la llave adentro, la PC pediria algo que nadie sabe contestar: mejor decirlo ahora
            for i in sorted(x for x in os.listdir(T + "/boot") if x.startswith("initrd.img-")):
                if "cryptroot/keyfiles/" not in corre("chroot", T, "lsinitramfs", "/boot/" + i, espera=300)[1]: raise Mal("El disco cifrado no quedaría bien para encender")
        va(93, "Poniendo el menú de encendido")
        if EFI:
            o.dentro("No pude poner el arranque", "grub-install", "--target=x86_64-efi", "--efi-directory=/boot/efi", "--bootloader-id=Onda", "--recheck")
            # Placas que olvidan su lista de arranque buscan este archivo. Si Windows ya puso el suyo, no se le toca.
            b = T + "/boot/efi/EFI/BOOT/BOOTX64.EFI"; s = T + "/boot/efi/EFI/Onda"
            if os.path.exists(s + "/shimx64.efi") and (o.p["modo"] == "todo" or not any(x.lower() == "boot" and any(y.lower() == "bootx64.efi" for y in os.listdir(f"{T}/boot/efi/EFI/{x}")) for x in os.listdir(T + "/boot/efi/EFI"))):
                os.makedirs(os.path.dirname(b), exist_ok=True)
                for x, y in (("shimx64.efi", "BOOTX64.EFI"), ("grubx64.efi", "grubx64.efi"), ("mmx64.efi", "mmx64.efi")):
                    if os.path.exists(f"{s}/{x}"): corre("cp", f"{s}/{x}", f"{os.path.dirname(b)}/{y}")
        else: o.dentro("No pude poner el arranque", "grub-install", "--target=i386-pc", "--recheck", o.disco)
        g = re.sub(r"^#\s*GRUB_DISABLE_OS_PROBER=false", "GRUB_DISABLE_OS_PROBER=false", lee(T + "/etc/default/grub"), flags=re.M); o.escribe("/etc/default/grub", g); o.dentro("No pude armar el menú de encendido", "update-grub")
        o.escribe("/etc/apt/sources.list", "".join(f"deb http://{h} {r} main non-free-firmware\n" for h, r in (("deb.debian.org/debian", "trixie"), ("deb.debian.org/debian", "trixie-updates"), ("security.debian.org/debian-security/", "trixie-security"))))      # backports va en las listas de Android y del firmware
        corre("rm", "-f", T + "/etc/apt/sources.list.d/base.list", T + "/etc/apt/sources.list.d/debian-live-media.list")
        # Antes de decir que quedo, que de verdad este
        n = [x for x in os.listdir(T + "/boot") if x.startswith("vmlinuz-") and os.path.getsize(f"{T}/boot/{x}") and os.path.exists(f"{T}/boot/initrd.img-{x[8:]}")]
        if not n or "linux" not in lee(T + "/boot/grub/grub.cfg") or EFI and not os.path.exists(T + "/boot/efi/EFI/Onda/grubx64.efi"): raise Mal("El arranque no quedó completo")

    def suelta(o):
        if getattr(o, "hijo", None): o.hijo.kill(); o.hijo.wait()
        if o.cuadro: corre("umount", o.cuadro); corre("rmdir", o.cuadro)
        for m in sorted({l.split()[1].replace("\\040", " ") for l in lee("/proc/mounts").splitlines() if l.split()[1] == T or l.split()[1].startswith(T + "/")}, key=len, reverse=True):
            if corre("umount", m)[0]: corre("umount", "-l", m)
        corre("rmdir", T)
        if o.luks: corre("cryptsetup", "close", o.luks)
    def deshace(o):
        """Al lado de otro sistema, lo unico que se hizo fueron particiones nuevas: se quitan y queda como estaba."""
        o.suelta(); ok = True
        if o.p["modo"] != "todo" and o.hechas:
            n = {r: x.get("partn") for r, x in o.nodos().items()}
            for r in reversed(o.hechas):
                if n.get(r): corre("wipefs", "-a", r); ok &= corre("sfdisk", "--no-reread", "--force", "--delete", o.disco, str(n[r]))[0] == 0; corre("partx", "-d", "--nr", str(n[r]), o.disco)
        return ok and not o.borrado


def revisa(p):
    if p.get("modo") not in ("lado", "todo", "parte") or not re.fullmatch(r"/dev/[a-z0-9]+", str(p.get("disco"))): raise Mal("Falta elegir dónde")
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", str(p.get("usuario"))): raise Mal("El usuario va en minúsculas, sin espacios ni tildes")
    if any(l.split(":")[0] == p["usuario"] for l in lee("/etc/passwd").splitlines() if int(l.split(":")[2]) < 1000) or p["usuario"] in GRUPOS: raise Mal("Ese nombre de usuario lo usa el sistema. Elige otro")
    p["nombre"] = re.sub(r"[:,\n\r]", " ", str(p.get("nombre") or p["usuario"])).strip()[:80]
    if not p.get("clave") or "\n" in p["clave"]: raise Mal("Falta la clave")
    if p.get("cifra") and len(p["clave"]) < 8: raise Mal("Para cifrar, la clave lleva al menos 8 caracteres")
    if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", str(p.get("pc"))): raise Mal("El nombre de la PC lleva solo letras, números y guiones")
    t = p.get("teclado") or {}; p["teclado"] = {"disp": t.get("disp") or "latam", "var": t.get("var") or ""}
    if not all(re.fullmatch(r"[a-z0-9_,-]*", x) for x in p["teclado"].values()): raise Mal("Ese teclado no lo conozco")
    if not re.fullmatch(r"[A-Za-z0-9_+/-]{1,60}", str(p.get("zona") or "")) or ".." in p["zona"]: p["zona"] = "America/Bogota"
    return p
def instala():
    llave = open("/run/onda-instalador", "w")
    try: fcntl.flock(llave, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: raise Mal("Ya se está instalando")
    try: p = json.loads(sys.stdin.read())
    except ValueError: raise Mal("No entendí el plan")
    if not os.path.exists(CUADRO): raise Mal("Esto se hace encendiendo desde la USB de Onda")
    open(REG, "w").close(); p = revisa(p); o = Obra(p); anota(f"modo {p['modo']} en {p['disco']} {p.get('parte', '')} cifra={bool(p.get('cifra'))} efi={EFI}")
    def corta(*_): raise Mal("Se interrumpió")
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, corta)
    corre("systemctl", "stop", "udisks2.service")     # que nadie monte solo lo que se va creando
    try:
        va(1, "Haciéndole lugar a Onda"); o.reparte(); va(3, "Preparando el disco"); o.formatea(); va(5, "Copiando Onda"); o.copia()
        va(70, "Creando tu usuario"); o.persona(); o.arranque(); va(98, "Guardando"); corre("cp", REG, "/var/log/onda-disco-antes.txt", T + "/var/log/"); os.sync(); o.suelta(); anota("LISTO"); di(va=100, dice="Listo", listo=True)
    except BaseException as e:
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, signal.SIG_IGN)
        anota(repr(e)); igual = o.deshace()
        di(mal=str(e) if isinstance(e, Mal) else "Algo no salió como esperaba", igual=igual, detalle="\n".join(lee(REG).splitlines()[-14:])); return 1
    finally: corre("systemctl", "start", "udisks2.service")
    return 0
def main(a):
    if a[:1] not in (["mira"], ["va"]): print(__doc__); return 2
    if os.geteuid(): di(mal="Hace falta ser administrador", igual=True); return 1
    try:
        if a[0] == "mira": print(json.dumps(mira(), ensure_ascii=False)); return 0
        return instala()
    except Mal as e: di(mal=str(e), igual=True); return 1
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
