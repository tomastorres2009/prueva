#!/usr/bin/python3 -I
"""La parte de administrador de windows.py: abre el disco de Windows, tambien con BitLocker, siempre solo para leer. La clave entra por la entrada y no se guarda.

windows_raiz.py mira NODO     que protege el disco y como empieza el identificador de su clave
windows_raiz.py abre NODO     la clave por la entrada si tiene BitLocker; contesta donde quedo
windows_raiz.py cierra NODO
"""
import json, os, pwd, re, subprocess, sys
AMB = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"}
class Mal(Exception): pass
def dice(**o): print(json.dumps(o, ensure_ascii=False), flush=True)
def corre(*o, entra=None, espera=180): return subprocess.run(o, input=entra, capture_output=True, text=True, errors="replace", timeout=espera, env=AMB)
def bloques():
    v = []
    def baja(x): v.append(x); [baja(h) for h in x.get("children") or []]
    for x in json.loads(corre("lsblk", "-J", "-b", "-o", "NAME,PATH,SIZE,FSTYPE,LABEL,MOUNTPOINT,TYPE").stdout or "{}").get("blockdevices", []): baja(x)
    return v
def busca(n):
    x = next((x for x in bloques() if x["path"] == n), None)
    if not x or x.get("type") not in ("part", "disk"): raise Mal("Ese disco ya no está")
    f = corre("blkid", "-p", "-o", "value", "-s", "TYPE", n).stdout.strip()      # se pregunta al disco: lsblk puede no haberse enterado todavia
    if f not in ("ntfs", "BitLocker"): raise Mal("Ese disco no es de Windows")
    return x, f
def candados(n):
    """Lo que dice el propio disco: los identificadores de sus claves de recuperacion (Microsoft muestra los primeros 8) y si ademas abre con contraseña."""
    r = corre("cryptsetup", "bitlkDump", n); ids = []; clave = pausa = False
    for p in re.split(r"\n\s*\d+: VMK", r.stdout)[1:]:
        g = re.search(r"GUID:\s*([0-9a-f]{8})", p, re.I); t = (re.search(r"Protection:\s*(.+)", p) or ["", ""])[1].lower()
        if "recovery" in t and g: ids.append(g[1].upper())
        elif "clear" in t: pausa = True
        elif "passphrase" in t or "password" in t: clave = True
    return {"ids": ids, "clave": clave, "pausa": pausa, "raro": r.stderr.strip()[-200:] if r.returncode else ""}
def arregla(k):
    """La clave como la espera BitLocker. La de recuperacion son 8 grupos de 6 numeros, y cada grupo es multiplo de 11: un numero mal copiado se nota aqui mismo, sin preguntarle al disco."""
    k = k.strip()
    if not k: raise Mal("Hace falta la clave de BitLocker")
    if re.search(r"[^\d\s\-\u2010-\u2015.,_]", k):
        if re.fullmatch(r"\{?[0-9A-Fa-f]{8}(-[0-9A-Fa-f-]*)?\}?", k): raise Mal("Ese es el identificador. La clave es la otra, la de 48 números")
        return k      # una contraseña de BitLocker
    d = re.sub(r"\D", "", k)
    if len(d) != 48: raise Mal(f"La clave tiene 48 números y ahí hay {len(d)}")
    g = [d[i:i + 6] for i in range(0, 48, 6)]; m = [f"{i + 1} ({x})" for i, x in enumerate(g) if int(x) % 11 or int(x) >= 720896]
    if m: raise Mal(("Hay un número mal en el grupo " if len(m) == 1 else "Hay números mal en los grupos ") + ", ".join(m))
    return "-".join(g)
def mapa(n): return "onda-windows-" + os.path.basename(n)
def abre(n, clave):
    x, f = busca(n); dentro = n
    if f == "BitLocker":
        h = next((h for h in x.get("children") or [] if h.get("type") == "crypt"), None); dentro = h["path"] if h else "/dev/mapper/" + mapa(n)
        if not h:
            clave = arregla(clave)
            r = corre("cryptsetup", "open", "--type", "bitlk", "--readonly", "--key-file=-", n, mapa(n), entra=clave)
            q = " ".join(l for l in r.stderr.splitlines() if not l.startswith("WARNING")).strip()
            if r.returncode and (not q or r.returncode == 2 or "No key available" in q):      # con una clave que no es, cryptsetup ni siquiera lo dice
                c = candados(n); raise Mal("Esa clave no abre este disco" + (". Busca la que tiene el identificador " + " o ".join(c["ids"]) if c["ids"] else ""))
            if r.returncode and re.search("partial|not supported|unsupported|state", q, re.I): raise Mal("BitLocker está a medias en Windows. Enciende Windows, espera a que termine de cifrar y vuelve a probar")
            if r.returncode: raise Mal("No pude abrir BitLocker: " + q[-120:])
    y = next((b.get("mountpoint") for b in bloques() if os.path.realpath(b["path"]) == os.path.realpath(dentro)), None)
    if y: return {"ruta": y}
    u = pwd.getpwuid(int(os.environ.get("PKEXEC_UID") or os.environ.get("SUDO_UID") or 0)); b = f"/run/media/{u.pw_name}"; y = f"{b}/Windows"; i = 2
    if not os.path.isdir(b): os.makedirs(b, mode=0o700); os.chown(b, u.pw_uid, u.pw_gid)
    while os.path.ismount(y) or os.path.islink(y) or os.path.exists(y) and (not os.path.isdir(y) or os.listdir(y)): y = f"{b}/Windows {i}"; i += 1
    os.makedirs(y, mode=0o700, exist_ok=True); o = f"ro,nosuid,nodev,noexec,uid={u.pw_uid},gid={u.pw_gid}"; e = ""
    # Windows casi nunca se apaga del todo (inicio rapido): para leer no importa, pero cada programa lo pide a su manera
    for t, m in (("ntfs3", o + ",umask=0077"), ("ntfs3", o + ",umask=0077,force"), ("ntfs-3g", o + ",umask=0077"), ("ntfs-3g", o + ",umask=0077,norecover")):
        r = corre("mount", "-t", t, "-o", m, dentro, y)
        if not r.returncode: return {"ruta": y}
        e += r.stderr
    os.rmdir(y); cierra(n); print(e, file=sys.stderr)
    raise Mal("Windows quedó en pausa. Enciéndelo, y en el menú elige Reiniciar en vez de Apagar" if re.search("hibern|unclean|dirty", e, re.I) else "Abrí el disco pero no pude leer lo que tiene")
def cierra(n):
    x, _ = busca(n)
    for h in [x] + (x.get("children") or []):
        if (h.get("mountpoint") or "").startswith("/run/media/"): corre("umount", h["mountpoint"]); os.path.isdir(h["mountpoint"]) and not os.path.ismount(h["mountpoint"]) and os.rmdir(h["mountpoint"])
    if os.path.exists("/dev/mapper/" + mapa(n)): corre("cryptsetup", "close", mapa(n))
    return {"si": True}
def main(a):
    if os.getuid(): raise Mal("Esto lo abre Ajustes")
    if len(a) != 2 or not re.fullmatch(r"/dev/[a-z0-9]+", a[1]): print(__doc__); return 2
    if a[0] == "mira": x, f = busca(a[1]); dice(**(candados(a[1]) if f == "BitLocker" else {"ids": []}), abierto=bool(x.get("children")))
    elif a[0] == "abre": dice(**abre(a[1], "" if sys.stdin.isatty() else sys.stdin.read(400).strip("\r\n")))
    elif a[0] == "cierra": dice(**cierra(a[1]))
    else: print(__doc__); return 2
    return 0
if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Mal as e: dice(error=str(e)); sys.exit(1)
    except subprocess.TimeoutExpired: dice(error="El disco no contestó a tiempo"); sys.exit(1)
