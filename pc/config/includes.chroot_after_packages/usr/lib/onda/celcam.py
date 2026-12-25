#!/usr/bin/python3 -I
"""El celular como camara y microfono de la PC, por cable, con scrcpy.

celcam.py estado                 JSON: si hay celular, si dio permiso, y que esta puesto
celcam.py camara frente|atras | micro | pantalla | para camara|micro
"""
import json, os, re, subprocess, sys, time
CAM = "/dev/video20"; U = {"camara": "onda-cel-camara", "micro": "onda-cel-micro"}
class Mal(Exception): pass
def corre(*o, espera=15):
    try: return subprocess.run(o, capture_output=True, text=True, timeout=espera)
    except FileNotFoundError: raise Mal(f"Falta {o[0]}") from None
    except subprocess.TimeoutExpired: raise Mal("El celular no contesta. Desconecta el cable y prueba otra vez") from None
def anda(k): return corre("systemctl", "--user", "is-active", U[k]).stdout.strip() in ("active", "activating")
def estado():
    l = [x.split() for x in corre("adb", "devices", "-l").stdout.splitlines()[1:] if x.strip()]; d = next((x for x in l if x[1] == "device"), None); r = {"hay": bool(l), "permiso": bool(d), "nombre": "", "android": 0, "camara": anda("camara"), "micro": anda("micro"), "puede": os.path.exists(CAM)}
    if d:
        r["nombre"] = next((x[6:].replace("_", " ") for x in d if x.startswith("model:")), "Tu celular"); v = corre("adb", "-s", d[0], "shell", "getprop", "ro.build.version.sdk").stdout.strip(); r["android"] = int(v) if v.isdigit() else 0
    return r
def pon(k, a, amb=()):
    para(k); corre("systemctl", "--user", "reset-failed", U[k]); corre("systemd-run", "--user", "--collect", "--quiet", f"--unit={U[k]}", *(f"--setenv={x}" for x in amb), "scrcpy", *a)
    for _ in range(12):       # si no aguanta unos segundos, es que el celular no lo permite
        time.sleep(.5)
        if not anda(k): raise Mal("El celular no lo dejó. Mira si pide permiso en su pantalla")
def camara(lado):
    e = estado()
    if not e["permiso"]: raise Mal("Conecta el celular por cable y acepta el permiso")
    if e["android"] < 31: raise Mal("Hace falta Android 12 o más nuevo")
    if not e["puede"]: raise Mal("Falta el módulo de cámara. Reinicia la PC y prueba otra vez")
    pon("camara", ["--video-source=camera", f"--camera-facing={'front' if lado == 'frente' else 'back'}", "--camera-size=1280x720", "--no-audio", "--no-window", f"--v4l2-sink={CAM}"]); return estado()
def micro():
    e = estado()
    if not e["permiso"]: raise Mal("Conecta el celular por cable y acepta el permiso")
    if e["android"] < 30: raise Mal("Hace falta Android 11 o más nuevo")
    if "onda_celular" not in corre("pactl", "list", "short", "sinks").stdout:
        corre("pactl", "load-module", "module-null-sink", "sink_name=onda_celular", "sink_properties=device.description=Celular")
        corre("pactl", "load-module", "module-remap-source", "master=onda_celular.monitor", "source_name=onda_celular_micro", "source_properties=device.description=Micrófono\\ del\\ celular")
    pon("micro", ["--no-video", "--no-window", "--audio-source=mic", "--audio-buffer=60"], ("PULSE_SINK=onda_celular", "SDL_AUDIODRIVER=pulseaudio")); return estado()
def para(k):
    corre("systemctl", "--user", "stop", U[k], espera=20)
    if k == "micro":
        for l in corre("pactl", "list", "short", "modules").stdout.splitlines():
            if "onda_celular" in l and "module-remap-source" in l: corre("pactl", "unload-module", l.split()[0])
        for l in corre("pactl", "list", "short", "modules").stdout.splitlines():
            if "sink_name=onda_celular" in l: corre("pactl", "unload-module", l.split()[0])
def main(a):
    if a == ["estado"]: return estado()
    if len(a) == 2 and a[0] == "camara" and a[1] in ("frente", "atras"): return camara(a[1])
    if a == ["micro"]: return micro()
    if a == ["pantalla"]:
        if not estado()["permiso"]: raise Mal("Conecta el celular por cable y acepta el permiso")
        subprocess.Popen(["scrcpy", "--stay-awake", "--turn-screen-off", "--window-title", "Mi celular"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); return estado()
    if len(a) == 2 and a[0] == "para" and a[1] in U: para(a[1]); return estado()
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
