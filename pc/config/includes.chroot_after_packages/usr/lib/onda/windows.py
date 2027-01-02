#!/usr/bin/python3 -I
"""Trae lo tuyo desde el Windows de este mismo equipo. Solo lee: en Windows no se cambia nada.

windows.py discos | personas RUTA | mira CARPETA | trae CARPETA cosa,cosa      (abrir el disco es de windows_raiz.py)
"""
import glob, json, os, re, shutil, sqlite3, subprocess, sys, time
C = os.path.expanduser("~")
# Con OneDrive, Windows se lleva Documentos, Imágenes y Escritorio adentro de su carpeta, con el nombre en el idioma del equipo y a veces con el del colegio o la empresa («OneDrive - Colegio»)
COSAS = {"documentos": ("Documentos", ["Documents"], ["Documents", "Documentos"], "DOCUMENTS"), "imagenes": ("Imágenes", ["Pictures"], ["Pictures", "Imágenes"], "PICTURES"), "videos": ("Videos", ["Videos"], ["Videos", "Vídeos"], "VIDEOS"),
         "musica": ("Música", ["Music"], ["Music", "Música"], "MUSIC"), "descargas": ("Descargas", ["Downloads"], [], "DOWNLOAD"), "escritorio": ("Escritorio", ["Desktop"], ["Desktop", "Escritorio"], "DESKTOP")}
NAV = {"Chrome": "AppData/Local/Google/Chrome/User Data", "Edge": "AppData/Local/Microsoft/Edge/User Data", "Brave": "AppData/Local/BraveSoftware/Brave-Browser/User Data", "Opera": "AppData/Roaming/Opera Software"}
class Mal(Exception): pass
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def discos():
    """Los discos de Windows (sin la columna NAME, lsblk no dice que hay adentro de que). Uno con BitLocker ya abierto tiene el de verdad adentro: se cuenta una sola vez."""
    r = json.loads(subprocess.run(["lsblk", "-J", "-b", "-o", "NAME,PATH,SIZE,FSTYPE,LABEL,MOUNTPOINT,PARTTYPENAME"], capture_output=True, text=True, timeout=15).stdout or "{}"); v = []
    def baja(x):
        h = x.get("children") or []; f = x.get("fstype")
        if f in ("ntfs", "BitLocker") and int(x["size"]) > 8e9 and "recovery" not in (x.get("parttypename") or "").lower():
            d = h[0] if f == "BitLocker" and h else x
            v.append({"nodo": x["path"], "nombre": "Windows" if d.get("fstype") == "BitLocker" else d.get("label") or "Windows", "pesa": int(x["size"]), "cerrado": f == "BitLocker" and not h, "ruta": d.get("mountpoint") or ""})
        elif f != "BitLocker": [baja(y) for y in h]
    [baja(x) for x in r.get("blockdevices", [])]; return v
def personas(y):
    """De quien hay carpetas en un Windows ya abierto (lo abre windows_raiz.py, que es quien tiene permiso)."""
    y = os.path.realpath(y)
    u = [{"nombre": os.path.basename(x), "carpeta": x} for x in sorted(glob.glob(glob.escape(y) + "/Users/*")) if os.path.isdir(x) and not os.path.islink(x) and os.path.basename(x) not in ("Public", "Default", "Default User", "All Users", "defaultuser0") and any(os.path.exists(f"{x}/{k}") for k in ("NTUSER.DAT", "Desktop", "Documents"))]
    if not u: raise Mal("En ese disco no hay carpetas de personas")
    return {"ruta": y, "personas": u}
def pesa(r):
    t = n = 0
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if not os.path.islink(f"{d}/{x}")]
        for f in fs:
            try: s = os.lstat(f"{d}/{f}")
            except OSError: continue
            if f.lower() not in ("desktop.ini", "thumbs.db"): t += s.st_size; n += 1
    return t, n
def lados(c, k):
    q = [f"{c}/{x}" for x in COSAS[k][1]] + [f"{o}/{x}" for o in sorted(glob.glob(glob.escape(c) + "/OneDrive*")) for x in COSAS[k][2]]
    return [x for x in q if os.path.isdir(x) and not os.path.islink(x)]
def favoritos(c):
    v = []
    for n, b in NAV.items():
        for f in glob.glob(glob.escape(f"{c}/{b}") + "/*/Bookmarks"):
            try:
                with open(f, encoding="utf-8") as g: d = json.load(g)["roots"]
            except (OSError, ValueError, KeyError): continue
            k = json.dumps(d).count('"type": "url"')
            if k: v.append((n, f, k))
    return v
def mira(c):
    v = [{"id": k, "dice": COSAS[k][0], "pesa": sum(p[0] for p in q), "n": sum(p[1] for p in q)} for k in COSAS if (q := [pesa(x) for x in lados(c, k)]) and sum(p[1] for p in q)]
    if f := favoritos(c): v.append({"id": "favoritos", "dice": "Favoritos de " + " y ".join(dict.fromkeys(x[0] for x in f)), "pesa": 0, "n": sum(x[2] for x in f)})
    r = glob.glob(glob.escape(c) + "/AppData/Local/Microsoft/Windows/Fonts/*.[to]tf")
    if r: v.append({"id": "letras", "dice": "Tipos de letra", "pesa": sum(map(os.path.getsize, r)), "n": len(r)})
    return {"l": v, "libre": shutil.disk_usage(C).free}
def pone_favoritos(c):
    """Entran a Chrome y a Firefox en un archivo que los dos saben importar, y directo a Chrome si aun no tiene favoritos."""
    import html
    def nodo(x, s=""):
        if x.get("type") == "url": return f'{s}<DT><A HREF="{html.escape(x.get("url", ""))}">{html.escape(x.get("name", ""))}</A>\n'
        return f'{s}<DT><H3>{html.escape(x.get("name", ""))}</H3>\n{s}<DL><p>\n' + "".join(nodo(y, s + "  ") for y in x.get("children", [])) + f"{s}</DL><p>\n"
    t = "<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<META HTTP-EQUIV=\"Content-Type\" CONTENT=\"text/html; charset=UTF-8\">\n<TITLE>Bookmarks</TITLE>\n<H1>Bookmarks</H1>\n<DL><p>\n"; l = favoritos(c)
    for n, f, _ in l:
        with open(f, encoding="utf-8") as g: r = json.load(g)["roots"]
        t += nodo({"name": f"{n} de Windows", "children": [y for x in r.values() if isinstance(x, dict) for y in x.get("children", [])]})
    a = f"{xdg('DOCUMENTS')}/Favoritos de Windows.html"
    with open(a, "w", encoding="utf-8") as g: g.write(t + "</DL><p>\n")
    d = C + "/.config/google-chrome/Default"; b = max((x for x in l), key=lambda x: x[2])
    if not os.path.exists(d + "/Bookmarks") and subprocess.run(["pgrep", "-x", "chrome"], capture_output=True).returncode:
        os.makedirs(d, exist_ok=True)
        with open(b[1], encoding="utf-8") as g: j = json.load(g)
        j.pop("checksum", None); j.pop("sync_metadata", None)
        with open(d + "/Bookmarks", "w", encoding="utf-8") as g: json.dump(j, g, ensure_ascii=False)
        return "Los favoritos ya están en Chrome"
    return "Los favoritos quedaron en Documentos. En Chrome: Favoritos, Importar"
def xdg(k): return subprocess.run(["xdg-user-dir", k], capture_output=True, text=True, timeout=5).stdout.strip() or C
def trae(c, cosas):
    m = {x["id"]: x for x in mira(c)["l"]}; q = [k for k in cosas if k in m]; total = sum(m[k]["pesa"] for k in q); hecho = 0; nota = []; sin = 0
    libre = shutil.disk_usage(C).free
    if total > libre - min(5e9, libre * .1): raise Mal("No cabe todo. Quita algo de la lista")
    for k in q:
        if k == "favoritos": nota.append(pone_favoritos(c)); continue
        if k == "letras": a = C + "/.local/share/fonts/Windows"; os.makedirs(a, exist_ok=True); [shutil.copy2(f, a) for f in glob.glob(glob.escape(c) + "/AppData/Local/Microsoft/Windows/Fonts/*.[to]tf")]; subprocess.Popen(["fc-cache", "-f"]); continue
        for x in lados(c, k):
            a = xdg(COSAS[k][3]) + ("/De Windows" if k == "escritorio" else ""); os.makedirs(a, exist_ok=True)
            p = subprocess.Popen(["rsync", "-rt", "--no-links", "--ignore-existing", "--exclude=desktop.ini", "--exclude=Thumbs.db", "--exclude=*.lnk", "--exclude=My Music", "--exclude=My Pictures", "--exclude=My Videos", "--info=progress2", "--no-inc-recursive", x + "/", a + "/"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); u = 0; b = 0
            for l in p.stdout:
                if (g := re.match(r"\s*([\d.,]+)\s+\d+%", l)):
                    b = int(re.sub(r"\D", "", g[1]))
                    if time.time() - u > .4: u = time.time(); dice(paso=COSAS[k][0], va=min(.999, (hecho + b) / max(1, total)))
            sin += p.wait() not in (0, 24); hecho += b
    dice(fin=True, nota=". ".join(nota), ojo="Algunos archivos no se dejaron leer" if sin else "")
def main(a):
    if a == ["discos"]: return dice(l=discos())
    if len(a) == 2 and a[0] == "personas": return dice(**personas(a[1]))
    if len(a) >= 2 and a[0] in ("mira", "trae"):
        c = os.path.realpath(a[1])
        if not re.fullmatch(r"/(run/media|media|mnt)/.+/Users/[^/]+", c) or not os.path.isdir(c): raise Mal("Esa carpeta no es de Windows")
        if a[0] == "mira": return dice(**mira(c))
        if len(a) == 3: return trae(c, a[2].split(","))
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Mal as e: dice(error=str(e)); sys.exit(1)
