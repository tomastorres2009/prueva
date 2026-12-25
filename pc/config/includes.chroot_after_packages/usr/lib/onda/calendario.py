#!/usr/bin/python3 -I
"""El calendario: lo que tienes y los festivos. Los avisos los da el sistema, aunque la app este cerrada.

calendario.py entre AAAA-MM-DD AAAA-MM-DD | viene [N] | pon JSON | quita ID | avisa
calendario.py cuentas | suma ENLACE | resta ID | trae       calendarios de Google, Outlook o el que sea, por su direccion secreta (.ics)
JSON: {id?, que, dia, hora ("" es todo el dia), repite: "" semana mes año, avisa: minutos antes o null, nota}
"""
import datetime as D, json, os, re, subprocess, sys, zlib
B = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")); F = f"{B}/onda/calendario.json"; V = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "onda/calendario-avisado")
class Mal(Exception): pass
def lee():
    try:
        with open(F, encoding="utf-8") as f: v = json.load(f)
        return v if isinstance(v, list) else []
    except (OSError, ValueError): return []
def escribe(v):
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F + ".n", "w", encoding="utf-8") as f: json.dump(v, f, ensure_ascii=False)
    os.replace(F + ".n", F)
def dia(t):
    try: return D.date.fromisoformat(t)
    except (TypeError, ValueError): raise Mal("Esa fecha no existe") from None


def pascua(a):
    b, c = divmod(a, 100); g = a % 19; h = (19 * g + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * (b % 4) + 2 * i - h - k) % 7; m = (g + 11 * h + 22 * l) // 451
    n, o = divmod(h + l - 7 * m + 114, 31); return D.date(a, n, o + 1)
def festivos(a):
    """Colombia: los fijos, los que la ley Emiliani corre al lunes (el de Chiquinquira es de la Ley 2578 de 2026) y los que dependen de la Pascua."""
    r = {D.date(a, m, d): n for m, d, n in ((1, 1, "Año Nuevo"), (5, 1, "Día del Trabajo"), (7, 20, "Independencia"), (8, 7, "Batalla de Boyacá"), (12, 8, "Inmaculada Concepción"), (12, 25, "Navidad"))}; p = pascua(a)
    lunes = lambda x: x + D.timedelta(days=-x.weekday() % 7)
    for m, d, n in (*(((7, 9, "Virgen de Chiquinquirá"),) if a >= 2026 else ()), (1, 6, "Reyes Magos"), (3, 19, "San José"), (6, 29, "San Pedro y San Pablo"), (8, 15, "Asunción de la Virgen"), (10, 12, "Día de la Diversidad"), (11, 1, "Todos los Santos"), (11, 11, "Independencia de Cartagena")): x = lunes(D.date(a, m, d)); r[x] = f"{r[x]} y {n}" if x in r else n
    for k, n in ((-3, "Jueves Santo"), (-2, "Viernes Santo"), (43, "Ascensión del Señor"), (64, "Corpus Christi"), (71, "Sagrado Corazón")): x = p + D.timedelta(days=k); r[x] = f"{r[x]} y {n}" if x in r else n
    return r
def aqui():   # los festivos de Colombia solo donde aplican
    try: return os.path.realpath("/etc/localtime").endswith("America/Bogota") or "es_CO" in (os.environ.get("LC_TIME") or os.environ.get("LANG") or "")
    except OSError: return False


def veces(e, de, a):
    """Los dias en que cae, entre dos fechas."""
    d = dia(e["dia"]); r = e.get("repite", "")
    if not r: return [d] if de <= d <= a else []
    v = []; x = max(d, de)
    while x <= a:
        if r == "semana" and x.weekday() == d.weekday() or r == "mes" and x.day == d.day or r == "año" and (x.month, x.day) == (d.month, d.day): v.append(x)
        x += D.timedelta(days=1)
    return v
ICS = f"{B}/onda/calendarios.json"; CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "onda/calendarios")
def cuentas():
    try:
        with open(ICS, encoding="utf-8") as f: v = json.load(f); return v if isinstance(v, list) else []
    except (OSError, ValueError): return []
def ponCuentas(v):
    os.makedirs(os.path.dirname(ICS), exist_ok=True); f = os.open(ICS + ".n", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)      # el enlace es secreto: quien lo tenga ve el calendario
    with os.fdopen(f, "w", encoding="utf-8") as g: json.dump(v, g, ensure_ascii=False)
    os.replace(ICS + ".n", ICS)
def baja(c):
    import urllib.request
    try:
        with urllib.request.urlopen(urllib.request.Request(c["enlace"], headers={"user-agent": "Onda"}), timeout=20) as r: b = r.read(30_000_000)
        if b[:2] == b"\x1f\x8b": b = zlib.decompressobj(31).decompress(b, 60_000_000)       # iCloud lo manda comprimido aunque nadie se lo pida
        t = b.decode("utf-8", "replace")
    except (OSError, ValueError, zlib.error): raise Mal("No pude abrir ese enlace. ¿Hay internet?") from None
    if "BEGIN:VCALENDAR" not in t[:2000]: raise Mal("Ese enlace no es un calendario. Copia la dirección secreta en formato iCal")
    os.makedirs(CACHE, mode=0o700, exist_ok=True)
    with open(f"{CACHE}/{c['id']}.ics", "w", encoding="utf-8") as f: f.write(t)
    return t
def suma(u):
    import hashlib
    u = re.sub(r"^webcal:", "https:", u.strip())
    if not re.fullmatch(r"https://[^\s\"'<>]{8,600}", u): raise Mal("Pega el enlace completo, empieza por https")
    i = hashlib.sha256(u.encode()).hexdigest()[:12]; l = [x for x in cuentas() if x["id"] != i]; c = {"id": i, "enlace": u}; t = baja(c); m = re.search(r"^X-WR-CALNAME:(.+)$", t, re.M)
    c["nombre"] = (m[1].strip() if m else "Calendario")[:60]; ponCuentas(l + [c]); return lasCuentas()
def lasCuentas(): return {"l": [{"id": c["id"], "nombre": c["nombre"]} for c in cuentas()]}
def resta(i):
    ponCuentas([x for x in cuentas() if x["id"] != i]); f = f"{CACHE}/{re.sub(r'[^0-9a-f]', '', i)}.ics"
    if os.path.exists(f): os.unlink(f)
    return lasCuentas()
def trae():
    n = 0
    for c in cuentas():
        try: baja(c); n += 1
        except Mal: pass
    return {"si": True, "bien": n}
def cuando(k, v):
    """Fecha de iCalendar a hora de esta PC. Devuelve (momento sin zona, es todo el dia)."""
    from zoneinfo import ZoneInfo
    if "VALUE=DATE" in k and "DATE-TIME" not in k or re.fullmatch(r"\d{8}", v): return D.datetime.strptime(v[:8], "%Y%m%d"), True
    t = D.datetime.strptime(v[:15], "%Y%m%dT%H%M%S"); m = re.search(r'TZID="?([^;:"]+)', k)
    if v.endswith("Z"): return t.replace(tzinfo=D.timezone.utc).astimezone().replace(tzinfo=None), False
    if m:
        try: return t.replace(tzinfo=ZoneInfo(m[1])).astimezone().replace(tzinfo=None), False
        except Exception: pass
    return t, False
def fuera(de, a):
    """Lo de los calendarios de afuera entre dos dias, con sus repeticiones."""
    from dateutil.rrule import rrulestr
    r = []; d0 = D.datetime.combine(de, D.time()); d1 = D.datetime.combine(a, D.time(23, 59, 59))
    for c in cuentas():
        try:
            with open(f"{CACHE}/{c['id']}.ics", encoding="utf-8") as f: t = re.sub(r"\r?\n[ \t]", "", f.read()).replace("\r", "")
        except OSError: continue
        ev = []; cambia = set()
        for b in re.findall(r"BEGIN:VEVENT\n(.*?)END:VEVENT", t, re.S):
            b = re.sub(r"BEGIN:VALARM.*?END:VALARM\n?", "", b, flags=re.S); p = {}
            for x in b.splitlines():
                k, _, v = x.partition(":")
                if k.split(";")[0] == "EXDATE": p.setdefault("EXDATE", []).append((k, v))
                elif _: p.setdefault(k.split(";")[0], (k, v))
            if "DTSTART" not in p or p.get("STATUS", ("", ""))[1] == "CANCELLED": continue
            ev.append(p)
            if "RECURRENCE-ID" in p:
                try: cambia.add((p.get("UID", ("", ""))[1], cuando(*p["RECURRENCE-ID"])[0]))
                except ValueError: pass
        for p in ev:
            try:
                s, dia_ = cuando(*p["DTSTART"]); fin = cuando(*p["DTEND"])[0] if "DTEND" in p else s; u = p.get("UID", ("", ""))[1]
                if "RRULE" in p:
                    q = re.sub(r"UNTIL=(\d{8})(T\d{6}Z?)?", lambda m: "UNTIL=" + m[1] + "T235959", p["RRULE"][1]); no = {cuando(k, y)[0] for k, v in p.get("EXDATE", []) for y in v.split(",")}
                    l = [x for x in rrulestr(q, dtstart=s).between(d0, d1, inc=True) if x not in no and (u, x) not in cambia]
                elif dia_: l = [s + D.timedelta(days=i) for i in range(max(1, min(60, (fin - s).days))) if d0 <= s + D.timedelta(days=i) <= d1]
                else: l = [s] if d0 <= s <= d1 else []
            except (ValueError, KeyError, TypeError, OverflowError): continue
            n = re.sub(r"\\([,;\\])", r"\1", p.get("SUMMARY", ("", "Sin nombre"))[1]).replace("\\n", " ")[:120]
            r += [{"id": "", "que": n, "cae": x.date().isoformat(), "hora": "" if dia_ else f"{x:%H:%M}", "afuera": c["nombre"]} for x in l[:400]]
    return r
def entre(de, a):
    de, a = dia(de), dia(a)
    if not 0 <= (a - de).days <= 400: raise Mal("Son demasiados días")
    l = [{**e, "cae": x.isoformat()} for e in lee() for x in veces(e, de, a)]
    l += fuera(de, a)
    if aqui(): l += [{"que": n, "cae": x.isoformat(), "hora": "", "festivo": True} for y in range(de.year, a.year + 1) for x, n in festivos(y).items() if de <= x <= a]
    return {"l": sorted(l, key=lambda e: (e["cae"], e["hora"], e["que"]))}
def viene(n=4):
    h = D.datetime.now(); l = [e for e in entre(h.date().isoformat(), (h.date() + D.timedelta(days=60)).isoformat())["l"] if e["cae"] > h.date().isoformat() or not e["hora"] or e["hora"] >= f"{h:%H:%M}"]
    return {"l": l[:int(n)]}


def pon(d):
    que = " ".join(str(d.get("que") or "").split())[:120]; hora = str(d.get("hora") or ""); rep = d.get("repite") or ""; av = d.get("avisa")
    if not que: raise Mal("Escribe qué es")
    if hora and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", hora): raise Mal("Esa hora no existe")
    if rep not in ("", "semana", "mes", "año") or av is not None and not (isinstance(av, int) and 0 <= av <= 20160): raise Mal("Eso no lo entendí")
    i = d.get("id") or os.urandom(4).hex(); e = {"id": i, "que": que, "dia": dia(d.get("dia")).isoformat(), "hora": hora, "repite": rep, "avisa": av, "nota": str(d.get("nota") or "")[:2000]}
    escribe([x for x in lee() if x["id"] != i] + [e]); programa(); return e
def quita(i): escribe([x for x in lee() if x["id"] != i]); programa(); return {"si": True}


def avisos(de, a):
    """(momento, evento) de cada aviso entre dos instantes. Lo de todo el dia avisa contando desde las 8 de la mañana."""
    r = []
    for e in lee():
        if e.get("avisa") is None: continue
        for x in veces(e, de.date(), a.date() + D.timedelta(days=15)):
            c = D.datetime.combine(x, D.time.fromisoformat(e["hora"] or "08:00")); t = c - D.timedelta(minutes=e["avisa"])
            if de < t <= a: r.append((t, c, e))
    return sorted(r, key=lambda x: x[0])
def programa():
    """Un solo despertador: el del proximo aviso."""
    corre = lambda *o: subprocess.run(o, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    h = D.datetime.now(); l = avisos(h, h + D.timedelta(days=40)); corre("systemctl", "--user", "stop", "onda-agenda-*.timer")
    if l: corre("systemd-run", "--user", "--collect", f"--unit=onda-agenda-{h.timestamp():.0f}", f"--on-calendar={l[0][0]:%Y-%m-%d %H:%M:%S}", "--timer-property=AccuracySec=1s", "--timer-property=RemainAfterElapse=no", "/usr/bin/python3", "-I", os.path.abspath(__file__), "avisa")
def avisa():
    h = D.datetime.now()
    try:
        with open(V) as f: de = D.datetime.fromisoformat(f.read().strip())
    except (OSError, ValueError): de = h - D.timedelta(minutes=2)
    # lo que se paso con la PC apagada se dice si es de las ultimas 12 horas
    for _, c, e in avisos(max(de, h - D.timedelta(hours=12)), h):
        f = "ya" if abs((c - h).total_seconds()) < 90 else (f"era {'hoy' if c.date() == h.date() else 'ayer'}" if c < h else "hoy" if c.date() == h.date() else "mañana" if c.date() == h.date() + D.timedelta(days=1) else f"el {c:%d/%m}")
        subprocess.Popen(["notify-send", "-a", "Calendario", "-i", "onda-calendario", "-u", "critical" if e["hora"] else "normal", e["que"], (f + (f" a las {(c.hour - 1) % 12 + 1}:{c:%M} {'a. m.' if c.hour < 12 else 'p. m.'}" if e["hora"] and f != "ya" else "")).capitalize()])
    os.makedirs(os.path.dirname(V), exist_ok=True)
    with open(V, "w") as f: f.write(h.isoformat())
    programa(); return {"si": True}
def main(a):
    if len(a) == 3 and a[0] == "entre": return entre(a[1], a[2])
    if a[:1] == ["viene"]: return viene(*a[1:2])
    if len(a) == 2 and a[0] == "pon":
        try: return pon(json.loads(a[1]))
        except (ValueError, AttributeError): raise Mal("Eso no lo entendí") from None
    if len(a) == 2 and a[0] == "quita": return quita(a[1])
    if a == ["cuentas"]: return lasCuentas()
    if len(a) == 2 and a[0] == "suma": return suma(a[1])
    if len(a) == 2 and a[0] == "resta": return resta(a[1])
    if a == ["trae"]: return trae()
    if a == ["avisa"]: return avisa()
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
