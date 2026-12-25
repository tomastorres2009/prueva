#!/usr/bin/python3 -I
"""Quedarme solo con Onda: borra Windows y la copia de arranque de este disco, y deja todo el espacio para Onda.

solo.py mira                 que hay en el disco; no cambia nada
solo.py hazlo BORRAR N,N,..  borra esas particiones (los numeros salen de «mira»). No se puede deshacer
solo.py mudanza              al encender: pasa las carpetas personales al espacio nuevo
Nunca toca el disco de otra manera: ni la particion de Onda, ni la de arranque, ni lo que no este en la lista.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
MS, RES, WRE, ESP = "ebd0a0a2-b9e5-4433-87c0-68b6b72699c7", "e3c9e316-0b5c-4db8-817d-f92df00215ae", "de94bba4-06d1-4d40-a16a-bfd50179d6ac", "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
D = "/var/lib/onda/solo"; ET = "onda-datos"; AMB = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"}; GB = 1e9
SIRVE = r"/dev/(nvme\d+n\d+p\d+|mmcblk\d+p\d+|[sv]d[a-z]+\d+)"; CASA = "933ac7e1-2eb4-4f13-b844-0e14e2aef915"
AJENAS = ["ntfs", "exfat", "vfat"]
class Mal(Exception): pass
def dice(**o): print(json.dumps(o, ensure_ascii=False), flush=True)
def corre(*o, entra=None, espera=900, puede=False):
    r = subprocess.run(o, input=entra, capture_output=True, text=True, timeout=espera, env=AMB)
    if r.returncode and not puede: raise Mal(f"No pude con {os.path.basename(o[0])}: {(r.stderr or r.stdout).strip()[-200:]}")
    return r
def raiz():
    f = json.loads(corre("findmnt", "-J", "-o", "SOURCE,FSTYPE", "/").stdout)["filesystems"][0]; return f["source"], f["fstype"]
def partes():
    r, fs = raiz()
    if fs != "ext4" or not re.fullmatch(SIRVE, r): raise Mal("Este disco está armado de una forma que no sé agrandar sin riesgo")
    disco = "/dev/" + corre("lsblk", "-no", "PKNAME", r).stdout.strip(); t = json.loads(corre("sfdisk", "-J", disco).stdout)["partitiontable"]
    if t["label"] != "gpt": raise Mal("Este disco usa una tabla vieja que no sé cambiar sin riesgo")
    sec = t.get("sectorsize", 512); info = {x["path"]: x for x in json.loads(corre("lsblk", "-J", "-b", "-l", "-o", "PATH,FSTYPE,LABEL,SIZE,MOUNTPOINTS,UUID", disco).stdout)["blockdevices"]}; l = []
    for p in t["partitions"]:
        i = info.get(p["node"], {}); l.append({"n": int(re.search(r"(\d+)$", p["node"])[1]), "ruta": p["node"], "ini": p["start"], "fin": p["start"] + p["size"] - 1, "pesa": p["size"] * sec, "tipo": p["type"].lower(), "fs": i.get("fstype") or corre("blkid", "-p", "-s", "TYPE", "-o", "value", p["node"], puede=True, espera=20).stdout.strip(), "nombre": i.get("label") or p.get("name") or "", "donde": [m for m in i.get("mountpoints") or [] if m], "raiz": p["node"] == r})
    return disco, sec, t, sorted(l, key=lambda x: x["ini"])
def mirando(p):
    """Que es. Se abre solo para leer."""
    if p["nombre"] in ("ONDA-ARR", "ONDA-VIVO"): return "copia", "La copia para instalar"
    if p["tipo"] == RES: return "windows", "Reservada de Windows"
    if p["tipo"] == WRE: return "windows", "Recuperación de Windows"
    if p["tipo"] != MS: return "", ""
    if p["fs"] == "BitLocker": return "cifrada", "Windows, cifrado con BitLocker"
    if p["fs"] not in AJENAS: return "", ""
    t = p["donde"][0] if p["donde"] else tempfile.mkdtemp(prefix="onda-mira-")
    try:
        if not p["donde"] and corre("mount", "-o", "ro", p["ruta"], t, puede=True, espera=40).returncode and corre("mount", "-t", "ntfs3", "-o", "ro,force", p["ruta"], t, puede=True, espera=40).returncode: return "datos", "No la pude abrir para mirar"
        try:
            if os.path.isdir(f"{t}/Windows/System32"):
                g = [u for u in os.listdir(f"{t}/Users") if u not in ("Public", "Default", "Default User", "All Users", "desktop.ini")] if os.path.isdir(f"{t}/Users") else []; return "windows", "Windows" + (f", con las carpetas de {', '.join(g[:3])}" if g else "")
            return "datos", "Tiene archivos tuyos"
        finally: p["donde"] or corre("umount", t, puede=True)
    finally: p["donde"] or os.rmdir(t)
def encendidas():
    r = corre("journalctl", "--list-boots", "-q", puede=True).stdout; return len([x for x in r.splitlines() if x.strip()])
def mira():
    if os.path.exists("/run/live"): raise Mal("Primero instala Onda en el disco")
    disco, sec, t, l = partes(); v = []
    for p in l:
        que, texto = mirando(p) if not p["raiz"] and p["tipo"] != ESP else ("", "")
        if que: v.append({"n": p["n"], "que": que, "nombre": p["nombre"], "texto": texto, "pesa": p["pesa"], "marca": que != "datos"})
    return {"l": v, "hay": any(x["que"] in ("windows", "cifrada") for x in v), "encendidas": encendidas(), "disco": disco, "a_medias": os.path.exists(f"{D}/mudanza")}


def hazlo(nums):
    if not os.path.isdir("/sys/firmware/efi"): raise Mal("Esta PC arranca a la antigua y aquí no lo sé hacer sin riesgo")
    if any(open(f"/sys/class/power_supply/{x}/online").read().strip() == "0" for x in (os.listdir("/sys/class/power_supply") if os.path.isdir("/sys/class/power_supply") else []) if os.path.exists(f"/sys/class/power_supply/{x}/online")): raise Mal("Conecta el cargador antes de empezar")
    m = mira(); ok = {x["n"]: x for x in m["l"]}; disco, sec, t, l = partes()
    if not nums or any(n not in ok for n in nums): raise Mal("El disco cambió desde que lo miraste. Vuelve a abrir esta página")
    if m["encendidas"] < 3: raise Mal("Usa Onda unos días antes: falta que prenda bien al menos tres veces")
    os.makedirs(D, mode=0o700, exist_ok=True); dice(paso="Guardando cómo estaba el disco", va=.05); 
    with open(f"{D}/tabla-{int(time.time())}.sfdisk", "w") as f: f.write(corre("sfdisk", "--dump", disco).stdout)
    # Primero el arranque: si algo se corta despues, Onda ya prende sola
    dice(paso="Asegurando que Onda prenda sola", va=.1); 
    b = next((x for x in sorted(os.listdir("/boot/efi/EFI")) if x.lower() not in ("boot", "microsoft") and os.path.exists(f"/boot/efi/EFI/{x}/grubx64.efi")), None)
    if not b: raise Mal("No encontré el arranque de Onda")
    corre("grub-install", "--target=x86_64-efi", f"--bootloader-id={b}", "--force-extra-removable", "--recheck")
    for p in [p for p in l if p["n"] in nums]:
        for d in p["donde"]:
            if corre("umount", d, puede=True).returncode: raise Mal(f"Cierra lo que esté usando «{p['nombre'] or p['ruta']}» y vuelve a intentar")
    dice(paso="Borrando lo que elegiste", va=.25)
    for p in [p for p in l if p["n"] in nums]:
        corre("wipefs", "-aq", p["ruta"], puede=True); corre("sfdisk", "-q", "--no-reread", "--force", "--delete", disco, str(p["n"])); corre("partx", "-d", "--nr", str(p["n"]), disco, puede=True)
    disco, sec, t, l = partes()
    if any(p["n"] in nums for p in l): raise Mal("El disco no se dejó cambiar. No se borró todo")
    dice(paso="Agrandando Onda", va=.4); yo = next(p for p in l if p["raiz"]); sig = min((p["ini"] for p in l if p["ini"] > yo["fin"]), default=t["lastlba"] + 1)
    alin = (1 << 20) // sec
    if sig - 1 - yo["fin"] > 2 * alin:
        nuevo = (sig // alin) * alin - yo["ini"]; corre("sfdisk", "-q", "--no-reread", "--force", "-N", str(yo["n"]), disco, entra=f",{nuevo}\n"); corre("partx", "-u", "--nr", str(yo["n"]), disco); corre("resize2fs", yo["ruta"])
    # Lo que quedo a la izquierda de Onda no se le puede pegar en caliente: ahi van las carpetas personales
    disco, sec, t, l = partes(); huecos = []; a = t["firstlba"]
    for p in l + [{"ini": t["lastlba"] + 1, "fin": 0}]: huecos.append((p["ini"] - a, a)); a = p["fin"] + 1
    largo, ini = max(huecos); ini = -(-ini // alin) * alin
    aparte = corre("findmnt", "-no", "SOURCE", "/home", puede=True).stdout.strip() != ""        # ya vive en otra particion: el espacio queda libre para la persona
    if largo * sec > 20 * GB and not aparte:
        dice(paso="Preparando el espacio nuevo", va=.6); fin = ini + ((largo - alin) // alin) * alin - 1; n = next(i for i in range(1, 128) if i not in {p["n"] for p in l})
        corre("sfdisk", "-q", "--no-reread", "--force", "-N", str(n), disco, entra=f"start={ini},size={fin - ini + 1},type={CASA},name={ET}\n"); corre("partx", "-a", "--nr", str(n), disco, puede=True); corre("udevadm", "settle", puede=True)
        nueva = next((p for p in partes()[3] if p["n"] == n), None)
        if not nueva or nueva["ini"] != ini or nueva["fs"] or not os.path.exists(nueva["ruta"]): raise Mal("El espacio nuevo no apareció. Reinicia y vuelve a abrir esta página")
        corre("mkfs.ext4", "-q", "-L", ET, "-m", "1", nueva["ruta"]); u = corre("blkid", "-s", "UUID", "-o", "value", nueva["ruta"]).stdout.strip()
        with open(f"{D}/mudanza", "w") as f: f.write(u)
        corre("systemctl", "enable", "onda-mudanza.service")
    dice(paso="Quitando el arranque de Windows", va=.85)
    for x in re.finditer(r"^Boot([0-9A-F]{4})\*? (?:Windows Boot Manager|Onda sin USB)", corre("efibootmgr", puede=True).stdout, re.M): corre("efibootmgr", "-q", "-b", x[1], "-B", puede=True)
    if any(ok[n]["que"] in ("windows", "cifrada") for n in nums) and os.path.isdir("/boot/efi/EFI/Microsoft"): shutil.rmtree("/boot/efi/EFI/Microsoft", ignore_errors=True)
    corre("update-grub", puede=True); dice(fin=True, reinicia=os.path.exists(f"{D}/mudanza"))


def mudanza():
    """Antes de que alguien entre. Copia, compara y solo entonces cambia; lo viejo se borra en el encendido siguiente."""
    if os.path.exists(f"{D}/vieja") and corre("findmnt", "-no", "LABEL", "/home", puede=True).stdout.strip() == ET:
        if os.path.isdir("/home-antes"): shutil.rmtree("/home-antes")
        os.unlink(f"{D}/vieja"); corre("systemctl", "disable", "onda-mudanza.service", puede=True); return
    if not os.path.exists(f"{D}/mudanza"): return
    if os.path.isdir("/home-antes") and not corre("findmnt", "-no", "SOURCE", "/home", puede=True).stdout.strip():      # se corto justo en el cambio: lo bueno es lo de antes
        if os.path.isdir("/home"): os.rmdir("/home")       # solo si esta vacia; si no, se detiene sin tocar nada
        os.rename("/home-antes", "/home")
    if not os.listdir("/home"): raise Mal("No encuentro las carpetas personales. No moví nada")
    with open(f"{D}/mudanza") as f: u = f.read().strip()
    if not re.fullmatch(r"[0-9a-f-]{36}", u): raise Mal("No sé a dónde mudar")
    avisa = lambda t: corre("plymouth", "display-message", f"--text={t}", puede=True); T = "/run/onda-mudanza"; os.makedirs(T, exist_ok=True); corre("mount", f"UUID={u}", T)
    try:
        avisa("Pasando tus archivos al espacio nuevo. No apagues la PC"); corre("rsync", "-aHAXS", "--numeric-ids", "--delete", "--exclude=/lost+found", "/home/", T + "/", espera=6 * 3600)
        if corre("rsync", "-aHAXSni", "--numeric-ids", "--delete", "--exclude=/lost+found", "/home/", T + "/", espera=3600).stdout.strip(): raise Mal("La copia no quedó igual. Todo sigue donde estaba")
        corre("sync")
    finally: corre("umount", T, puede=True)
    with open("/etc/fstab") as f: s = f.read()
    if u not in s:
        with open("/etc/fstab.onda", "w") as f: f.write(s.rstrip("\n") + f"\nUUID={u} /home ext4 defaults,noatime 0 2\n"); f.flush(); os.fsync(f.fileno())
        os.chmod("/etc/fstab.onda", 0o644); os.rename("/home", "/home-antes"); os.mkdir("/home", 0o755); os.replace("/etc/fstab.onda", "/etc/fstab")
    corre("systemctl", "daemon-reload", puede=True); corre("mount", "/home"); os.rename(f"{D}/mudanza", f"{D}/vieja")
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if os.geteuid(): raise Mal("Hace falta permiso de administrador")
        if a == ["mira"]: dice(**mira())
        elif len(a) == 3 and a[:2] == ["hazlo", "BORRAR"] and re.fullmatch(r"\d+(,\d+)*", a[2]): hazlo([int(x) for x in a[2].split(",")])
        elif a == ["mudanza"]: mudanza()
        else: print(__doc__); sys.exit(2)
    except Mal as e: dice(error=str(e)); sys.exit(1)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as e: dice(error="Algo no salió como esperaba y me detuve", detalle=f"{type(e).__name__}: {e}"[:300]); sys.exit(1)
