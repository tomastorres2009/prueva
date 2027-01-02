#!/usr/bin/python3 -I
"""Instalar, quitar y poner al dia programas contando de verdad como va. Cada renglon es un JSON: {"paso", "va": 0 a 1} ... {"fin": true} o {"error"}.

Como la persona:
  instala.py mira deb RUTA            que trae ese archivo, sin instalar nada
  instala.py mira todo                que hay para poner al dia
  instala.py flatpak ID | quita-flatpak ID | al-dia-flatpak
  instala.py programas                lo que esta instalado y se puede quitar
Con permisos (pkexec):
  instala.py oficial chrome|code|claude   desde el servidor de su dueño: no vienen en la descarga de Onda porque no se pueden repartir
  instala.py deb RUTA SUMA | apt PAQUETE... | quita PAQUETE | al-dia | busca
"""
import errno, fcntl, glob, hashlib, json, os, pty, re, shutil, struct, subprocess, sys, tempfile, termios
ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8", "DEBIAN_FRONTEND": "noninteractive", "HOME": os.environ.get("HOME", "/root")}
PAQ = r"[a-z0-9][a-z0-9+.-]{1,100}(?::(?:amd64|i386))?"


class Mal(Exception): pass
def di(**k): print(json.dumps(k, ensure_ascii=False), flush=True)
def sale(*o): return subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, env=ENV).stdout.strip()
def suma(r):
    h = hashlib.sha256()
    with open(r, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def claro(t):
    """Lo que dijo apt, en palabras de la gente"""
    for b, d in (("Could not resolve|Temporary failure|Unable to connect|Network is unreachable|Connection timed out|Failed to fetch", "No hay internet, o el servidor no contesta"), ("No space left|enough free space", "No queda espacio en el disco"),
                 ("unmet dependencies|held broken packages|but it is not (going to be )?install", "Le faltan piezas que no están para esta versión de Onda"), ("Could not get lock|is another process", "Otro programa está instalando algo. Espera un momento"),
                 ("architecture .* does not match|wrong architecture", "Ese programa es para otro tipo de procesador"), ("Unable to locate package", "No encontré ese programa"), ("Packages need to be removed|would be removed", "Para ponerlo habría que quitar otros programas, así que no toqué nada")):
        if re.search(b, t, re.I): return d
    return "No se pudo. No cambié nada más"


def apt(*o, baja=0.7, desde=0.0, hasta=1.0):
    """apt-get avisa por un cable aparte: dlstatus mientras baja, pmstatus mientras instala"""
    l, e = os.pipe(); o = ["apt-get", "-y", "-o", "DPkg::Lock::Timeout=180", "-o", f"APT::Status-Fd={e}", "-o", "Dpkg::Use-Pty=0", "-o", "Dpkg::Options::=--force-confold", *o]
    with tempfile.TemporaryFile("w+") as log:
        p = subprocess.Popen(o, stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=ENV, pass_fds=(e,)); os.close(e); ult = ("", -1); bajo = False
        with os.fdopen(l, errors="replace") as f:
            for r in f:
                c = r.strip().split(":", 3)
                if len(c) < 3: continue
                try: v = float(c[2]) / 100
                except ValueError: continue
                if c[0] == "dlstatus": bajo = True; paso, va = "Descargando", v * baja
                elif c[0] == "pmstatus": paso, va = "Instalando", (baja + v * (1 - baja)) if bajo else v
                else: continue
                va = round(desde + va * (hasta - desde), 3)
                if (paso, va) != ult: di(paso=paso, va=va); ult = (paso, va)
        p.wait(); log.seek(0); t = log.read()
    with open("/var/log/onda-instala.log", "a") as f: f.write(" ".join(o) + "\n" + t[-20000:] + "\n")
    if p.returncode: raise Mal(claro(t))
    return t


# De quien es cada uno: su llave (y las unicas huellas que se aceptan), su servidor y su paquete
OFICIALES = {
    "chrome": ("https://dl.google.com/linux/linux_signing_key.pub", ("EB4C1BFD4F042F6DDDCCEC917721F63BD38B4796",), "google.asc", "google-chrome.list", "https://dl.google.com/linux/chrome/deb/ stable main", "google-chrome-stable"),
    "code": ("https://packages.microsoft.com/keys/microsoft.asc", ("BC528686B50D79E339D3721CEB3E94ADBE1229CF",), "microsoft.asc", "vscode.list", "https://packages.microsoft.com/repos/code stable main", "code"),
    "claude": ("https://downloads.claude.ai/claude-desktop/key.asc", ("31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE",), "claude-desktop-archive-keyring.asc", "claude-desktop.list", "https://downloads.claude.ai/claude-desktop/apt/stable stable main", "claude-desktop"),
}
def oficial(q):
    u, huellas, llave, lista, de, paq = OFICIALES[q]; k = "/usr/share/keyrings/" + llave; f = "/etc/apt/sources.list.d/" + lista; nueva = not os.path.exists(f)
    di(paso="Buscando en su sitio oficial", va=0); t = subprocess.run(["curl", "-fsSL", "--proto", "=https", "--retry", "3", "-m", "60", u], stdin=subprocess.DEVNULL, capture_output=True, env=ENV)
    if t.returncode: raise Mal("No hay internet, o su servidor no contesta")
    v = subprocess.run(["gpg", "--show-keys", "--with-colons"], input=t.stdout, capture_output=True, env=ENV).stdout.decode(errors="replace")
    if not any(h in re.findall(r"(?m)^fpr:+([0-9A-F]{40}):", v) for h in huellas): raise Mal("La firma de ese programa cambió. No instalé nada")
    with open(k, "wb") as w: w.write(t.stdout)
    with open(f, "w") as w: w.write(f"deb [arch=amd64 signed-by={k}] {de}\n")
    os.chmod(k, 0o644)
    try:
        apt("-o", "Dir::Etc::sourcelist=" + f, "-o", "Dir::Etc::sourceparts=-", "-o", "APT::Get::List-Cleanup=0", "update", baja=1, hasta=0.08); apt("--no-remove", "install", paq, desde=0.08)
    except Mal:
        if nueva and not abre(paq): os.unlink(f)
        raise
    # Chrome y Code agregan por su cuenta una segunda fuente: se deja una sola
    for x in ("code.list", "google-chrome.sources", "vscode.sources", "google-chrome.list"):
        x = "/etc/apt/sources.list.d/" + x
        if x != f and os.path.exists(x) and q in ("chrome", "code") and ("chrome" in x) == (q == "chrome"): os.unlink(x)
    a = abre(paq)
    # Traen su propio lector de letras: sin la lista hecha, la primera vez tardan medio minuto en abrir
    if q == "chrome" and not [x for x in os.listdir("/var/cache/fontconfig") if re.search(r"cache-1\d$", x)]:
        di(paso="Preparando las letras", va=0.98); d = tempfile.mkdtemp(prefix="letras-")
        try: subprocess.run(["timeout", "120", "/usr/bin/google-chrome-stable", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-first-run", "--user-data-dir=" + d, "--dump-dom", "data:text/html,<p>Onda"], stdin=subprocess.DEVNULL, capture_output=True, env={**ENV, "HOME": d, "XDG_CACHE_HOME": d})
        finally: shutil.rmtree(d, ignore_errors=True)
    return a


def ficha(r):
    if not os.path.isfile(r): raise Mal("No encuentro ese archivo")
    c = {}
    for k in ("Package", "Version", "Architecture", "Maintainer", "Installed-Size", "Homepage", "Description"):
        p = subprocess.run(["dpkg-deb", "-f", r, k], stdin=subprocess.DEVNULL, capture_output=True, text=True, env=ENV)
        if p.returncode: raise Mal("Ese archivo está dañado o no es un programa")
        c[k] = p.stdout.strip()
    n = c["Package"]
    if not re.fullmatch(PAQ, n): raise Mal("Ese archivo no es un programa")
    lista = sale("dpkg-deb", "-c", r); d = re.findall(r"\./(usr/share/applications/[^\s]+\.desktop)$", lista, re.M); ic = ""
    nombre = n; sub = c["Description"].splitlines()[0] if c["Description"] else ""
    if d:
        q = subprocess.Popen(["dpkg-deb", "--fsys-tarfile", r], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=ENV); t = subprocess.run(["tar", "-xO", "./" + d[0]], stdin=q.stdout, capture_output=True, text=True, errors="replace", env=ENV).stdout; q.stdout.close(); q.wait()
        g = lambda k: (m := re.search(rf"(?m)^{re.escape(k)}=(.+)$", t)) and m[1].strip() or ""
        nombre = g("Name[es]") or g("Name") or n; sub = g("Comment[es]") or g("Comment") or sub; ic = g("Icon")
    ya = sale("dpkg-query", "-W", "-f=${db:Status-Status} ${Version}", n).split(" ")
    s = subprocess.run(["apt-get", "-s", "-o", "Debug::NoLocking=1", "install", "./" + os.path.basename(r)], cwd=os.path.dirname(os.path.abspath(r)), stdin=subprocess.DEVNULL, capture_output=True, text=True, env=ENV); t = s.stdout + s.stderr
    return {"paquete": n, "dice": nombre, "sub": sub, "icono": ic, "version": c["Version"], "de": re.sub(r"\s*<.*", "", c["Maintainer"]), "pagina": c["Homepage"], "pesa": int(c["Installed-Size"] or 0) * 1024, "archivo": os.path.getsize(r), "suma": suma(r),
            "tiene": ya[1] if ya[0] == "installed" else "", "ademas": max(0, len(re.findall(r"(?m)^Inst ", t)) - 1), "quita": re.findall(r"(?m)^Remv (\S+)", t), "no": claro(t) if s.returncode else ""}


def abre(n):
    """La orden para abrir lo que se acaba de instalar"""
    for r in sale("dpkg-query", "-L", n).splitlines():
        if re.search(r"/usr/share/applications/[^/]+\.desktop$", r):
            with open(r, errors="replace") as f: t = f.read()
            if not re.search(r"(?m)^NoDisplay=true", t): return os.path.basename(r)
    return ""


def con_terminal(o):
    """flatpak solo cuenta el avance si cree que lo mira alguien: se le da una terminal de mentira"""
    m, s = pty.openpty(); fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0))
    p = subprocess.Popen(o, stdin=s, stdout=s, stderr=s, env={**os.environ, "TERM": "xterm", "LC_ALL": "C.UTF-8"}, start_new_session=True); os.close(s); todo = ""; cola = ""; ult = None; n, de = 1, 1
    while True:
        try: b = os.read(m, 4096).decode(errors="replace")
        except OSError as e:
            if e.errno == errno.EIO: break
            raise
        if not b: break
        todo = (todo + b)[-20000:]; cola = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", cola + b)[-600:]
        for x in re.finditer(r"(\d+)/(\d+)", cola): n, de = (int(x[1]), int(x[2])) if 0 < int(x[1]) <= int(x[2]) < 60 else (n, de)
        v = re.findall(r"(\d{1,3})%(?:\s+([\d.,]+\s*[kMG]?B/s))?", cola)
        if v:
            va = round(min(1, (n - 1 + int(v[-1][0]) / 100) / de), 3); w = v[-1][1].replace("\xa0", " ")
            if (va, w) != ult: di(paso="Descargando" if int(v[-1][0]) < 100 else "Instalando", va=va, baja=w); ult = (va, w)
    p.wait(); return p.returncode, re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", todo)
def flatpak(*o):
    c, t = con_terminal(["flatpak", *o])
    if c:
        if re.search("already installed|Nothing to do", t): return
        if re.search("not authorized|dismissed|Deploy not allowed", t, re.I): raise Mal("Faltó autorizarlo con tu clave")
        if re.search("No remote refs|Nothing matches", t): raise Mal("La tienda no tiene ese programa")
        raise Mal(claro(t))


def pendientes():
    l = []
    for x in sale("apt", "list", "--upgradable").splitlines():
        m = re.match(r"([^/]+)/(\S+) (\S+) (\S+) \[upgradable from: (.+)\]", x)
        if m: l.append({"id": m[1], "dice": m[1], "a": m[3], "de": m[5], "seguro": "security" in m[2], "tipo": "apt"})
    for d in l:
        a = abre(d["id"])
        if a:
            with open("/usr/share/applications/" + a, errors="replace") as f: t = f.read()
            d["dice"] = (re.search(r"(?m)^Name\[es\]=(.+)$", t) or re.search(r"(?m)^Name=(.+)$", t) or [0, d["id"]])[1]; d["icono"] = (re.search(r"(?m)^Icon=(.+)$", t) or [0, ""])[1]; d["app"] = True
    for x in sale("flatpak", "remote-ls", "--updates", "--app", "--columns=application,name,version").splitlines():
        c = x.split("\t")
        if len(c) > 1: l.append({"id": c[0], "dice": c[1], "a": c[2] if len(c) > 2 else "", "de": "", "icono": c[0], "app": True, "tipo": "flatpak"})
    l.sort(key=lambda d: (not d.get("app"), d["dice"].lower()))
    try: vista = os.stat("/var/lib/apt/lists").st_mtime
    except OSError: vista = 0
    return {"l": l, "vista": vista}
def programas():
    l = []; vistos = set()
    def peso(r):
        try: return int(sale("dpkg-query", "-W", "-f=${Installed-Size}", r)) * 1024
        except ValueError: return 0
    for x in sale("flatpak", "list", "--app", "--columns=application,name,size").splitlines():
        c = x.split("\t")
        if len(c) < 2: continue
        m = re.match(r"([\d.,]+)\s*([kMG]?)", c[2].replace("\xa0", " ")) if len(c) > 2 else None
        l.append({"id": c[0], "dice": c[1], "icono": c[0], "tipo": "flatpak", "pesa": int(float(m[1].replace(",", ".")) * {"": 1, "k": 1e3, "M": 1e6, "G": 1e9}[m[2]]) if m else 0})
    rutas = [r for r in glob.glob("/usr/share/applications/*.desktop") if not os.path.basename(r).startswith(("onda-", "org.kde.plasma", "org.kde.konsole", "org.kde.discover", "org.kde.dolphin", "systemsettings", "kcm_", "org.freedesktop"))]
    for r in rutas:
        with open(r, errors="replace") as f: t = f.read()
        if re.search(r"(?m)^(NoDisplay|Hidden)=true", t) or not re.search(r"(?m)^Type=Application", t): continue
        p = sale("dpkg-query", "-S", r).split(":")[0].split(",")[0]
        if not p or p in vistos or not re.fullmatch(PAQ, p): continue
        vistos.add(p); l.append({"id": p, "dice": (re.search(r"(?m)^Name\[es\]=(.+)$", t) or re.search(r"(?m)^Name=(.+)$", t) or [0, p])[1], "icono": (re.search(r"(?m)^Icon=(.+)$", t) or [0, ""])[1], "tipo": "apt", "pesa": peso(p)})
    return {"l": sorted(l, key=lambda d: d["dice"].lower())}
# Quitar esto dejaria la PC sin escritorio, sin red o sin arranque
VITAL = re.compile(r"(Essential|plasma-desktop|plasma-workspace|kwin|sddm|network-manager|linux-image|grub|onda-|systemd|pipewire|nvidia-open|apt|dpkg|polkit|dolphin|konsole)")


def main(a):
    q, *r = a or [""]
    if q == "mira" and len(r) == 2 and r[0] == "deb": return di(**ficha(r[1]))
    if q == "mira" and r == ["todo"]: return di(**pendientes())
    if q == "programas": return di(**programas())
    if q in ("flatpak", "quita-flatpak"):
        if not re.fullmatch(r"[A-Za-z][\w-]*(\.[\w-]+){2,}", r[0]): raise Mal("Ese nombre no")
        di(paso="Preparando", va=0)
        if q == "flatpak": flatpak("install", "--system", "-y", "flathub", r[0]); return di(fin=True, abre=r[0] + ".desktop")
        flatpak("uninstall", "--system", "-y", r[0]); return di(fin=True)
    if q == "al-dia-flatpak": di(paso="Preparando", va=0); flatpak("update", "--system", "-y"); return di(fin=True)
    if os.geteuid(): raise Mal("Falta tu clave")
    os.umask(0o022); di(paso="Preparando", va=0)
    if q == "busca": apt("update", baja=1); return di(fin=True)
    if q == "deb" and len(r) == 2:
        # Se instala una copia de root, comparada con lo que la persona vio: que nadie lo cambie mientras tanto
        d = tempfile.mkdtemp(prefix="onda-", dir="/var/cache/apt"); os.chmod(d, 0o755)
        try:
            c = os.path.join(d, "programa.deb"); f = os.open(r[0], os.O_RDONLY | os.O_NOFOLLOW)
            with os.fdopen(f, "rb") as o, open(c, "wb") as w: shutil.copyfileobj(o, w, 1 << 20)
            if suma(c) != r[1]: raise Mal("El archivo cambió mientras lo revisabas. Ábrelo otra vez")
            n = sale("dpkg-deb", "-f", c, "Package"); apt("--no-remove", "--allow-downgrades", "install", c); return di(fin=True, abre=abre(n))
        finally: shutil.rmtree(d, ignore_errors=True)
    if q == "oficial" and len(r) == 1 and r[0] in OFICIALES: return di(fin=True, abre=oficial(r[0]))
    if q == "apt" and r and all(re.fullmatch(PAQ, x) for x in r): apt("--no-remove", "install", *r); return di(fin=True, abre=abre(r[0]))
    if q == "quita" and len(r) == 1 and re.fullmatch(PAQ, r[0]):
        van = re.findall(r"(?m)^Remv (\S+)", sale("apt-get", "-s", "remove", r[0]))
        if not van: raise Mal("Ese programa no está")
        if any(VITAL.match(x) for x in van): raise Mal("Onda lo necesita para funcionar, así que no se puede quitar")
        apt("remove", r[0], baja=0); return di(fin=True)
    if q == "al-dia": apt("update", baja=1, hasta=0.1); apt("--no-remove", "--with-new-pkgs", "upgrade", desde=0.1); return di(fin=True, reinicia=os.path.exists("/run/reboot-required"))
    raise Mal("Eso no")


if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Mal as e: di(error=str(e)); sys.exit(1)
    except OSError as e: di(error="No queda espacio en el disco" if e.errno == errno.ENOSPC else "No pude leer ese archivo"); sys.exit(1)
    except (IndexError, KeyError): sys.exit(__doc__)
