#!/usr/bin/python3 -I
"""Android dentro de Onda (Waydroid). android.py estado | celular [PAQUETE] | forma celular|ventanas | abre [PAQUETE] | completo | instala ARCHIVO.apk | quita PAQUETE | apaga | porque   (JSON; porque: que le pasa si no abre)
Android solo gasta memoria mientras se usa: despierta al abrir algo y se apaga desde su ventana."""
import configparser, glob, json, os, re, subprocess, sys, time, zipfile
CASA = os.path.expanduser("~"); APPS = CASA + "/.local/share/applications"
PROPIAS = {"com.android.settings", "com.android.documentsui", "com.android.vending"}


def corre(*o, espera=30):
    try: return subprocess.run(o, capture_output=True, text=True, timeout=espera)
    except (OSError, subprocess.TimeoutExpired) as e: return subprocess.CompletedProcess(o, 1, "", str(e))


def grafica():
    """La que usa Android. Con NVIDIA sola no hay aceleracion."""
    v = []
    for n in sorted(glob.glob("/sys/class/drm/renderD*")):
        try:
            with open(n + "/device/uevent") as f: m = re.search(r"^DRIVER=(.+)$", f.read(), re.M)
        except OSError: continue
        if m: v.append(m[1])
    b = next((x for x in v if x != "nvidia"), "")
    return {"amdgpu": "AMD", "i915": "Intel", "xe": "Intel", "nouveau": "NVIDIA libre"}.get(b, b), "nvidia" in v


def cambio():
    """Se probo con otro controlador u otro nucleo: hay que probarlo de nuevo."""
    try:
        with open("/var/lib/onda/waydroid/probado") as f, open("/sys/module/nvidia/version") as g: return f.read().strip() != g.read().strip() + " " + os.uname().release
    except OSError: return False
def prendido(): return "RUNNING" in corre("waydroid", "status", espera=15).stdout


def lista():
    v = []
    for f in glob.glob(APPS + "/waydroid.*.desktop"):
        c = configparser.RawConfigParser(strict=False, interpolation=None); c.optionxform = str
        try: c.read(f); d = c["Desktop Entry"]
        except (configparser.Error, KeyError, OSError): continue
        p = os.path.basename(f)[9:-8]
        if p in ("app.install", "market"): continue
        v.append({"id": p, "nombre": d.get("Name", p), "icono": d.get("Icon", ""), "propia": p in PROPIAS or p.startswith(("com.android.", "org.lineageos."))})
    return sorted(v, key=lambda x: (x["propia"], x["nombre"].lower()))


def estado():
    if not os.path.exists("/usr/bin/waydroid"): return {"hay": False, "a_medias": bool(glob.glob("/var/lib/onda/waydroid/*.deb"))}
    c = configparser.ConfigParser(); g, nv = grafica()
    try: c.read("/var/lib/waydroid/waydroid.cfg")
    except (OSError, configparser.Error): pass
    listo = c.has_section("waydroid"); p = dict(c["properties"]) if c.has_section("properties") else {}
    return {"hay": True, "listo": listo, "prendido": listo and prendido(), "grafica": g, "solo_nvidia": nv and not g, "nvidia": os.path.exists("/usr/bin/waydroid-nvidia-setup"), "nvidia_cambio": cambio(), "arm": "ro.dalvik.vm.native.bridge" in p,
            "google": listo and "/usr/share" not in c["waydroid"].get("images_path", "/usr/share"), "apps": lista()}


DICE = (os.environ.get("XDG_RUNTIME_DIR") or "/tmp") + "/onda-android.txt"
def despierta():
    """Espera a que Android mismo avise que esta listo. Preguntarle por dentro mientras enciende lo deja trabado."""
    def listo():
        try:
            with open(DICE, errors="replace") as f: return "is ready" in f.read()
        except OSError: return prendido()      # lo prendio otro: ya estaba andando
    if prendido() and listo(): return
    if not prendido():
        with open(DICE, "w"): pass
        subprocess.run(["systemd-run", "--user", "--collect", "--quiet", "--unit=onda-android-sesion", "-p", f"StandardOutput=append:{DICE}", "-p", f"StandardError=append:{DICE}", "--setenv=PYTHONUNBUFFERED=1", "waydroid", "session", "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time(); dicho = 0
    while time.time() - t0 < 240:
        if listo(): time.sleep(1.5); return
        # Si su proceso se murio, esperar cuatro minutos no arregla nada: se dice que paso
        if time.time() - t0 > 4 and corre("systemctl", "--user", "is-active", "onda-android-sesion").stdout.strip() not in ("active", "activating") and not prendido(): break
        for s, t in ((25, "Sigue encendiendo. La primera vez tarda más"), (70, "Está tardando más de lo normal")):
            if time.time() - t0 > s > dicho: dicho = s; fase(t)
        time.sleep(1)
    print(json.dumps(porque(), ensure_ascii=False)); raise SystemExit(1)
def fase(t): print(json.dumps({"fase": t}, ensure_ascii=False), flush=True)
def duerme():
    """Apaga la sesion y espera a que de verdad este apagada: abrirla mientras se cierra la deja trabada."""
    corre("waydroid", "session", "stop", espera=40); corre("systemctl", "--user", "stop", "onda-android-sesion"); fin = time.time() + 25
    while prendido() and time.time() < fin: time.sleep(1)
    try: os.unlink(DICE)      # su «listo» era de la vez pasada
    except OSError: pass
    time.sleep(1.5)


def porque():
    """Lo que no deja abrir a Android, dicho claro, y si Onda lo puede arreglar. Mira de lo mas seguro a lo mas vago."""
    def lee(r):
        try:
            with open(r, errors="replace") as f: return f.read()
        except OSError: return ""
    def di(t, que="arregla"): return {"error": t, "arregla": que}
    d = lee(DICE)[-4000:]; r = lee("/var/lib/waydroid/waydroid.log")[-6000:]; g, nv = grafica(); c = configparser.ConfigParser()
    try: c.read("/var/lib/waydroid/waydroid.cfg")
    except (OSError, configparser.Error): pass
    p = dict(c["properties"]) if c.has_section("properties") else {}; propio = os.path.exists("/usr/bin/waydroid-nvidia-setup")
    m = re.search(r"MemAvailable:\s+(\d+)", lee("/proc/meminfo")); s = os.statvfs("/var/lib")
    if "binder" not in lee("/proc/filesystems") and corre("modinfo", "binder_linux").returncode: return di("El núcleo que estás usando no trae lo que Android necesita. Elige el Estable en Ajustes, Drivers y núcleo", "nucleo")
    if s.f_bavail * s.f_frsize < 8e8: return di("No queda espacio en el disco para Android", "")
    if propio and cambio(): return di("Cambió el controlador de tu NVIDIA y hay que probarlo otra vez con Android", "nvidia")
    if nv and not g and not propio and p.get("ro.hardware.egl") != "swiftshader": return di("Android estaba dibujando con una gráfica que no entiende")
    if m and int(m[1]) < 900000: return di("Falta memoria: cierra algunas ventanas o pestañas y prueba otra vez", "")
    if corre("systemctl", "is-active", "waydroid-container").stdout.strip() != "active": return di("El motor de Android está apagado")
    if re.search(r"[Bb]inder", d + r[-1500:]) and re.search(r"rror|ailed", d + r[-1500:]): return di("Android no pudo hablar con el núcleo de tu PC")
    return di("Android encendió, pero no mostró su pantalla" if prendido() else "Android no terminó de despertar")


def forma(): return corre("kreadconfig6", "--file", "ondarc", "--group", "Android", "--key", "forma", "--default", "celular").stdout.strip() or "celular"
def viste(f):
    """Como sale Android: en un telefono, o cada app en su ventana. Lo decide al empezar, asi que si estaba de la otra forma vuelve a empezar."""
    quiere = "false" if f == "celular" else "true"
    # Sin el fondo aparte: ese se queda del tamaño con que nacio (toda la pantalla) y taparia lo que hay alrededor del telefono
    P = {"persist.waydroid.multi_windows": quiere, "persist.waydroid.no_background_subsurface": "true" if f == "celular" else "false"}
    dice = {k: corre("waydroid", "prop", "get", k).stdout.strip() for k in P}
    if all(dice[k] == v or v == "false" and not dice[k] for k, v in P.items()): return
    for k, v in P.items(): corre("waydroid", "prop", "set", k, v)
    print(json.dumps({"fase": "Dándole forma de celular" if f == "celular" else "Preparando las ventanas"}, ensure_ascii=False), flush=True)
    duerme(); despierta()


def main(a):
    if a == ["porque"]: return porque()
    if a == ["estado"]: return {**estado(), "forma": forma()}
    if len(a) == 2 and a[0] == "forma" and a[1] in ("celular", "ventanas"): corre("kwriteconfig6", "--file", "ondarc", "--group", "Android", "--key", "forma", a[1]); return {"forma": a[1]}
    if a == ["descansa"]:
        # Al cerrar el telefono espera tres minutos por si lo vuelven a abrir; si no, Android se apaga y devuelve la memoria
        subprocess.run(["systemd-run", "--user", "--quiet", "--collect", "--unit=onda-android-descansa", "--on-active=180", "/usr/bin/python3", "-I", os.path.abspath(__file__), "duerme"], stderr=subprocess.DEVNULL); return {}
    if a == ["duerme"]:
        if corre("pgrep", "-x", "onda-celular").returncode: corre("waydroid", "session", "stop", espera=40)
        return {}
    e = estado()
    if not e["hay"]: return {"error": "Android no está instalado"}
    if a == ["apaga"]: corre("waydroid", "session", "stop", espera=40); return {"apagado": True}
    if not e["listo"]: return {"error": "Android se está preparando. Prueba en un minuto"}
    if a[0] == "instala" and len(a) == 2:
        f = os.path.abspath(os.path.expanduser(a[1].removeprefix("file://")))
        if not os.path.isfile(f): return {"error": "No encontré ese archivo"}
        try:
            with zipfile.ZipFile(f) as z: n = z.namelist()
        except (zipfile.BadZipFile, OSError): return {"error": "Ese archivo no es una app de Android"}
        if "AndroidManifest.xml" not in n: return {"error": "Es un paquete de varias piezas (XAPK o APKS). Hace falta el APK normal" if any(x.endswith(".apk") for x in n) else "Ese archivo no es una app de Android"}
        t = {x.split("/")[1] for x in n if x.startswith("lib/") and x.count("/") >= 2}
        if t and not t & {"x86", "x86_64"} and not e["arm"]: return {"error": "Esta app es solo para procesadores de celular. Activa «Apps para ARM» y vuelve a abrirla", "falta": "arm"}
        antes = {x["id"] for x in lista()}; despierta(); r = corre("waydroid", "app", "install", f, espera=240)
        if r.returncode: return {"error": "Android no quiso instalarla"}
        for _ in range(20):
            nueva = next((x for x in lista() if x["id"] not in antes), None)
            if nueva: return {"instalada": nueva}
            time.sleep(1)
        return {"instalada": {"nombre": os.path.basename(f)}}
    if a[0] == "celular" and (len(a) == 1 or len(a) == 2 and re.fullmatch(r"[A-Za-z][\w]*(\.[A-Za-z0-9_]+)+", a[1])):
        corre("systemctl", "--user", "stop", "onda-android-descansa.timer")
        if os.environ.get("ONDA_DE_NUEVO"): fase("Empezando Android otra vez"); duerme()
        despierta(); viste("celular")
        # Que la ventana la decida quien la mira: con un tamaño fijo, girarlo o agrandarlo no le llegaria
        for k in ("width", "height"):
            if corre("waydroid", "prop", "get", "persist.waydroid." + k).stdout.strip(): corre("waydroid", "prop", "set", "persist.waydroid." + k, "")
        subprocess.Popen(["waydroid", "show-full-ui"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        if len(a) == 2: time.sleep(2); corre("waydroid", "app", "launch", a[1], espera=40)
        return {"celular": True}
    if a[0] == "abre" and forma() == "celular": subprocess.Popen(["onda-celular", *a[1:]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); return {"abre": a[-1]}
    if a[0] in ("abre", "quita") and len(a) == 2 and re.fullmatch(r"[A-Za-z][\w]*(\.[A-Za-z0-9_]+)+", a[1]):
        despierta()
        if a[0] == "abre": viste("ventanas"); r = corre("waydroid", "app", "launch", a[1], espera=40); return {"abre": a[1]} if not r.returncode else {"error": "Esa app no abrió"}
        r = corre("waydroid", "app", "remove", a[1], espera=60); return {"quitada": a[1]} if not r.returncode else {"error": "No se pudo quitar"}
    if a in (["completo"], ["abre"]): despierta(); subprocess.Popen(["waydroid", "show-full-ui"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); return {"completo": True}
    return {"error": "No conozco esa orden"}


if __name__ == "__main__": r = main(sys.argv[1:] or ["estado"]); print(json.dumps(r, ensure_ascii=False)); sys.exit(1 if "error" in r else 0)
