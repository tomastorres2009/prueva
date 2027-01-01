#!/usr/bin/python3
"""Motor de la barra de juego (Windows + G). Lo maneja la isla; cada orden es fija.

juego.py mira                 -> una linea JSON por segundo con el uso de la PC y el sonido por app
juego.py entra CLASE TITULO | sale   (lo avisa la isla) | perfil power-saver|balanced|performance|normal
juego.py foto | graba | para | pausa | repite si|no | rescata | acelera si|no | volumen ID 0..100 | instala
"""
import datetime, glob, json, os, re, shutil, signal, subprocess, sys, time

GSR = "com.dec05eba.gpu_screen_recorder"
RUN = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
ANTES = f"{RUN}/onda-acelera.json"
VA = f"{RUN}/onda-juego-graba"; ESTE = f"{RUN}/onda-juego.json"; MODOS = os.path.expanduser("~/.config/onda/juegos-modo.json"); PERFILES = ("power-saver", "balanced", "performance")


def corre(*o, espera=15):
    try: return subprocess.run(o, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=espera)
    except (OSError, subprocess.TimeoutExpired): return subprocess.CompletedProcess(o, 1, "")


def lee(r, d=""):
    try:
        with open(r) as f: return f.read().strip()
    except OSError: return d


def lugar(tipo):
    b = corre("xdg-user-dir", "PICTURES" if tipo == "foto" else "VIDEOS").stdout.strip() or os.path.expanduser("~")
    d = f"{b}/Capturas"; os.makedirs(d, exist_ok=True); return d


def dice(tipo, titulo, texto=""):
    corre("gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": tipo, "titulo": titulo, "texto": texto}, ensure_ascii=False))


# --- monitor ---
def cpu():
    v = list(map(int, lee("/proc/stat").split("\n")[0].split()[1:9])); return sum(v), v[3] + v[4]


def calor():
    for h in glob.glob("/sys/class/hwmon/hwmon*"):
        if lee(h + "/name") in ("k10temp", "coretemp", "zenpower"): return int(lee(h + "/temp1_input", "0")) // 1000
    return 0


def grafica():
    if os.path.exists("/proc/driver/nvidia/version"):
        t = corre("nvidia-smi", "--query-gpu=utilization.gpu,temperature.gpu,memory.used", "--format=csv,noheader,nounits", espera=3).stdout.split(",")
        if len(t) == 3 and t[0].strip().isdigit(): return int(t[0]), int(t[1])
    for d in glob.glob("/sys/class/drm/card*/device/gpu_busy_percent"):
        if (x := lee(d)).isdigit():
            t = glob.glob(os.path.dirname(d) + "/hwmon/hwmon*/temp1_input"); return int(x), int(lee(t[0], "0")) // 1000 if t else 0
    return None, 0


def sonidos():
    r = corre("pactl", "-f", "json", "list", "sink-inputs", espera=4)
    try: l = json.loads(r.stdout or "[]")
    except ValueError: return []
    s = []
    for x in l:
        p = x.get("properties", {}); v = next(iter(x.get("volume", {}).values()), {}).get("value_percent", "0%")
        s.append({"id": x["index"], "nombre": p.get("application.name") or p.get("media.name") or "App", "v": min(100, int(re.sub(r"\D", "", v) or 0))})
    return s[:5]


def grabador():
    """(grabando, repitiendo): el grabador lleva -r cuando guarda en memoria los ultimos segundos."""
    g = r = 0
    for p in glob.glob("/proc/[0-9]*/cmdline"):
        try: a = open(p, "rb").read().split(b"\0")
        except OSError: continue
        if a and os.path.basename(a[0]) == b"gpu-screen-recorder":
            if b"-r" in a: r = int(p.split("/")[2])
            else: g = int(p.split("/")[2])
    return g, r


def de_onda():
    """El grabador que viene con Onda."""
    return next((int(p.split("/")[2]) for p in glob.glob("/proc/[0-9]*/comm") if lee(p) == "onda-graba"), 0)


def tiene(): return corre("flatpak", "info", GSR, espera=5).returncode == 0


def mira():
    a = cpu(); hay = tiene(); n = 0
    while True:
        time.sleep(1); b = cpu(); d = b[0] - a[0]; uso = round(100 - (b[1] - a[1]) * 100 / d) if d else 0; a = b
        m = {l.split(":")[0]: int(l.split()[1]) for l in lee("/proc/meminfo").split("\n")[:5]}
        g, t = grafica(); gr, rep = grabador(); n += 1
        if not hay and n % 5 == 0: hay = tiene()
        try: print(json.dumps({"cpu": uso, "cpuT": calor(), "gpu": g, "gpuT": t, "ram": round((m["MemTotal"] - m["MemAvailable"]) / 1048576, 1), "sonidos": sonidos(), "graba": bool(gr or de_onda()), "repite": bool(rep), "tiene": hay, "este": {"nombre": e["nombre"], "modo": ficha(MODOS).get(e["id"], "")} if (e := ficha(ESTE)) else None, "acelera": os.path.exists(ANTES)}, ensure_ascii=False), flush=True)
        except BrokenPipeError: return


# --- capturas ---
def foto():
    if corre("gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Captura", "-m", "org.onda.Captura.Toma", "callada").returncode: print("La isla no contesta", file=sys.stderr); return 1


def lanza(*mas):
    d = lugar("video")
    o = ["flatpak", "run", "--command=gpu-screen-recorder", GSR, "-w", "portal", "-restore-portal-session", "yes", "-f", "60", "-q", "very_high", "-a", "default_output", "-c", "mp4", *mas]
    subprocess.Popen(o, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); return d


def isla(**d):
    """Lo que se graba tambien se ve en la isla, con el tiempo y para parar."""
    corre("gdbus", "emit", "--session", "--object-path", "/org/onda/Graba", "--signal", "org.onda.Graba.Cambio", json.dumps(json.dumps({"juego": True, **d}, ensure_ascii=False), ensure_ascii=False))     # dos veces: gdbus tomaria un {...} suelto por otra cosa


def espera(cual, seg=20):
    for _ in range(seg * 2):
        if grabador()[cual]: return True
        time.sleep(.5)
    return False


def graba():
    if grabador()[0]: return para()
    if not tiene():   # sin el de juegos, que usa la grafica, graba el de Onda: siempre esta
        if de_onda(): para()
        else: subprocess.Popen(["onda-graba", "--sonido"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return
    f = f"{lugar('video')}/Juego {datetime.datetime.now():%Y-%m-%d %H.%M.%S}.mp4"; isla(fase="empieza"); lanza("-o", f)
    if espera(0):
        isla(fase="graba", seg=0); os.path.exists(VA + ".pausa") and os.unlink(VA + ".pausa")
        with open(VA, "w") as x: x.write(f)
    else: isla(fase="mal", texto="No empezó a grabar. Elige la pantalla cuando te pregunte")


def para():
    if p := de_onda(): return os.kill(p, signal.SIGINT)      # el mismo cuenta en la isla como le va
    if p := grabador()[0]:
        os.kill(p, signal.SIGINT); isla(fase="arma"); f = lee(VA)
        for _ in range(60):
            if not os.path.exists(f"/proc/{p}"): break
            time.sleep(.25)
        m = f"{RUN}/onda-graba.jpg"; ok = bool(f) and os.path.exists(f) and not corre("ffmpeg", "-y", "-loglevel", "error", "-i", f, "-frames:v", "1", "-vf", "scale=320:-2", m, espera=20).returncode
        isla(fase="listo", ruta=f, mini=m if ok else "")


def pausa():
    """El grabador de los juegos pausa y sigue con la misma señal."""
    if p := grabador()[0]:
        os.kill(p, signal.SIGUSR2); si = not os.path.exists(VA + ".pausa"); open(VA + ".pausa", "w").close() if si else os.unlink(VA + ".pausa"); isla(fase="pausa" if si else "graba")


def repite(si):
    p = grabador()[1]
    if si and not p and tiene():
        lanza("-r", "30", "-o", lugar("video"))
        if not espera(1): dice("cuidado", "No se pudo activar", "Elige la pantalla cuando te pregunte")
    elif not si and p: os.kill(p, signal.SIGINT)


def rescata():
    if p := grabador()[1]:
        os.kill(p, signal.SIGUSR1); dice("reloj", "Guardé los últimos 30 segundos", "Videos, Capturas")
    else: dice("info", "Primero activa «Guardar lo que acaba de pasar»")


# --- cada juego con su modo: al entrar lo pone, al salir vuelve el que habia ---
def ficha(r):
    try: d = json.loads(lee(r)); return d if isinstance(d, dict) else {}
    except ValueError: return {}
def escribe(r, d):
    os.makedirs(os.path.dirname(r), exist_ok=True)
    with open(r + ".n", "w") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(r + ".n", r)
def modo_puesto(): return corre("powerprofilesctl", "get").stdout.strip()
def entra(clase, titulo):
    clase = clase.strip()[:80] or titulo.strip()[:80]
    if not clase: return
    e = ficha(ESTE)
    if e.get("id") != clase: subprocess.Popen(["/usr/bin/python3", "-I", "/usr/lib/onda/ia.py", "suelta"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)   # la memoria de la grafica es para el juego
    if e.get("id") != clase: e = {"id": clase, "nombre": titulo.strip()[:60] or clase, "antes": e.get("antes") or modo_puesto()}
    e["fuera"] = 0; escribe(ESTE, e); q = ficha(MODOS).get(clase)
    if q in PERFILES and q != modo_puesto(): corre("/usr/bin/python3", "-I", "/usr/lib/onda/potencia.py", "pon", q); dice("bien", {"power-saver": "Silencioso", "balanced": "Equilibrado", "performance": "Turbo"}[q] + " para este juego", e["nombre"])
def sale():
    e = ficha(ESTE)
    if not e: return
    # Mirar otra ventana un momento no es cerrar el juego
    t = e["fuera"] = time.time(); escribe(ESTE, e); time.sleep(30); e = ficha(ESTE)
    if e.get("fuera") != t: return
    os.unlink(ESTE)
    if ficha(MODOS).get(e["id"]) in PERFILES and e.get("antes") in PERFILES and not os.path.exists(ANTES): corre("/usr/bin/python3", "-I", "/usr/lib/onda/potencia.py", "pon", e["antes"])
def perfil(q):
    e = ficha(ESTE); m = ficha(MODOS)
    if not e: return dice("info", "Abre un juego primero")
    if q == "normal": m.pop(e["id"], None); q = e.get("antes")
    elif q in PERFILES: m[e["id"]] = q
    escribe(MODOS, m)
    if q in PERFILES: corre("/usr/bin/python3", "-I", "/usr/lib/onda/potencia.py", "pon", q)


# --- acelerar: guarda como estaba todo y al soltar lo devuelve ---
def cfg(a, g, k): return corre("kreadconfig6", "--file", a, "--group", g, "--key", k).stdout.strip()


def acelera(si):
    if si and not os.path.exists(ANTES):
        antes = {"modo": corre("powerprofilesctl", "get").stdout.strip(), "silencio": cfg("plasmanotifyrc", "DoNotDisturb", "Until"), "baloo": "Indexing" in corre("balooctl6", "status").stdout or "running" in corre("balooctl6", "status").stdout}
        with open(ANTES, "w") as f: json.dump(antes, f)
        corre("/usr/bin/python3", "-I", "/usr/lib/onda/potencia.py", "pon", "performance"); corre("balooctl6", "suspend")
        t = datetime.datetime.now() + datetime.timedelta(hours=8); corre("kwriteconfig6", "--notify", "--file", "plasmanotifyrc", "--group", "DoNotDisturb", "--key", "Until", t.strftime("%Y,%-m,%-d,%-H,%-M,%-S"))
        libre = int(re.search(r"MemAvailable:\s+(\d+)", lee("/proc/meminfo"))[1]) / 1048576
        dice("bien", "Listo para jugar", f"Modo turbo, avisos callados, {libre:.1f} GB libres".replace(".", ","))
    elif not si and os.path.exists(ANTES):
        with open(ANTES) as f: antes = json.load(f)
        os.unlink(ANTES); corre("/usr/bin/python3", "-I", "/usr/lib/onda/potencia.py", "pon", antes["modo"] or "balanced"); corre("balooctl6", "resume")
        corre("kwriteconfig6", "--notify", "--file", "plasmanotifyrc", "--group", "DoNotDisturb", "--key", "Until", antes["silencio"] or "2000,1,1,0,0,0")
        dice("info", "Todo volvió a como estaba")


def main(a):
    if a == ["mira"]: mira()
    elif a in (["foto"], ["graba"], ["para"], ["pausa"], ["rescata"]): globals()[a[0]]()
    elif len(a) == 3 and a[0] == "entra": entra(a[1], a[2])
    elif a == ["sale"]: sale()
    elif len(a) == 2 and a[0] == "perfil" and a[1] in (*PERFILES, "normal"): perfil(a[1])
    elif len(a) == 2 and a[0] in ("repite", "acelera") and a[1] in ("si", "no"): globals()[a[0]](a[1] == "si")
    elif len(a) == 3 and a[0] == "volumen" and a[1].isdigit() and a[2].isdigit(): corre("pactl", "set-sink-input-volume", a[1], f"{min(100, int(a[2]))}%")
    elif a == ["instala"]:
        dice("info", "Instalando el grabador"); r = corre("flatpak", "install", "--noninteractive", "-y", "flathub", GSR, espera=1800)
        dice("bien", "Grabador listo") if r.returncode == 0 else dice("cuidado", "No se pudo instalar", "Revisa el internet")
    else: return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
