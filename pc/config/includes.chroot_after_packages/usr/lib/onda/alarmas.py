#!/usr/bin/python3 -I
"""Alarmas. Las despierta systemd, no un programa abierto: suenan aunque no haya ninguna ventana.

alarmas.py lista
alarmas.py pon '{"id"?, "h", "m", "dias": [0..6, lunes es 0], "nombre", "si"}'
alarmas.py quita ID | suena ID | calla ID | pospone ID MINUTOS
"""
import datetime, json, os, re, signal, subprocess, sys, time
sys.dont_write_bytecode = True
C = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")); F = f"{C}/onda/alarmas.json"; U = f"{C}/systemd/user"
RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"; DIAS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
SONIDOS = ("/usr/share/sounds/ocean/stereo/alarm-clock-elapsed.oga", "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga")
class Mal(Exception): pass


def corre(*o, espera=15):
    try: return subprocess.run(o, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=espera)
    except (OSError, subprocess.TimeoutExpired): return subprocess.CompletedProcess(o, 1, "")
def lee():
    try:
        with open(F, encoding="utf-8") as f: v = json.load(f)
        return v if isinstance(v, list) else []
    except (OSError, ValueError): return []
def escribe(v):
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F + ".n", "w", encoding="utf-8") as f: json.dump(v, f, ensure_ascii=False)
    os.replace(F + ".n", F)
def proxima(a, ya=None):
    ya = ya or datetime.datetime.now()
    for n in range(8):
        d = (ya + datetime.timedelta(days=n)).replace(hour=a["h"], minute=a["m"], second=0, microsecond=0)
        if d > ya and (not a["dias"] or d.weekday() in a["dias"]): return d
def de(i): return next((a for a in lee() if a["id"] == i), None)
def valida(i):
    if not re.fullmatch(r"[a-f0-9]{8}", i): raise Mal("Esa alarma no existe")
    return i
def unidad(i): return f"onda-alarma-{valida(i)}.timer"
def quita_unidad(i):
    corre("systemctl", "--user", "stop", unidad(i))
    for f in (f"{U}/timers.target.wants/{unidad(i)}", f"{U}/{unidad(i)}"):
        if os.path.lexists(f): os.unlink(f)
def pon_unidad(a):
    d = proxima(a); cuando = f"{','.join(DIAS[x] for x in sorted(a['dias']))} *-*-* {a['h']:02}:{a['m']:02}:00" if a["dias"] else f"{d:%Y-%m-%d %H:%M}:00"
    os.makedirs(f"{U}/timers.target.wants", exist_ok=True)
    with open(f"{U}/{unidad(a['id'])}", "w") as f: f.write(f"[Unit]\nDescription=Alarma de Onda\n[Timer]\nOnCalendar={cuando}\nAccuracySec=1s\nUnit=onda-alarma@{a['id']}.service\n[Install]\nWantedBy=timers.target\n")
    l = f"{U}/timers.target.wants/{unidad(a['id'])}"; os.path.lexists(l) or os.symlink(f"../{unidad(a['id'])}", l)


def lista():
    v = []; todas = lee()
    # Una de una sola vez cuya hora paso con la PC apagada ya no va a sonar: se muestra apagada, no como si faltara un dia
    for a in todas:
        if a["si"] and not a["dias"] and a.get("cuando", 0) and time.time() > a["cuando"] + 660: a["si"] = False; quita_unidad(a["id"]); escribe(todas)
    for a in todas:
        d = proxima(a) if a["si"] else None; v.append({**a, "falta": round((d - datetime.datetime.now()).total_seconds() / 60) if d else None})
    return {"l": sorted(v, key=lambda a: (a["h"], a["m"]))}
def pon(d):
    try: h, m, dias = int(d["h"]), int(d["m"]), sorted({int(x) for x in d.get("dias") or []})
    except (KeyError, TypeError, ValueError): raise Mal("Esa hora no la entendí") from None
    if not (0 <= h < 24 and 0 <= m < 60 and all(0 <= x < 7 for x in dias)): raise Mal("Esa hora no existe")
    i = valida(d["id"]) if d.get("id") else os.urandom(4).hex(); a = {"id": i, "h": h, "m": m, "dias": dias, "nombre": " ".join(str(d.get("nombre") or "").split())[:60], "si": bool(d.get("si", True))}; a["cuando"] = int(proxima(a).timestamp())
    escribe([x for x in lee() if x["id"] != i] + [a]); quita_unidad(i)
    if a["si"]: pon_unidad(a)
    corre("systemctl", "--user", "daemon-reload")
    if a["si"] and corre("systemctl", "--user", "start", unidad(i)).returncode:
        quita_unidad(i); escribe([{**x, "si": x["si"] and x["id"] != i} for x in lee()]); raise Mal("El sistema no aceptó la alarma. La dejé apagada")
    p = proxima(a); return {**a, "falta": round((p - datetime.datetime.now()).total_seconds() / 60)}
def quita(i): quita_unidad(i); escribe([a for a in lee() if a["id"] != i]); corre("systemctl", "--user", "daemon-reload"); return {"si": True}


def volumen(): m = re.search(r"([\d.]+)(.*MUTED)?", corre("wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@").stdout); return (float(m[1]), bool(m[2])) if m else None
def suena(i):
    a = de(valida(i)) or {"id": i, "h": 0, "m": 0, "dias": [], "nombre": "", "si": False}; marca = f"{RUN}/onda-alarma-{i}"
    pospuesta = f"{RUN}/onda-pospuesta-{i}"; ahora = datetime.datetime.now(); tarde = (ahora.hour * 60 + ahora.minute - a["h"] * 60 - a["m"]) % 1440
    if a["si"] and not a["dias"]: escribe([{**x, "si": False} if x["id"] == i else x for x in lee()]); quita_unidad(i)     # la de una sola vez ya cumplio
    if os.path.exists(pospuesta): os.unlink(pospuesta)
    elif 10 < tarde and de(i):   # la PC estaba suspendida a esa hora: sonar ahora solo asustaria
        corre("notify-send", "-a", "Alarmas", "-i", "onda-alarmas", "Se pasó una alarma", f"{a['nombre'] or 'Alarma'}, {hora(a)}. La PC estaba suspendida."); return None
    with open(marca, "w") as f: f.write(str(os.getpid()))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    subprocess.Popen(["onda-alarmas", "suena-" + i], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    corre("gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": "reloj", "titulo": a["nombre"] or "Alarma", "texto": hora(a)}, ensure_ascii=False))
    antes = volumen(); s = next((x for x in SONIDOS if os.path.exists(x)), None); t = time.time()
    # Una alarma muda no sirve: si estaba en silencio se le sube, y al final queda como estaba
    if antes and (antes[1] or antes[0] < 0.35): corre("wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"); corre("wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "0.45")
    try:
        while os.path.exists(marca) and time.time() - t < 600:
            if s: corre("pw-play", "--volume", f"{min(1, 0.35 + (time.time() - t) / 40):.2f}", s, espera=20)
            time.sleep(0.6 if s else 2)
    finally:
        if antes and (antes[1] or antes[0] < 0.35): corre("wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{antes[0]:.2f}"); antes[1] and corre("wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1")
        if os.path.exists(marca): os.unlink(marca)
def calla(i):
    f = f"{RUN}/onda-alarma-{valida(i)}"; os.path.exists(f) and os.unlink(f); corre("systemctl", "--user", "kill", "--signal=TERM", f"onda-alarma@{i}.service"); return {"si": True}
def pospone(i, n):
    calla(i)
    with open(f"{RUN}/onda-pospuesta-{i}", "w") as f: f.write(str(n))
    r = corre("systemd-run", "--user", "--collect", f"--unit=onda-pospone-{valida(i)}-{int(time.time())}", f"--on-active={int(n)}min", "--timer-property=AccuracySec=1s", "systemctl", "--user", "start", f"onda-alarma@{i}.service")
    if r.returncode: raise Mal("No pude posponerla")
    return {"si": True}
def hora(a):
    try: h24 = re.search(r"^\[Hora\][^\[]*^h24=true", open(f"{C}/ondarc", encoding="utf-8").read(), re.M | re.S)
    except OSError: h24 = None
    return f"{a['h']:02}:{a['m']:02}" if h24 else f"{(a['h'] - 1) % 12 + 1}:{a['m']:02} {'a. m.' if a['h'] < 12 else 'p. m.'}"


def main(a):
    if a == ["lista"]: return lista()
    if len(a) == 2 and a[0] == "pon":
        try: d = json.loads(a[1])
        except ValueError: raise Mal("No entendí esa alarma") from None
        return pon(d)
    if len(a) == 2 and a[0] in ("quita", "suena", "calla"): return {"quita": quita, "suena": suena, "calla": calla}[a[0]](a[1])
    if len(a) == 3 and a[0] == "pospone" and a[2].isdigit() and 0 < int(a[2]) <= 60: return pospone(a[1], a[2])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: r = main(sys.argv[1:]); r is None or print(json.dumps(r, ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
