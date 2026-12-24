#!/usr/bin/python3 -I
"""Lo que muestra el centro de seguridad: conexiones, permisos, integridad. Corre como la persona, sin privilegios.

centro.py conexiones | cierra PID INICIO | permisos | permiso APP CUAL si|no | usando | integridad | fuentes"""
import configparser, glob, hashlib, ipaddress, json, os, re, signal, subprocess, sys

AMB = {**{k: v for k, v in os.environ.items() if k in ("HOME", "USER", "XDG_RUNTIME_DIR", "XDG_DATA_DIRS", "XDG_DATA_HOME", "DBUS_SESSION_BUS_ADDRESS")}, "PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"}
BASE = "/usr/share/onda/integridad.json"


class Mal(Exception):
    pass


def corre(*o, espera=60):
    try: return subprocess.run(o, env=AMB, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=espera)
    except (OSError, subprocess.TimeoutExpired): return subprocess.CompletedProcess(o, 1, "", "")


# --- conexiones ---
LINDOS = {"chrome": "Google Chrome", "google-chrome": "Google Chrome", "firefox-esr": "Firefox", "firefox": "Firefox", "steam": "Steam", "steamwebhelper": "Steam", "code": "Visual Studio Code", "discord": "Discord", "Discord": "Discord", "spotify": "Spotify",
          "kdeconnectd": "Tu celular (KDE Connect)", "node": "Node.js", "python3": "Python", "ssh": "SSH", "git-remote-https": "Git", "plasma-discover": "Tienda", "DiscoverNotifier": "Tienda", "telegram-desktop": "Telegram", "kioworker": "Archivos en red"}


def inicio(pid):
    """Hora en que nacio el proceso: con ella, un numero reciclado nunca hace cerrar a otro."""
    with open(f"/proc/{pid}/stat") as f: return f.read().rsplit(")", 1)[1].split()[19]


def caja(pid):
    """Id de Flatpak de un proceso, si vive en una caja."""
    try:
        with open(f"/proc/{pid}/root/.flatpak-info") as f: return next((l.split("=", 1)[1].strip() for l in f if l.startswith("name=")), "")
    except OSError: return ""


def nombre(pid, comm):
    if a := caja(pid): return nombre_app(a), a
    try: exe = os.path.basename(os.readlink(f"/proc/{pid}/exe").removesuffix(" (deleted)"))
    except OSError: exe = comm
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f: arg = [x.decode(errors="replace") for x in f.read().split(b"\0") if x]
    except OSError: arg = []
    if re.match(r"python3|node|bash|sh$", exe):
        g = next((os.path.basename(x) for x in arg[1:] if not x.startswith("-")), "")
        if "/usr/lib/onda/esparki" in " ".join(arg): return "Esparki", ""
        if g: return f"{LINDOS.get(exe.rstrip('0123456789.'), LINDOS.get(exe, exe))}: {g[:40]}", ""
    if exe.startswith("onda-"): return exe[5:].capitalize() + " de Onda", ""
    return LINDOS.get(exe, LINDOS.get(comm, exe)), ""


def donde(ip):
    try: d = ipaddress.ip_address(ip.split("%")[0].strip("[]"))
    except ValueError: return "?"
    if getattr(d, "ipv4_mapped", None): d = d.ipv4_mapped
    return "esta" if d.is_loopback else "casa" if d.is_private or d.is_link_local else "internet"


def conexiones():
    apps, sueltas = {}, 0
    for l in corre("ss", "-H", "-tunp", "state", "established").stdout.splitlines():
        c = l.split()
        if len(c) < 5: continue
        ip, _, puerto = c[4].rpartition(":"); lugar = donde(ip)
        if lugar == "esta": continue
        u = re.search(r'\("([^"]*)",pid=(\d+)', l)
        if not u: sueltas += 1; continue
        pid = int(u[2])
        try: nom, app = nombre(pid, u[1]); nac = inicio(pid)
        except (OSError, IndexError): continue
        a = apps.setdefault(nom, {"nombre": nom, "app": app, "procesos": {}, "van": [], "casa": 0, "claras": 0})
        a["procesos"][pid] = nac; a["casa"] += lugar == "casa"; claro = c[0] == "tcp" and puerto in ("80", "21", "23", "8080") and lugar == "internet"; a["claras"] += claro
        a["van"].append({"ip": ip.strip("[]").removeprefix("::ffff:"), "puerto": puerto, "tipo": c[0], "lugar": lugar, "clara": claro})
    r = sorted(apps.values(), key=lambda a: (-len(a["van"]), a["nombre"]))
    for a in r: a["procesos"] = [[p, n] for p, n in a["procesos"].items()]; a["total"] = len(a["van"]); a["van"] = a["van"][:12]
    return {"apps": r, "sistema": sueltas}


def cierra(pares):
    """Le pide cerrarse a los procesos dados, solo si son de quien lo pide y siguen siendo los mismos."""
    n = 0
    for x in pares:
        if not (m := re.fullmatch(r"(\d{1,8}):(\d{1,20})", x)): raise Mal("No entiendo ese pedido")
        try:
            if int(m[1]) > 1 and os.stat(f"/proc/{m[1]}").st_uid == os.getuid() and inicio(m[1]) == m[2]: os.kill(int(m[1]), signal.SIGTERM); n += 1
        except (OSError, IndexError): pass
    return {"bien": n > 0}


# --- permisos de las apps en caja (Flatpak) ---
def nombre_app(a):
    for d in (os.path.expanduser("~/.local/share/flatpak"), "/var/lib/flatpak"):
        try:
            with open(f"{d}/exports/share/applications/{a}.desktop") as f: t = f.read()
            if m := re.search(r"^Name\[es\]=(.+)$", t, re.M) or re.search(r"^Name=(.+)$", t, re.M): return m[1].strip()
        except OSError: pass
    return a.split(".")[-1]


def contexto(texto):
    c = configparser.RawConfigParser(strict=False, delimiters=("=",)); c.optionxform = str
    try: c.read_string(texto)
    except configparser.Error: return {}
    return {k: [x for x in v.split(";") if x] for k, v in (c["Context"].items() if c.has_section("Context") else ())}


GRANDES = re.compile(r"^(host|host-os|host-etc|home|~|xdg-(desktop|documents|download|music|pictures|videos|public-share)|/)(/|:|$)")
CUALES = {"red": ("shared", "network", "--share", "--unshare"), "camara": ("devices", "all", "--device", "--nodevice"), "sonido": ("sockets", "pulseaudio", "--socket", "--nosocket")}


def mira_app(a):
    pide, ahora = contexto(corre("flatpak", "info", "--show-metadata", a).stdout), contexto(corre("flatpak", "info", "--show-permissions", a).stdout)
    r = {}
    for k, (g, v, _, _) in CUALES.items():
        if v in pide.get(g, []) or v in ahora.get(g, []): r[k] = v in ahora.get(g, [])
    if f := [x for x in pide.get("filesystems", []) if GRANDES.match(x) and not x.startswith("!")]:
        r["archivos"] = any(GRANDES.match(x) and not x.startswith("!") for x in ahora.get("filesystems", []))
        r["cuales"] = [x.split(":")[0] for x in f]
    return r


def permisos():
    r = []
    for l in corre("flatpak", "list", "--app", "--columns=application").stdout.splitlines():
        if re.fullmatch(r"[\w.-]{3,200}", l.strip()): r.append({"id": l.strip(), "nombre": nombre_app(l.strip()), **mira_app(l.strip())})
    return sorted(r, key=lambda x: x["nombre"].lower())


def permiso(a, cual, si):
    if not re.fullmatch(r"[A-Za-z][\w.-]{2,200}", a) or si not in ("si", "no"): raise Mal("No entiendo ese pedido")
    if cual in CUALES: g, v, pon, quita = CUALES[cual]; o = [f"{pon if si == 'si' else quita}={v}"]
    elif cual == "archivos":
        f = [x for x in contexto(corre("flatpak", "info", "--show-metadata", a).stdout).get("filesystems", []) if GRANDES.match(x) and not x.startswith("!")]
        o = [f"--filesystem={x}" if si == "si" else f"--nofilesystem={x.split(':')[0]}" for x in f]
    else: raise Mal("No entiendo ese pedido")
    if not o or corre("flatpak", "override", "--user", *o, a).returncode: raise Mal("No se pudo cambiar")
    return {"id": a, "nombre": nombre_app(a), **mira_app(a)}


def usando():
    """Quien esta usando ahora el microfono, la camara o mirando la pantalla."""
    r = {"mic": set(), "camara": set(), "pantalla": set()}
    try: nodos = json.loads(corre("pw-dump", espera=8).stdout or "[]")
    except ValueError: nodos = []
    for n in nodos:
        p = (n.get("info") or {}).get("props") or {}; c = p.get("media.class", ""); q = p.get("application.name") or p.get("node.name") or "Una app"
        if (n.get("info") or {}).get("state") != "running": continue
        if c == "Stream/Input/Audio" and p.get("stream.capture.sink") not in (True, "true"): r["mic"].add(q)
        elif c == "Stream/Input/Video": r["pantalla" if "screen" in str(p.get("media.role", "")).lower() or "screencast" in str(p.get("target.object", "")).lower() else "camara"].add(q)
    camaras = {os.path.realpath(x) for x in glob.glob("/dev/video*")}
    if camaras:
        for d in glob.glob("/proc/[0-9]*/fd"):
            try:
                if any(os.path.realpath(f"{d}/{x}") in camaras for x in os.listdir(d)):
                    pid = d.split("/")[2]
                    with open(f"/proc/{pid}/comm") as f: c = f.read().strip()
                    if c not in ("wireplumber", "pipewire"): r["camara"].add(nombre(pid, c)[0])
            except OSError: pass
    return {k: sorted("Esparki" if "esparki" in x.lower() else x for x in v) for k, v in r.items()}


# --- integridad: que cada programa siga siendo el que firmo Debian ---
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)


def huella(f):
    try:
        with open(f, "rb") as x: return hashlib.file_digest(x, "sha256").hexdigest()
    except OSError: return ""


def paquetes():
    return [l.split("\t")[0] for l in corre("dpkg-query", "-W", "-f=${binary:Package}\t${db:Status-Status}\n").stdout.splitlines() if l.endswith("\tinstalled")]


def distintos(ps):
    """[(paquete, archivo, falta)] de los que no coinciden. Los de configuracion se cambian a proposito, y no cuentan."""
    r = []
    def mira(lote):
        o = corre("dpkg", "--verify", *lote, espera=900).stdout.splitlines()
        for l in o:
            if "ermission denied" in l or not (m := re.match(r"(missing|\S{9})\s+(c )?\s*(/.+?)(?: \(.*\))?$", l)) or m[2]: continue
            if (m[1] == "missing" or m[1][2] == "5") and not re.match(r"/usr/share/(doc|man|locale|info|lintian|bug)/|/etc/", m[3]): yield m[3], m[1] == "missing"
    for f, falta in mira(ps): r.append((f, falta))
    return r


def integridad():
    try:
        with open(BASE) as f: base = json.load(f)
    except (OSError, ValueError): base = {}
    ps = paquetes(); total = len(ps); malos = 0; LOTE = 60
    if not total: raise Mal("No pude leer los programas instalados")
    for i in range(0, total, LOTE):
        for f, falta in distintos(ps[i:i + LOTE]):
            # Lo que Onda cambio al armarse esta anotado con su huella; si es otra, tambien se avisa.
            if f in base and base[f] == ("" if falta else huella(f)): continue
            q = re.match(r"([^\s,:]+)", next((l for l in corre("dpkg", "-S", f).stdout.splitlines() if not l.startswith("diversion")), "")); malos += 1
            if malos <= 200: dice(cambio=f, falta=falta, paquete=q[1] if q else "")
        dice(hechos=min(i + LOTE, total), total=total)
    dice(listo=True, total=total, malos=malos)


def anota():
    """Al armar Onda: guarda lo que se cambio a proposito."""
    d = {f: "" if falta else huella(f) for f, falta in distintos(paquetes())}
    os.makedirs(os.path.dirname(BASE), exist_ok=True)
    with open(BASE, "w") as x: json.dump(d, x, indent=0, sort_keys=True)
    return {"anotados": len(d)}


def fuentes():
    """De donde baja programas el sistema y si exige que vengan firmados."""
    r = {}
    def suma(url, libre):
        h = re.sub(r"^\w+(\+\w+)?:/+", "", url).split("/")[0]
        if h: r[h] = {"sitio": h, "firmada": not libre and r.get(h, {}).get("firmada", True)}
    for f in ["/etc/apt/sources.list", *glob.glob("/etc/apt/sources.list.d/*.list")]:
        try:
            with open(f) as x: ls = x.read().splitlines()
        except OSError: continue
        for l in ls:
            if m := re.match(r"\s*deb\s+(?:\[([^\]]*)\]\s+)?(\S+)", l): suma(m[2], bool(re.search(r"(trusted|allow-insecure)=yes", m[1] or "")))
    for f in glob.glob("/etc/apt/sources.list.d/*.sources"):
        try:
            with open(f) as x: bs = re.split(r"\n\s*\n", x.read())
        except OSError: continue
        for b in bs:
            if re.search(r"^Enabled:\s*no", b, re.M | re.I): continue
            if m := re.search(r"^URIs:\s*(.+)$", b, re.M):
                for u in m[1].split(): suma(u, bool(re.search(r"^(Trusted|Allow-Insecure):\s*yes", b, re.M | re.I)))
    for l in corre("flatpak", "remotes", "--columns=url,options").stdout.splitlines():
        c = l.split("\t")
        if c[0].startswith("http"): suma(c[0], "no-gpg-verify" in l)
    return list(r.values())


def main(a):
    if a == ["conexiones"]: return conexiones()
    if len(a) > 1 and a[0] == "cierra": return cierra(a[1:])
    if a == ["permisos"]: return permisos()
    if len(a) == 4 and a[0] == "permiso": return permiso(*a[1:])
    if a == ["usando"]: return usando()
    if a == ["integridad"]: return integridad()
    if a == ["anota"]: return anota()
    if a == ["fuentes"]: return fuentes()
    raise Mal("No entiendo ese pedido")


if __name__ == "__main__":
    try:
        if (r := main(sys.argv[1:])) is not None: print(json.dumps(r, ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
