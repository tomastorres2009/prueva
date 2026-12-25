#!/usr/bin/python3 -I
"""Estudio: concentracion por vueltas, tarjetas para memorizar y horario de clases.

estudio.py estado | concentra [MIN DESCANSO VUELTAS] | para | corre MIN DESCANSO VUELTAS (lo usa el sistema)
estudio.py mazos | mazo NOMBRE | agrega NOMBRE (por la entrada, renglones «frente ; dorso») | respondi NOMBRE N bien|casi|mal | quita NOMBRE N | borra NOMBRE
estudio.py clases | clase JSON | sinclase ID | avisa
"""
import datetime, fcntl, json, os, re, signal, subprocess, sys, time
G = os.path.expanduser("~/.local/share/onda/estudio.json"); RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"; E = f"{RUN}/onda-concentra.json"; DIAS = "lunes martes miércoles jueves viernes sábado domingo".split()
CAJAS = [0, 1, 3, 7, 16, 35, 90]     # dias hasta volver a preguntar
class Mal(Exception): pass
class Todo:
    """Lee, deja cambiar y guarda, sin que dos ventanas se pisen."""
    def __enter__(s):
        os.makedirs(os.path.dirname(G), exist_ok=True); s.l = open(G + ".llave", "w"); fcntl.flock(s.l, fcntl.LOCK_EX)
        try:
            with open(G, encoding="utf-8") as f: s.d = json.load(f)
        except (OSError, ValueError): s.d = {}
        for k, v in (("dias", {}), ("mazos", {}), ("clases", [])): s.d.setdefault(k, v)
        s.antes = json.dumps(s.d); return s.d
    def __exit__(s, e, *_):
        if not e and json.dumps(s.d) != s.antes:
            with open(G + ".n", "w", encoding="utf-8") as f: json.dump(s.d, f, ensure_ascii=False)
            os.replace(G + ".n", G)
        s.l.close()
def isla(t, x="", tipo="reloj"): subprocess.run(["gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": tipo, "titulo": t, "texto": x}, ensure_ascii=False)], capture_output=True, timeout=5)
def suena():
    for f in ("/usr/share/sounds/Onda/stereo/complete.oga", "/usr/share/sounds/ocean/stereo/completion-success.oga", "/usr/share/sounds/freedesktop/stereo/complete.oga"):
        if os.path.exists(f): subprocess.Popen(["paplay", f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return
def ahora():
    try:
        with open(E) as f: d = json.load(f)
        os.kill(d["pid"], 0); return d
    except (OSError, ValueError, KeyError): return None
def hoy(): return datetime.date.today()
def estado():
    with Todo() as d: x = d["dias"]; s = [{"dia": DIAS[(hoy() - datetime.timedelta(days=i)).weekday()][:3], "min": round(x.get((hoy() - datetime.timedelta(days=i)).isoformat(), 0))} for i in range(6, -1, -1)]; r = 0
    k = hoy() if x.get(hoy().isoformat(), 0) >= 1 else hoy() - datetime.timedelta(days=1)
    while x.get(k.isoformat(), 0) >= 1: r += 1; k -= datetime.timedelta(days=1)
    return {"va": ahora(), "semana": s, "racha": r}
def concentra(m, d, v):
    para(); subprocess.run(["systemd-run", "--user", "--collect", "--quiet", "--unit=onda-concentra", "/usr/bin/python3", "-I", os.path.abspath(__file__), "corre", str(m), str(d), str(v)], check=False, timeout=10)
    for _ in range(20):
        if ahora(): break
        time.sleep(.1)
    return estado()
def para():
    x = ahora()
    if x:
        os.kill(x["pid"], signal.SIGTERM)
        for _ in range(20):
            if not ahora(): break
            time.sleep(.1)
def corre(m, d, v):
    from gi.repository import Gio, GLib
    b = Gio.bus_get_sync(Gio.BusType.SESSION, None); calla = [None]
    def silencio(si):
        try:
            if si and calla[0] is None: calla[0] = b.call_sync("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications", "Inhibit", GLib.Variant("(ssa{sv})", ("onda-alarmas", "Concentración", {})), None, 0, 3000, None).unpack()[0]
            elif not si and calla[0] is not None: b.call_sync("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications", "UnInhibit", GLib.Variant("(u)", (calla[0],)), None, 0, 3000, None); calla[0] = None
        except GLib.Error: pass
    emp = [None]
    def suma():
        if emp[0] is None: return
        t = (time.time() - emp[0]) / 60; emp[0] = None
        if t > .5:
            with Todo() as x: k = hoy().isoformat(); x["dias"][k] = round(x["dias"].get(k, 0) + t, 1)
    def sale(*_):
        suma(); silencio(False)
        try: os.unlink(E)
        except OSError: pass
        os._exit(0)
    signal.signal(signal.SIGTERM, sale)
    def fase(q, n, i):
        with open(E + ".n", "w") as f: json.dump({"pid": os.getpid(), "fase": q, "fin": time.time() + n * 60, "dura": n * 60, "vuelta": i, "de": v}, f)
        os.replace(E + ".n", E); time.sleep(n * 60)
    for i in range(1, v + 1):
        silencio(True); emp[0] = time.time(); isla("A concentrarse", f"{m} minutos sin avisos"); fase("trabajo", m, i); suma(); silencio(False); suena()
        if i < v: isla("Descansa", f"{d} minutos. Van {i} de {v}"); fase("descanso", d, i); suena()
    isla("Terminaste", f"{m * v} minutos de estudio", "bien"); sale()
def mazos():
    h = hoy().isoformat()
    with Todo() as d: return [{"nombre": k, "cuantas": len(v), "tocan": sum(x.get("toca", h) <= h for x in v), "sabe": sum(x.get("caja", 0) >= 4 for x in v)} for k, v in sorted(d["mazos"].items(), key=lambda z: z[0].lower())]
def nombre(n):
    n = re.sub(r"\s+", " ", n).strip()[:40]
    if not n: raise Mal("Ponle un nombre")
    return n
def agrega(n, t):
    n = nombre(n); v = []
    for l in t.split("\n"):
        p = re.split(r"\s*(?:;|\t| = )\s*", l.strip(), maxsplit=1)
        if len(p) == 2 and p[0] and p[1]: v.append({"f": p[0][:400], "d": p[1][:800]})
    if t.strip() and not v: raise Mal("Escribe una por renglón, así: hola ; hello")
    with Todo() as d: m = d["mazos"].setdefault(n, []); ya = {x["f"] for x in m}; m += [x for x in v if x["f"] not in ya]
    return {"nombre": n, "nuevas": len(v)}
def respondi(n, i, c):
    with Todo() as d:
        try: x = d["mazos"][n][int(i)]
        except (KeyError, IndexError, ValueError): raise Mal("Esa tarjeta ya no está") from None
        k = x.get("caja", 0); x["caja"] = min(len(CAJAS) - 1, k + 1) if c == "bien" else max(0, k - 1) if c == "casi" else 0
        x["toca"] = (hoy() + datetime.timedelta(days=CAJAS[x["caja"]] if c != "casi" else 1)).isoformat() if c != "mal" else hoy().isoformat()
    return {"si": True}
def clases():
    with Todo() as d: return sorted(d["clases"], key=lambda c: (c["dia"], c["de"]))
def clase(j):
    try: c = json.loads(j); q = nombre(c["que"]); di = int(c["dia"]); a, b = c["de"], c["a"]
    except (ValueError, KeyError, TypeError): raise Mal("Faltan datos de la clase") from None
    if not 0 <= di <= 6 or not all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x) for x in (a, b)) or a >= b: raise Mal("La clase tiene que terminar después de empezar")
    with Todo() as d: i = c.get("id") or f"{time.time_ns():x}"; d["clases"] = [x for x in d["clases"] if x["id"] != i] + [{"id": i, "que": q, "dia": di, "de": a, "a": b, "donde": str(c.get("donde", ""))[:60], "tono": c.get("tono") if re.fullmatch(r"#[0-9a-f]{6}", str(c.get("tono"))) else "#2f73c4"}]
    reloj(); return {"id": i}
def reloj():
    with Todo() as d: hay = bool(d["clases"])
    subprocess.run(["systemctl", "--user", "enable" if hay else "disable", "--now", "onda-clases.timer"], capture_output=True, timeout=10)
def avisa():
    h = datetime.datetime.now(); m = h.hour * 60 + h.minute
    for c in clases():
        f = int(c["de"][:2]) * 60 + int(c["de"][3:]) - m
        if c["dia"] == h.weekday() and 5 < f <= 10: subprocess.run(["notify-send", "-a", "Estudio", "-i", "onda-estudio", f"{c['que']} empieza a las {c['de']}", c["donde"] or f"En {f} minutos"], timeout=5)
def main(a):
    if a == ["estado"]: return estado()
    if a[:1] == ["concentra"] and len(a) in (1, 4):
        t = [int(x) if x.isdigit() else 0 for x in a[1:]] or [25, 5, 4]
        if not (1 <= t[0] <= 180 and 1 <= t[1] <= 60 and 1 <= t[2] <= 12): raise Mal("Van minutos, descanso y vueltas: 25 5 4")
        return concentra(*t)
    if a == ["para"]: para(); return estado()
    if a[:1] == ["corre"] and len(a) == 4: return corre(*map(int, a[1:]))
    if a == ["mazos"]: return mazos()
    if len(a) == 2 and a[0] == "mazo":
        with Todo() as d: return [{**x, "n": i} for i, x in enumerate(d["mazos"].get(a[1], []))]
    if len(a) == 2 and a[0] == "agrega": return agrega(a[1], sys.stdin.read(300000))
    if len(a) == 4 and a[0] == "respondi" and a[3] in ("bien", "casi", "mal"): return respondi(*a[1:])
    if len(a) == 3 and a[0] == "quita" and a[2].isdigit():
        with Todo() as d: m = d["mazos"].get(a[1], []); int(a[2]) < len(m) and m.pop(int(a[2]))
        return {"si": True}
    if len(a) == 2 and a[0] == "borra":
        with Todo() as d: d["mazos"].pop(a[1], None)
        return {"si": True}
    if a == ["clases"]: return clases()
    if len(a) == 2 and a[0] == "clase": return clase(a[1])
    if len(a) == 2 and a[0] == "sinclase":
        with Todo() as d: d["clases"] = [x for x in d["clases"] if x["id"] != a[1]]
        reloj(); return {"si": True}
    if a == ["avisa"]: return avisa()
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
