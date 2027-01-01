#!/usr/bin/python3 -I
"""Dormir y despertar. En algunas notebooks de juego la PC se duerme y no vuelve, o vuelve con la pantalla negra; Onda se da cuenta y cambia de plan.

duerme.py antes | despues    lo llama el sistema al dormirse y al despertar
duerme.py confirma           tras despertar: espera a que alguien use la PC de verdad (desbloquearla cuenta)
duerme.py enciende | apaga   al prender y al apagar: ¿la ultima vez se durmio y nadie pudo seguir?
duerme.py sabido             este modelo se sabe que falla: arranca sin dormirse
duerme.py prueba             se duerme 20 segundos para ver si vuelve (con permisos)
duerme.py estado | normal    JSON; «normal» olvida todo y vuelve a dormir como siempre (con permisos)
duerme.py ya [callado]       en la sesion: lo que hace cada boton de suspender. Si esta PC tiene apagado el dormir, lo dice y deja probarlo, o queda en reposo
duerme.py cuenta             en la sesion: lo dice en la isla y ajusta la tapa

Planes: nucleo = la proxima vez enciende con el otro nucleo; mira = se espera a ver si se repite; pantalla = ya no se duerme, solo se bloquea.
"""
import glob, json, os, subprocess, sys, time
D = os.environ.get("ONDA_DUERME") or "/var/lib/onda"; F, M = D + "/duerme.json", D + "/durmiendo"; N = "/usr/lib/onda/nucleo.sh"; YO = "/usr/lib/onda/duerme.py"
TAPA = "/etc/systemd/sleep.conf.d/onda-no-duerme.conf"
def lee(r, d=""):
    try:
        with open(r) as f: return f.read().strip()
    except OSError: return d
def corre(*o, espera=180):
    try: r = subprocess.run(o, capture_output=True, text=True, timeout=espera, stdin=subprocess.DEVNULL); return r.returncode, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return 1, ""
def json_de(r):
    try: d = json.loads(lee(r)); return d if isinstance(d, dict) else {}
    except ValueError: return {}
def ficha(): return json_de(F)
def pon(r, d):
    os.makedirs(os.path.dirname(r), exist_ok=True)
    with open(r + ".n", "w") as f: json.dump(d, f, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
    os.chmod(r + ".n", 0o644); os.replace(r + ".n", r)
def encendido(): return lee("/proc/sys/kernel/random/boot_id")
def pila():
    v = [int(x) for x in (lee(d + "/capacity") for d in glob.glob("/sys/class/power_supply/BAT*")) if x.isdigit()]
    enchufada = any(lee(d + "/online") == "1" for d in glob.glob("/sys/class/power_supply/A[CD]*"))
    return 100 if enchufada or not v else max(v)
def personas():
    """Quien tiene un escritorio abierto: (numero, nombre)."""
    v = []
    for l in corre("loginctl", "list-users", "--no-legend", espera=10)[1].splitlines():
        p = l.split()
        if len(p) > 1 and p[0].isdigit() and int(p[0]) >= 1000 and os.path.exists(f"/run/user/{p[0]}/bus"): v.append((p[0], p[1]))
    return v
def como(u, *o): return corre("runuser", "-u", u[1], "--", "env", f"XDG_RUNTIME_DIR=/run/user/{u[0]}", f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{u[0]}/bus", *o, espera=60)
def bloqueada(): return any("true" in como(u, "busctl", "--user", "call", "org.freedesktop.ScreenSaver", "/ScreenSaver", "org.freedesktop.ScreenSaver", "GetActive")[1] for u in personas())


def antes(que="suspend"):
    # Hibernar apaga la PC a proposito: ahi encender de nuevo es lo normal
    if "hibernate" not in que: pon(M, {"fase": "durmiendo", "encendido": encendido(), "cuando": time.time(), "pila": pila(), "nucleo": os.uname().release})
def despues():
    """Linux volvio, pero eso no basta: en algunas la pantalla sigue negra. Hasta que alguien la use, queda en duda."""
    x = json_de(M)
    if not x: return
    pon(M, {**x, "fase": "volvio", "volvio": time.time(), "pila": pila()})
    corre("systemd-run", "--quiet", "--collect", "--no-block", "--unit=onda-desperto", YO, "confirma", espera=15)
def wifi():
    """Algunas Realtek despiertan sordas: la tarjeta esta, pero no oye ninguna red. Se quita su driver y se pone otra vez."""
    if "disabled" in corre("nmcli", "radio", "wifi", espera=10)[1]: return
    e = [l.split(":")[1] for l in corre("nmcli", "-t", "-f", "TYPE,STATE", "device", espera=10)[1].splitlines() if l.startswith("wifi:")]
    if any(not x.startswith(("unavailable", "unmanaged")) for x in e): return
    for d in glob.glob("/sys/bus/pci/devices/*"):
        if lee(d + "/class").startswith("0x0280") and os.path.exists(d + "/driver/module"):
            m = os.path.basename(os.path.realpath(d + "/driver/module")); corre("modprobe", "-r", m, espera=30); time.sleep(1); corre("modprobe", m, espera=30)
def confirma():
    t = time.time(); time.sleep(4); estuvo = bloqueada(); miro = False
    while time.time() - t < 3 * 3600:
        x = json_de(M)
        if x.get("fase") != "volvio": return
        if not miro and time.time() - t > 14: miro = True; wifi()
        if bloqueada(): estuvo = True
        # Quien escribe su clave ve la pantalla. Si no pide clave, cuatro minutos prendida: con la pantalla negra nadie espera tanto.
        elif estuvo or time.time() - t > 240: return bien()
        time.sleep(2)
def bien():
    if os.path.exists(M): os.unlink(M)
    d = ficha(); d["bien"] = d.get("bien", 0) + 1
    if d.pop("probando", None): d.update(plan="", sabido=False, fallos=0, anduvo=True)
    elif d["bien"] >= 3: d["fallos"] = 0; d["plan"] = "" if d.get("plan") == "mira" else d.get("plan", "")
    pon(F, d)
    for u in personas(): como(u, YO, "cuenta")


def enciende():
    x = json_de(M)
    if not x: return
    os.unlink(M)
    if x.get("encendido") == encendido(): return
    d = ficha(); prob = d.pop("probando", None)
    # Se quedo sin bateria: eso no es un fallo
    if not prob and (x.get("pila", 100) <= 12 or (x.get("fase") != "volvio" and x.get("pila", 100) < 100 and time.time() - x.get("cuando", 0) > 10 * 3600)): return pon(F, d)
    d["fallos"] = d.get("fallos", 0) + 1; d["bien"] = 0
    if prob or d["fallos"] >= 2 or d.get("plan") == "pantalla": d["plan"] = "pantalla"; tapa(True)
    elif x.get("nucleo", "").startswith("6.12.") and "nuevo " in corre(N, "cuales")[1] and corre(N, "usa", "nuevo")[0] == 0: d["plan"] = "nucleo"
    else: d["plan"] = "mira"
    pon(F, d)
def apaga():
    """Se apaga como siempre, desde el menu: si no estaba bloqueada, alguien la estaba usando."""
    if json_de(M).get("fase") == "volvio" and not bloqueada(): bien()


def tapa(si):
    if si:
        os.makedirs(os.path.dirname(TAPA), exist_ok=True)
        with open(TAPA, "w") as f: f.write("# Onda: esta PC no despierta bien. Se prueba y se quita en Ajustes, Bateria.\n[Sleep]\nAllowSuspend=no\nAllowHybridSleep=no\nAllowSuspendThenHibernate=no\n")
    elif os.path.exists(TAPA): os.unlink(TAPA)
def prueba():
    d = ficha(); d["probando"] = True; pon(F, d); tapa(False)
    # La placa la despierta sola: asi no hay que adivinar que tecla
    if corre("rtcwake", "-m", "no", "-s", "22")[0]: d.pop("probando"); d["plan"] == "pantalla" and tapa(True); pon(F, d); print(json.dumps({"error": "Esta PC no sabe despertarse sola"}, ensure_ascii=False)); return 1
    if corre("systemctl", "suspend")[0]: d.pop("probando"); d.get("plan") == "pantalla" and tapa(True); pon(F, d); print(json.dumps({"error": "Esta PC no se puede dormir"}, ensure_ascii=False)); return 1
    print(json.dumps({"listo": True}))


def cuenta():
    """En la sesion: lo cuenta una vez, y si no se va a dormir deja la tapa y la espera en bloquear."""
    d = ficha(); cf = os.path.expanduser("~/.config/onda/duerme"); visto = lee(cf); p = d.get("plan") or ""; ahora = f"{p}{d.get('fallos', 0)}" if p else ""
    if ahora == visto: return
    if p == "pantalla" or visto.startswith("pantalla"):
        for g in ("AC", "Battery", "LowBattery"):
            for k, v, n in (("LidAction", "32", "1"), ("AutoSuspendAction", "0", "1")): corre("kwriteconfig6", "--file", "powerdevilrc", "--group", g, "--group", "SuspendAndShutdown", "--key", k, v if p == "pantalla" else n)
        for q in ("reparseConfiguration", "refreshStatus"): corre("dbus-send", "--session", "--type=method_call", "--dest=org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement." + q)
    os.makedirs(os.path.dirname(cf), exist_ok=True)
    with open(cf, "w") as f: f.write(ahora)
    if not p: a = ("bien", "Tu PC sí despierta", "Al cerrar la tapa ya se duerme") if visto.startswith("pantalla") else None
    elif p == "pantalla" and d.get("sabido") and not d.get("fallos"): a = ("info", "Al cerrar la tapa se bloquea", "En tu modelo, dormir puede fallar. Pruébalo en Batería")
    else: a = ("cuidado", *{"nucleo": ("La PC no despertó la última vez", "Desde ahora enciende con otro núcleo"), "pantalla": ("Ya no se va a dormir", "No despierta bien: al cerrar la tapa se bloquea"), "mira": ("La PC no despertó la última vez", "Si pasa de nuevo, dejo de dormirla")}[p])
    for _ in range(8 if a else 0):
        if corre("busctl", "--user", "call", "org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", "s", json.dumps({"tipo": a[0], "titulo": a[1], "texto": a[2]}, ensure_ascii=False))[0] == 0: return
        time.sleep(5)


def reposo():
    """Lo mas parecido a dormir sin dormirse: bloqueada y con la pantalla apagada. Vuelve al tocar cualquier tecla."""
    corre("loginctl", "lock-session", espera=10); time.sleep(2.5); return corre("kscreen-doctor", "--dpms", "off", espera=15)[0]
def avisa(tipo, t, x):
    if corre("busctl", "--user", "call", "org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", "s", json.dumps({"tipo": tipo, "titulo": t, "texto": x}, ensure_ascii=False), espera=10)[0]: corre("notify-send", "-a", "Onda", t, x, espera=10)
def ya(callado=False):
    if not os.path.exists(TAPA):
        if corre("systemctl", "suspend", espera=60)[0] == 0: return 0
        if callado: return reposo()
        avisa("cuidado", "No se pudo suspender", "Algo no la deja dormir. La dejo bloqueada"); time.sleep(2); return reposo()
    if callado or ficha().get("fallos"): return reposo()       # ya fallo de verdad: no se insiste
    q = {"titulo": "Suspender está apagado en tu PC", "tipo": "menu", "texto": "En este modelo la pantalla a veces no vuelve al despertar. Podemos probar si la tuya sí: se duerme y vuelve sola en unos 20 segundos.", "opciones": [
        {"id": "reposo", "dice": "Dejarla en reposo", "abajo": "Se bloquea y apaga la pantalla. Todo sigue abierto"},
        {"id": "prueba", "dice": "Probar a suspenderla", "abajo": "Guarda todo antes. Si queda negra más de un minuto, mantén el botón de encendido 10 segundos"}]}
    try: o = json.loads(corre("onda-pregunta", json.dumps(q, ensure_ascii=False), espera=300)[1] or "{}").get("id")
    except (ValueError, AttributeError): o = None
    if o == "reposo": return reposo()
    if o == "prueba":
        t = corre("pkexec", YO, "prueba", espera=120)[1]
        try: e = json.loads(t).get("error")
        except (ValueError, AttributeError): e = "No se pudo probar"
        if e: avisa("cuidado", "No se durmió", e); return 1
    return 0


def main(a):
    if a[:1] == ["antes"]: antes(*a[1:2])
    elif a in (["despues"], ["confirma"], ["enciende"], ["apaga"], ["cuenta"]): globals()[a[0]]()
    elif a in (["ya"], ["ya", "callado"]): return ya(len(a) > 1)
    elif a == ["sabido"]: ficha() or pon(F, {"plan": "pantalla", "sabido": True, "fallos": 0}); tapa(True)
    elif a == ["prueba"]: return prueba()
    elif a == ["estado"]: d = ficha(); print(json.dumps({"plan": d.get("plan") or "", "fallos": d.get("fallos", 0), "sabido": bool(d.get("sabido")), "anduvo": bool(d.get("anduvo"))}, ensure_ascii=False))
    elif a == ["normal"]: tapa(False); pon(F, {"anduvo": True}); print(json.dumps({"listo": True}))
    else: sys.exit(__doc__)
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
