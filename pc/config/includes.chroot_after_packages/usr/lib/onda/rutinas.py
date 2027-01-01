#!/usr/bin/python3 -I
"""Rutinas de Esparki: una frase tuya que hace varias cosas. rutinas.py lista | pon JSON | quita ID | corre ID | texto FRASE | tecla 1-4
JSON: {id?, nombre, pasos: ["frase", ...], hora: "" o "HH:MM", dias: [0-6], tecla: 0-4 (Windows + F1 a F4)}. Cada paso es algo que le dirias a Esparki."""
import json, os, re, subprocess, sys, time, unicodedata
F = os.path.expanduser("~/.config/onda/rutinas.json"); U = os.path.expanduser("~/.config/systemd/user"); D = "Mon Tue Wed Thu Fri Sat Sun".split()
DE_FABRICA = [{"id": "dias", "nombre": "Buenos días", "pasos": ["qué hora es", "cómo está el clima", "qué tengo hoy"], "hora": "", "dias": []}, {"id": "dormir", "nombre": "Buenas noches", "pasos": ["modo oscuro", "volumen al 20", "prende la luz nocturna", "alarma a las 7 de la mañana"], "hora": "", "dias": []}]
class Mal(Exception): pass
def plano(t): return re.sub(r"[^a-z0-9ñ]+", " ", unicodedata.normalize("NFD", t.lower().replace("ñ", "\0")).encode("ascii", "ignore").decode().replace("\0", "ñ")).strip()
def lista():
    try:
        with open(F, encoding="utf-8") as f: d = json.load(f); return d if isinstance(d, list) else DE_FABRICA
    except (OSError, ValueError): return DE_FABRICA
def escribe(l):
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F + ".n", "w", encoding="utf-8") as f: json.dump(l, f, ensure_ascii=False)
    os.replace(F + ".n", F)
def sis(*a): subprocess.run(["systemctl", "--user", *a], capture_output=True, timeout=15)
def reloj(r, quita=False):
    n = f"onda-rutina-{r['id']}"; sis("disable", "--now", n + ".timer")
    for e in ("timer", "service"):
        if os.path.exists(f"{U}/{n}.{e}"): os.unlink(f"{U}/{n}.{e}")
    if not quita and r["hora"]:
        os.makedirs(U, exist_ok=True); d = ",".join(D[i] for i in r["dias"])
        with open(f"{U}/{n}.service", "w") as f: f.write(f"[Unit]\nDescription=Rutina de Esparki\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/python3 -I /usr/lib/onda/rutinas.py corre {r['id']}\n")
        with open(f"{U}/{n}.timer", "w") as f: f.write(f"[Unit]\nDescription=Rutina de Esparki\n\n[Timer]\nOnCalendar={d + ' ' if d else ''}*-*-* {r['hora']}:00\nAccuracySec=5s\n\n[Install]\nWantedBy=timers.target\n")
    sis("daemon-reload")
    if not quita and r["hora"]: sis("enable", "--now", n + ".timer")
def pon(d):
    n = " ".join(str(d.get("nombre") or "").split())[:40]; p = [" ".join(str(x).split())[:200] for x in d.get("pasos") or [] if str(x).strip()][:12]; h = str(d.get("hora") or ""); i = str(d.get("id") or "") or f"{time.time_ns():x}"
    if not n or not p: raise Mal("Ponle un nombre y al menos un paso")
    if h and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", h) or not re.fullmatch(r"[a-z0-9]{1,20}", i): raise Mal("Esa hora no existe")
    l = lista(); q = d.get("tecla"); q = q if q in (1, 2, 3, 4) else 0
    if any(plano(x["nombre"]) == plano(n) and x["id"] != i for x in l): raise Mal("Ya hay una rutina con ese nombre")
    r = {"id": i, "nombre": n, "pasos": p, "hora": h, "dias": sorted({int(x) for x in d.get("dias") or [] if 0 <= int(x) <= 6}), "tecla": q}; k = next((j for j, x in enumerate(l) if x["id"] == i), None); l = [*l]
    l = [{**x, "tecla": 0} if q and x.get("tecla") == q and x["id"] != i else x for x in l]
    if k is None: l.append(r)
    else: l[k] = r
    escribe(l); reloj(r); return {"id": i}
def de(t):
    """La rutina que se llama asi, si hay."""
    p = plano(t); p = re.sub(r"^(?:oye )?(?:esparki|sparky) ", "", p); q = re.sub(r"^(?:haz|corre|activa|pon|empieza) (?:la |mi )?rutina (?:de )?", "", p); return next((x for x in lista() if plano(x["nombre"]) in (p, q)), None)
def main(a):
    if a == ["lista"]: return lista()
    if len(a) == 2 and a[0] == "pon": return pon(json.loads(a[1]))
    if len(a) == 2 and a[0] == "quita":
        l = lista(); r = next((x for x in l if x["id"] == a[1]), None)
        if r: reloj(r, True); escribe([x for x in l if x["id"] != a[1]])
        return {"si": True}
    if len(a) == 2 and a[0] == "corre":
        r = next((x for x in lista() if x["id"] == a[1]), None)
        if not r: raise Mal("Esa rutina ya no está")
        subprocess.run(["gdbus", "call", "--session", "-d", "org.onda.Esparki", "-o", "/org/onda/Esparki", "-m", "org.onda.Esparki.Rutina", r["nombre"]], capture_output=True, timeout=20); return {"si": True}
    if len(a) == 2 and a[0] == "tecla":
        r = next((x for x in lista() if str(x.get("tecla") or 0) == a[1] != "0"), None)
        if r: return main(["corre", r["id"]])
        subprocess.Popen(["onda-esparki", "rutinas"], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return {}
    if len(a) == 2 and a[0] == "texto": return de(a[1]) or {}
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except (Mal, ValueError, TypeError) as e: print(json.dumps({"error": str(e) if isinstance(e, Mal) else "Eso no lo entendí"}, ensure_ascii=False)); sys.exit(1)
