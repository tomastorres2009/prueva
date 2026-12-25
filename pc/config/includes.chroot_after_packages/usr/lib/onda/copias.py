#!/usr/bin/python3 -I
"""Copias de tus archivos en otro disco. Una copia al dia que se abre como cualquier carpeta, y aparte lo que cambiaste o borraste, por fecha.

copias.py estado | discos | pon PUNTO_DE_MONTAJE | solas si/no | ahora | busca (el sistema, cada hora) | versiones ARCHIVO | devuelve VERSION ARCHIVO | olvida
La copia va en «Copias de Onda/NOMBRE-DE-LA-PC» del disco elegido: «Al día» y «Versiones anteriores/FECHA».
"""
import datetime, fcntl, json, os, re, shutil, signal, socket, subprocess, sys, time
sys.dont_write_bytecode = True
C = f"{os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config')}/onda/copias.json"; RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"; CASA = os.path.expanduser("~"); GUARDA = 90
FUERA = ("/.cache", "/.local/share/Trash", "/.local/share/Steam", "/.steam", "/.var/app/*/cache", "/.var/app/com.valvesoftware.Steam", "/.local/share/flatpak", "/.local/share/containers", "/.config/*/Cache", "/.config/*/Code Cache", "/.config/*/GPUCache", "node_modules", "/Descargas/*.iso", "*.parte", "*.part", "*.crdownload", "/.local/share/baloo", "/.wine/drive_c/windows")
# De Steam solo van las partidas: lo demas se vuelve a bajar
PARTIDAS = [x for b in ("/.local/share/Steam", "/.steam/debian-installation", "/.var/app/com.valvesoftware.Steam/.local/share/Steam") for x in (*(f"--include={p}/" for p in ("/".join(b.split("/")[:n]) for n in range(2, len(b.split("/")) + 1))), f"--include={b}/userdata/***", f"--include={b}/steamapps/", *(f"--include={b}/steamapps/compatdata{q}" for q in ("/", "/*/", "/*/pfx/", "/*/pfx/drive_c/", "/*/pfx/drive_c/users/", "/*/pfx/drive_c/users/steamuser/")), f"--exclude={b}/steamapps/compatdata/*/pfx/drive_c/users/steamuser/AppData/Local/Temp", f"--include={b}/steamapps/compatdata/*/pfx/drive_c/users/steamuser/***", f"--exclude={b}/**")] + ["--exclude=/.steam/*", "--exclude=/.var/app/com.valvesoftware.Steam/*", "--exclude=/.var/app/com.valvesoftware.Steam/.local/*", "--exclude=/.var/app/com.valvesoftware.Steam/.local/share/*"]
class Mal(Exception): pass
def dice(**o): print(json.dumps(o, ensure_ascii=False), flush=True)
def lee():
    try:
        with open(C, encoding="utf-8") as f: d = json.load(f); return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def escribe(d):
    os.makedirs(os.path.dirname(C), exist_ok=True)
    with open(C + ".n", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(C + ".n", C)
def bloques():
    """Los discos aparte: nunca el mismo aparato donde vive Onda, porque si ese se daña se pierde todo."""
    r = subprocess.run(["lsblk", "-J", "-b", "-o", "NAME,PATH,SIZE,FSTYPE,LABEL,UUID,MOUNTPOINT,TRAN,RM,MODEL,TYPE,RO"], capture_output=True, text=True, timeout=15).stdout; l = []
    def baja(x, padre):
        t = padre or x
        for h in x.get("children") or []: baja(h, t)
        if x.get("uuid") and x.get("fstype") and x["fstype"] not in ("swap", "crypto_LUKS", "LVM2_member", "squashfs", "iso9660"): l.append({"disco": t["name"], "fijo": t.get("tran") not in ("usb",) and not t.get("rm"), "uuid": x["uuid"], "donde": x.get("mountpoint"), "ruta": x["path"], "nombre": x.get("label") or t.get("model") or x["name"], "fs": x["fstype"], "pesa": x["size"], "ro": x.get("ro")})
    for x in json.loads(r or '{"blockdevices":[]}')["blockdevices"]: baja(x, None)
    mio = {b["disco"] for b in l if b["donde"] in ("/", "/home", "/boot", "/boot/efi")}
    return [b for b in l if b["disco"] not in mio and not b["ro"]]
def discos():
    v = []
    for b in bloques():
        if b["donde"] and os.access(b["donde"], os.W_OK): s = shutil.disk_usage(b["donde"]); v.append({**b, "libre": s.free, "total": s.total})
        elif not b["donde"]: v.append({**b, "libre": None, "total": int(b["pesa"])})
    return v
def sitio(d, monta=False):
    b = next((b for b in bloques() if b["uuid"] == d.get("uuid")), None)
    if not b: return None
    if not b["donde"] and monta: subprocess.run(["udisksctl", "mount", "-b", b["ruta"], "--no-user-interaction"], capture_output=True, timeout=40); b = next((x for x in bloques() if x["uuid"] == d["uuid"]), b)
    return b["donde"]
def carpeta(m): return f"{m}/Copias de Onda/{re.sub(r'[^A-Za-z0-9_.-]', '-', socket.gethostname())}"
def estado():
    d = lee()
    try: con = sitio(d) if d.get("uuid") else None
    except (OSError, ValueError, subprocess.TimeoutExpired): con = None
    try:
        with open(f"{RUN}/onda-copias.lock") as f: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); va = False
    except BlockingIOError: va = True
    except OSError: va = False
    return {**d, "conectado": bool(con), "carpeta": carpeta(con) if con else "", "va": va}


def ahora():
    d = lee()
    if not d.get("uuid"): raise Mal("Elige primero un disco")
    with open(f"{RUN}/onda-copias.lock", "w") as cierre:
        try: fcntl.flock(cierre, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise Mal("Ya hay una copia en marcha") from None
        m = sitio(d, True)
        if not m: raise Mal("Conecta el disco de las copias")
        if not os.access(m, os.W_OK): raise Mal("No puedo escribir en ese disco")
        a = carpeta(m); dia = f"{a}/Al día"; os.makedirs(dia, exist_ok=True); v = f"{a}/Versiones anteriores/{datetime.datetime.now():%Y-%m-%d %H.%M}"
        fs = subprocess.run(["findmnt", "-no", "FSTYPE", "-T", dia], capture_output=True, text=True).stdout.strip(); mio = fs in ("ext4", "btrfs", "xfs", "f2fs", "zfs")
        o = ["rsync", "-rt", "--delete", "--delete-excluded", "--backup", f"--backup-dir={v}", "--info=progress2,stats2", "--no-inc-recursive", "--partial-dir=.parcial", *(["-lpH"] if mio else ["--safe-links", "--modify-window=2"]), *PARTIDAS, *(f"--exclude={x}" for x in FUERA)]
        if fs in ("vfat", "msdos"): o.append("--max-size=4094M")
        if shutil.disk_usage(m).free < 200e6: limpia(a, 0)
        t0 = time.time(); dice(paso="Mirando qué cambió", va=0); p = subprocess.Popen(["ionice", "-c3", "nice", "-n", "15", *o, CASA + "/", dia + "/"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, env={**os.environ, "LC_ALL": "C.UTF-8"}); cola = ""; n = 0; ult = 0
        signal.signal(signal.SIGTERM, lambda *_: (p.terminate(), dice(error="Paré la copia. Lo que alcanzó a copiar queda"), os._exit(1)))
        while b := p.stdout.readline():      # con texto universal, los \r de avance llegan como renglones
            cola = b
            if (q := re.search(r"(\d+)%", b)) and time.time() - ult > .4: ult = time.time(); dice(paso="Copiando", va=int(q[1]) / 100)
            if q := re.search(r"Number of regular files transferred: ([\d,.]+)", b): n = int(re.sub(r"\D", "", q[1]))
        err = p.stderr.read(); c = p.wait()
        if c in (11, 12) and "No space" in err: limpia(a, 1); raise Mal("El disco de las copias se llenó. Quité versiones viejas; prueba otra vez")
        if c not in (0, 23, 24): raise Mal("La copia se cortó. ¿Se desconectó el disco?")       # 23 y 24: algun archivo cambio o no se dejo leer
        limpia(a, 0); d = lee(); d.update(ultima=time.time(), archivos=n, tardo=round(time.time() - t0), sin=len([x for x in err.splitlines() if "failed" in x or "denied" in x])); escribe(d); subprocess.run(["sync", "-f", dia]); dice(fin=True, archivos=n)
def limpia(a, sobra):
    """Versiones de mas de tres meses; si falta espacio, las mas viejas primero. La copia al dia no se toca."""
    b = f"{a}/Versiones anteriores"
    if not os.path.isdir(b): return
    l = sorted(x for x in os.listdir(b) if re.fullmatch(r"\d{4}-\d\d-\d\d \d\d\.\d\d", x))
    for i, x in enumerate(l):
        vieja = (datetime.datetime.now() - datetime.datetime.strptime(x, "%Y-%m-%d %H.%M")).days > GUARDA
        if vieja or i < sobra or shutil.disk_usage(b).free < 2e9 and i < len(l) - 1: shutil.rmtree(f"{b}/{x}", ignore_errors=True)
MES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
def versiones(r):
    """Las que hay de un archivo: la de la ultima copia (si es otra) y las que se guardaron cada vez que cambio."""
    r = os.path.realpath(os.path.expanduser(r)); d = lee()
    if not d.get("uuid"): raise Mal("Primero activa las copias en Defensa")
    m = sitio(d, True)
    if not m: raise Mal(f"Conecta el disco «{d['nombre']}» para ver sus versiones")
    if not r.startswith(CASA + "/"): return []
    rel = os.path.relpath(r, CASA); a = carpeta(m); v = []; b = f"{a}/Versiones anteriores"
    for x in [f"{a}/Al día/{rel}"] + ([f"{b}/{y}/{rel}" for y in sorted(os.listdir(b), reverse=True)] if os.path.isdir(b) else []):
        if not os.path.isfile(x): continue
        s = os.stat(x)
        if os.path.exists(r) and (t := os.stat(r)).st_size == s.st_size and abs(t.st_mtime - s.st_mtime) < 2: continue
        q = datetime.datetime.fromtimestamp(s.st_mtime); k = s.st_size; v.append({"r": x, "dice": f"{q.day} de {MES[q.month - 1]}{'' if q.year == datetime.date.today().year else f' de {q.year}'}, {q:%H:%M} ({f'{k / 1e6:.1f} MB'.replace('.', ',') if k > 1e6 else f'{max(1, k // 1000)} kB'})"})
    return v[:40]
def devuelve(x, r):
    """Pone la version vieja al lado de la de ahora: no pisa nada."""
    if not any(y["r"] == x for y in versiones(r)): raise Mal("Esa versión ya no está")
    b, e = os.path.splitext(os.path.realpath(r)); q = datetime.datetime.fromtimestamp(os.stat(x).st_mtime); k = 1
    while os.path.exists(f := f"{b} ({q.day} de {MES[q.month - 1]}{'' if k == 1 else f', {k}'}){e}"): k += 1
    shutil.copy2(x, f); return f
def busca():
    """Cada hora: si el disco esta puesto y ya paso un dia, copia."""
    d = lee()
    if not d.get("solas") or time.time() - d.get("ultima", 0) < 20 * 3600: return
    if not sitio(d, True):
        if time.time() - d.get("ultima", time.time()) > 14 * 86400 and time.time() - d.get("recordo", 0) > 7 * 86400:
            d["recordo"] = time.time(); escribe(d); subprocess.run(["notify-send", "-a", "Copias", "-i", "onda-defensa", "Hace días no guardo tus archivos", f"Conecta el disco «{d['nombre']}» y lo hago solo"])
        return
    ahora()
def main(a):
    if a == ["estado"]: return dice(**estado())
    if a == ["discos"]: return dice(l=discos())
    if len(a) == 2 and a[0] == "pon":
        b = next((b for b in bloques() if b["uuid"] == a[1]), None)
        if not b: raise Mal("Ese disco ya no está")
        d = lee(); d = {**({} if d.get("uuid") != b["uuid"] else d), "uuid": b["uuid"], "nombre": b["nombre"], "solas": True}; escribe(d); return dice(**estado())
    if len(a) == 2 and a[0] == "solas" and a[1] in ("si", "no"): escribe({**lee(), "solas": a[1] == "si"}); return dice(si=True)
    if len(a) == 2 and a[0] == "versiones": return dice(l=versiones(a[1]))
    if len(a) == 3 and a[0] == "devuelve": return dice(ruta=devuelve(a[1], a[2]))
    if a == ["olvida"]: os.path.exists(C) and os.unlink(C); return dice(si=True)
    if a == ["ahora"]: return ahora()
    if a == ["busca"]: return busca()
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Mal as e: dice(error=str(e)); sys.exit(1)
