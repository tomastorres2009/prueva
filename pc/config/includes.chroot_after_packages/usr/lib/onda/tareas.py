#!/usr/bin/python3
"""Que esta corriendo y cuanto gasta, para la app Tareas.

tareas.py mira                 una linea JSON cada dos segundos
tareas.py cierra PID INICIO    le pide que se cierre     (INICIO evita cerrar otro programa que haya tomado ese numero)
tareas.py mata PID INICIO      lo corta
"""
import glob, json, os, pwd, re, signal, subprocess, sys, time
HZ = os.sysconf("SC_CLK_TCK"); PAG = os.sysconf("SC_PAGE_SIZE"); YO = os.getuid(); NUC = os.cpu_count() or 1
# Sin esto no hay escritorio: se muestran, pero no se ofrecen para cerrar.
VITALES = {"kwin_wayland", "kwin_x11", "kwin_wayland_wr", "plasmashell", "Xwayland", "Xorg", "startplasma-way", "startplasma-x11", "plasma_session", "ksmserver", "systemd", "dbus-daemon", "dbus-broker", "pipewire", "wireplumber", "pipewire-pulse", "kded6", "kglobalacceld", "polkit-kde-auth", "sddm", "sddm-helper", "xdg-desktop-por", "onda-isla"}


def lee(r, b=False):
    try:
        with open(r, "rb" if b else "r", errors=None if b else "replace") as f: return f.read()
    except OSError: return b"" if b else ""


# --- nombre e icono: salen de los .desktop, por el programa que abren o por el grupo que les puso systemd ---
def menus():
    por = {}
    for d in [os.path.expanduser("~/.local/share/applications"), os.path.expanduser("~/.local/share/flatpak/exports/share/applications"), "/var/lib/flatpak/exports/share/applications", "/usr/local/share/applications", "/usr/share/applications"]:
        for f in glob.glob(d + "/*.desktop"):
            i = os.path.basename(f)[:-8]; t = lee(f).split("\n[Desktop Action")[0]
            if i.lower() in por: continue
            n = re.search(r"^Name\[es\]=(.+)$", t, re.M) or re.search(r"^Name=(.+)$", t, re.M); c = re.search(r"^Icon=(.+)$", t, re.M); e = re.search(r"^Exec=(.+)$", t, re.M)
            if not n: continue
            v = {"id": i, "nombre": n[1].strip(), "icono": c[1].strip() if c else ""}; por[i.lower()] = v
            p = os.path.basename((e[1].split() or [""])[0].strip('"')) if e else ""
            if p and p not in ("env", "flatpak", "sh", "bash", "python3", "google-chrome-stable", "gtk-launch", "kcmshell6") and "NoDisplay=true" not in t: por.setdefault("exe:" + p.lower(), v)
    return por


def grupo(pid):
    m = re.search(r"/app-(?:flatpak-)?(.+?)(?:-\d+)?\.scope|/app-(.+?)(?:@[^/]*)?\.service", lee(f"/proc/{pid}/cgroup").strip().split("\n")[-1])
    return re.sub(r"\\x([0-9a-f]{2})", lambda x: chr(int(x[1], 16)), (m[1] or m[2])) if m else ""


def proceso(p):
    t = lee(f"/proc/{p}/stat")
    if ")" not in t: return None
    a, b = t.rsplit(")", 1); b = b.split()
    if b[0] == "Z": return None
    return {"pid": int(p), "nombre": a.split("(", 1)[1], "padre": int(b[1]), "cpu": int(b[11]) + int(b[12]), "inicio": int(b[19]), "hilos": int(b[17])}
def memoria(p):
    s = lee(f"/proc/{p}/statm").split()
    return max(0, int(s[1]) - int(s[2])) * PAG if len(s) > 2 else 0   # lo compartido no se cuenta: si no, sumar mentiria


def grafica():
    """Uso de la grafica por programa y total, si es NVIDIA o si el driver lo cuenta."""
    for f in glob.glob("/sys/class/drm/card*/device/gpu_busy_percent"):
        if (v := lee(f).strip()).isdigit(): return int(v)
    if os.path.exists("/proc/driver/nvidia/version"):
        try: r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3).stdout.strip(); return int(r.split("\n")[0])
        except (OSError, ValueError, subprocess.TimeoutExpired): pass
    return None


def red():
    b = s = 0
    for l in lee("/proc/net/dev").split("\n")[2:]:
        n, _, r = l.partition(":"); c = r.split()
        if len(c) > 8 and os.path.exists(f"/sys/class/net/{n.strip()}/device"): b += int(c[0]); s += int(c[8])
    return b, s
def disco():
    l = e = 0
    for x in lee("/proc/diskstats").split("\n"):
        c = x.split()
        if len(c) > 9 and re.fullmatch(r"nvme\d+n\d+|sd[a-z]+|vd[a-z]+|mmcblk\d+", c[2]): l += int(c[5]) * 512; e += int(c[9]) * 512
    return l, e
def total():
    c = [int(x) for x in lee("/proc/stat").split("\n")[0].split()[1:9]]; return sum(c), c[3] + c[4]


def mira():
    m = menus(); nombres = {}; antes = {}; t0 = total(); r0 = red(); d0 = disco(); h0 = time.monotonic(); vuelta = 0
    while True:
        if vuelta and vuelta % 60 == 0: m = menus()
        time.sleep(0.5 if vuelta == 0 else 2); h = time.monotonic(); dt = h - h0; h0 = h
        procs = {p["pid"]: p for x in os.listdir("/proc") if x.isdigit() and (p := proceso(x))}
        t = total(); r = red(); d = disco(); vivos = {}
        apps = {}
        for pid, p in procs.items():
            try: u = os.stat(f"/proc/{pid}").st_uid
            except OSError: continue
            k = (pid, p["inicio"]); vivos[k] = p["cpu"]
            uso = (p["cpu"] - antes.get(k, p["cpu"])) / HZ / dt * 100 / NUC
            if k not in nombres:
                g = grupo(pid).lower(); e = os.path.basename(os.readlink(f"/proc/{pid}/exe")).lower() if u == YO and os.access(f"/proc/{pid}/exe", os.R_OK) else ""
                nombres[k] = (u, m.get(g) or m.get("exe:" + e) or m.get("exe:" + p["nombre"].lower()))
            u, a = nombres[k]
            if p["padre"] == 2 or pid == 2: continue   # hilos del nucleo
            i = "a:" + a["id"] if a and u == YO else f"p:{p['nombre']}:{u}"
            f = apps.setdefault(i, {"id": i, "nombre": a["nombre"] if a and u == YO else p["nombre"], "icono": a["icono"] if a and u == YO else "", "app": bool(a) and u == YO, "mio": u == YO, "cpu": 0, "mem": 0, "n": 0, "pid": pid, "inicio": p["inicio"], "vital": False})
            f["cpu"] += max(0, uso); f["mem"] += memoria(pid); f["n"] += 1
            # El principal es el mas viejo del grupo: pedirle a ese que cierre cierra a los demas.
            if p["inicio"] < f["inicio"]: f["pid"], f["inicio"] = pid, p["inicio"]
            if p["nombre"] in VITALES or u != YO: f["vital"] = True
        for k in [k for k in nombres if k not in vivos]: del nombres[k]
        mi = {a: int(b.split()[0]) * 1024 for a, _, b in (l.partition(":") for l in lee("/proc/meminfo").split("\n")) if b}
        l = [{**x, "cpu": round(x["cpu"], 1), "dueno": "" if x["mio"] else "sistema"} for x in apps.values()]
        n = t[0] - t0[0]
        if vuelta: print(json.dumps({"cpu": round(100 * (1 - (t[1] - t0[1]) / n)) if n else 0, "mem": mi["MemTotal"] - mi["MemAvailable"], "memt": mi["MemTotal"], "gpu": grafica(), "baja": round((r[0] - r0[0]) / dt), "sube": round((r[1] - r0[1]) / dt), "lee": round((d[0] - d0[0]) / dt), "escribe": round((d[1] - d0[1]) / dt), "l": sorted(l, key=lambda x: (-x["cpu"], -x["mem"]))}, ensure_ascii=False), flush=True)
        t0, r0, d0, antes = t, r, d, vivos; vuelta += 1


def corta(pid, inicio, fuerte):
    p = proceso(pid)
    if not p or p["inicio"] != inicio: return {"error": "Ese programa ya se había cerrado"}
    if os.stat(f"/proc/{pid}").st_uid != YO: return {"error": "Ese es del sistema"}
    if p["nombre"] in VITALES: return {"error": "Sin ese programa se cae el escritorio"}
    if fuerte:
        # Tambien a sus hijos, para que no queden sueltos.
        hijos = {}
        for x in os.listdir("/proc"):
            if x.isdigit() and (q := proceso(x)): hijos.setdefault(q["padre"], []).append(q["pid"])
        cola, todos = [pid], []
        while cola: a = cola.pop(); todos.append(a); cola += hijos.get(a, [])
        for x in todos:
            try: os.kill(x, signal.SIGKILL)
            except OSError: pass
    else:
        try: os.kill(pid, signal.SIGTERM)
        except OSError: return {"error": "No se pudo cerrar"}
    return {"bien": True}


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a == ["mira"]: mira()
        elif len(a) == 3 and a[0] in ("cierra", "mata") and a[1].isdigit() and a[2].isdigit(): print(json.dumps(corta(int(a[1]), int(a[2]), a[0] == "mata"), ensure_ascii=False))
        else: print(__doc__); sys.exit(2)
    except (KeyboardInterrupt, BrokenPipeError): pass
