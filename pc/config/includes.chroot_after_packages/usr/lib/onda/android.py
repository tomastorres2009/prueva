#!/usr/bin/python3 -I
"""Android dentro de Onda (Waydroid). android.py estado | abre [PAQUETE] | completo | instala ARCHIVO.apk | quita PAQUETE | apaga   (JSON)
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
    if not os.path.exists("/usr/bin/waydroid"): return {"hay": False}
    c = configparser.ConfigParser(); g, nv = grafica()
    try: c.read("/var/lib/waydroid/waydroid.cfg")
    except (OSError, configparser.Error): pass
    listo = c.has_section("waydroid"); p = dict(c["properties"]) if c.has_section("properties") else {}
    return {"hay": True, "listo": listo, "prendido": listo and prendido(), "grafica": g, "solo_nvidia": nv and not g, "arm": "ro.dalvik.vm.native.bridge" in p,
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
    fin = time.time() + 240
    while time.time() < fin:
        if listo(): time.sleep(1.5); return
        time.sleep(1)
    print(json.dumps({"error": "Android no terminó de despertar"}, ensure_ascii=False)); raise SystemExit(1)


def main(a):
    if a == ["estado"]: return estado()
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
    if a[0] in ("abre", "quita") and len(a) == 2 and re.fullmatch(r"[A-Za-z][\w]*(\.[A-Za-z0-9_]+)+", a[1]):
        despierta()
        if a[0] == "abre": r = corre("waydroid", "app", "launch", a[1], espera=40); return {"abre": a[1]} if not r.returncode else {"error": "Esa app no abrió"}
        r = corre("waydroid", "app", "remove", a[1], espera=60); return {"quitada": a[1]} if not r.returncode else {"error": "No se pudo quitar"}
    if a in (["completo"], ["abre"]): despierta(); subprocess.Popen(["waydroid", "show-full-ui"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); return {"completo": True}
    return {"error": "No conozco esa orden"}


if __name__ == "__main__": r = main(sys.argv[1:] or ["estado"]); print(json.dumps(r, ensure_ascii=False)); sys.exit(1 if "error" in r else 0)
