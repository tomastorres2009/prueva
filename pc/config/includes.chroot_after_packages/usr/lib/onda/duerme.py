#!/usr/bin/python3 -I
"""Dormir y despertar. En algunas notebooks de juego la PC se duerme y no vuelve; Onda se da cuenta y cambia de plan sola.

duerme.py antes | despues    lo llama el sistema al dormirse y al despertar
duerme.py enciende           al prender: ¿la ultima vez se durmio y no volvio?
duerme.py estado | normal    JSON; «normal» olvida los fallos y vuelve a dormir como siempre (con permisos)
duerme.py cuenta             en la sesion: lo dice en la isla

Primer fallo: la proxima vez enciende con el otro nucleo. Segundo: ya no se duerme, solo apaga la pantalla y bloquea.
"""
import glob, json, os, subprocess, sys, time
D = os.environ.get("ONDA_DUERME") or "/var/lib/onda"; F, M = D + "/duerme.json", D + "/durmiendo"; N = "/usr/lib/onda/nucleo.sh"; TAPA = "/etc/systemd/sleep.conf.d/onda-no-duerme.conf"
def lee(r, d=""):
    try:
        with open(r) as f: return f.read().strip()
    except OSError: return d
def corre(*o, espera=180):
    try: r = subprocess.run(o, capture_output=True, text=True, timeout=espera, stdin=subprocess.DEVNULL); return r.returncode, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return 1, ""
def ficha():
    try: d = json.loads(lee(F)); return d if isinstance(d, dict) else {}
    except ValueError: return {}
def guarda(d):
    os.makedirs(D, exist_ok=True)
    with open(F + ".n", "w") as f: json.dump(d, f, ensure_ascii=False)
    os.chmod(F + ".n", 0o644); os.replace(F + ".n", F)
def encendido(): return lee("/proc/sys/kernel/random/boot_id")
def pila():
    v = [int(x) for x in (lee(d + "/capacity") for d in glob.glob("/sys/class/power_supply/BAT*")) if x.isdigit()]
    enchufada = any(lee(d + "/online") == "1" for d in glob.glob("/sys/class/power_supply/A[CD]*"))
    return 100 if enchufada or not v else max(v)


def antes(que="suspend"):
    # Hibernar apaga la PC a proposito: ahi encender de nuevo es lo normal
    if "hibernate" in que: return
    with open(M, "w") as f: json.dump({"encendido": encendido(), "cuando": time.time(), "pila": pila(), "nucleo": os.uname().release}, f); f.flush(); os.fsync(f.fileno())
def despues():
    if os.path.exists(M): os.unlink(M)
    d = ficha()
    if not d.get("plan"): d["bien"] = d.get("bien", 0) + 1
    # Tres veces seguidas bien: lo de antes ya no cuenta
    elif d.get("plan") == "nucleo": d["bien"] = d.get("bien", 0) + 1
    if d.get("bien", 0) >= 3: d["fallos"] = 0
    guarda(d)


def enciende():
    try: x = json.loads(lee(M) or "{}")
    except ValueError: x = {}
    if not x: return
    os.unlink(M)
    if x.get("encendido") == encendido(): return
    # Se quedo sin bateria durmiendo: eso no es un fallo
    if x.get("pila", 100) <= 12 or (x.get("pila", 100) < 100 and time.time() - x.get("cuando", 0) > 10 * 3600): return
    d = ficha(); d["fallos"] = d.get("fallos", 0) + 1; d["bien"] = 0; d["contado"] = False
    estable = x.get("nucleo", "").startswith("6.12.")
    if d["fallos"] == 1 and estable and "nuevo " in corre(N, "cuales")[1] and corre(N, "usa", "nuevo")[0] == 0: d["plan"] = "nucleo"
    elif d["fallos"] >= 2: d["plan"] = "pantalla"; tapa(True)
    else: d["plan"] = "mira"
    guarda(d)
def tapa(si):
    if si:
        os.makedirs(os.path.dirname(TAPA), exist_ok=True)
        with open(TAPA, "w") as f: f.write("# Onda: esta PC no despierta bien. Se quita en Ajustes, Bateria.\n[Sleep]\nAllowSuspend=no\nAllowHybridSleep=no\nAllowSuspendThenHibernate=no\n")
    elif os.path.exists(TAPA): os.unlink(TAPA)
    corre("systemctl", "daemon-reload")


def cuenta():
    """En la sesion: lo cuenta una vez, y si ya no se duerme deja la tapa y la espera en apagar la pantalla."""
    d = ficha(); cf = os.path.expanduser("~/.config/onda/duerme"); visto = lee(cf); p = d.get("plan") or ""; ahora = f"{p}{d.get('fallos', 0)}"
    if p == "pantalla" or visto.startswith("pantalla"):
        for g in ("AC", "Battery", "LowBattery"):
            for k, v, n in (("LidAction", "32", "1"), ("AutoSuspendAction", "0", "1")): corre("kwriteconfig6", "--file", "powerdevilrc", "--group", g, "--group", "SuspendAndShutdown", "--key", k, v if p == "pantalla" else n)
        corre("dbus-send", "--session", "--type=method_call", "--dest=org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement.reparseConfiguration")
    if not p or visto == ahora:
        if not p and visto: os.unlink(cf)
        return
    a = {"nucleo": ("La PC no despertó la última vez", "La próxima vez que enciendas uso otro núcleo"), "pantalla": ("Ya no se va a dormir", "No despierta bien: al cerrar la tapa se bloquea"), "mira": ("La PC no despertó la última vez", "Si pasa de nuevo, dejo de dormirla")}[p]
    os.makedirs(os.path.dirname(cf), exist_ok=True)
    with open(cf, "w") as f: f.write(ahora)
    for _ in range(8):
        if corre("busctl", "--user", "call", "org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", "s", json.dumps({"tipo": "cuidado", "titulo": a[0], "texto": a[1]}, ensure_ascii=False))[0] == 0: return
        time.sleep(5)


def main(a):
    if a[:1] == ["antes"]: antes(*a[1:2])
    elif a == ["despues"]: despues()
    elif a == ["enciende"]: enciende()
    elif a == ["cuenta"]: cuenta()
    elif a == ["estado"]: d = ficha(); print(json.dumps({"plan": d.get("plan") or "", "fallos": d.get("fallos", 0), "puede": "mem" in lee("/sys/power/state")}, ensure_ascii=False))
    elif a == ["normal"]: tapa(False); guarda({}); print(json.dumps({"listo": True}))
    else: sys.exit(__doc__)
if __name__ == "__main__": main(sys.argv[1:])
