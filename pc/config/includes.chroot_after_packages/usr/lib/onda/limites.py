#!/usr/bin/python3 -I
"""Tiempo de pantalla de los niños. Corre como root cada minuto; lo configura un administrador desde Ajustes.

limites.py cuida                cuenta el minuto de cada quien y cierra la sesion cuando se acaba
limites.py mira                 JSON con los limites y lo usado hoy
limites.py pon USUARIO MIN DE A | quita USUARIO | regala USUARIO MIN     (0 minutos es sin limite de rato)
"""
import datetime, fcntl, json, os, pwd, re, subprocess, sys
C = "/etc/onda/limites.json"; V = "/var/lib/onda/limites-hoy.json"; AMB = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"}
def lee(f):
    try:
        with open(f) as g: d = json.load(g); return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def escribe(f, d):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f + ".n", "w") as g: json.dump(d, g)
    os.chmod(f + ".n", 0o644); os.replace(f + ".n", f)
def hoy():
    d = lee(V); h = f"{datetime.date.today()}"
    return d if d.get("dia") == h else {"dia": h, "uso": {}, "regalo": {}, "dicho": {}}
def mal(t): print(json.dumps({"error": t}, ensure_ascii=False)); sys.exit(1)
def dile(u, t, x):
    n = pwd.getpwnam(u).pw_uid
    subprocess.run(["runuser", "-u", u, "--", "env", f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{n}/bus", "notify-send", "-a", "Tiempo de pantalla", "-u", "critical", t, x], env=AMB, capture_output=True, timeout=10)
def queda(u, l, d):
    """Minutos que le quedan ahora: lo que llegue primero, el rato o la hora de cierre."""
    a = datetime.datetime.now(); m = a.hour * 60 + a.minute; v = lambda t: int(t[:2]) * 60 + int(t[3:]); r = [9999]
    if l["min"]: r.append(l["min"] + d["regalo"].get(u, 0) - d["uso"].get(u, 0))
    if l["de"] != l["a"]:
        x, y = v(l["de"]), v(l["a"]); dentro = x <= m < y if x < y else m >= x or m < y; r.append((y - m) % 1440 if dentro else d["regalo"].get(u, 0) and r[-1] if l["min"] else 0)
    return min(r)
def cuida():
    c = lee(C); d = hoy()
    if not c: return
    s = subprocess.run(["loginctl", "list-sessions", "--no-legend"], capture_output=True, text=True, env=AMB).stdout.split("\n"); activos = set()
    for l in s:
        p = l.split()
        if len(p) < 3 or p[2] not in c: continue
        q = subprocess.run(["loginctl", "show-session", p[0], "-p", "Active", "-p", "Class", "-p", "LockedHint"], capture_output=True, text=True, env=AMB).stdout
        if "Active=yes" in q and "Class=user" in q and "LockedHint=yes" not in q: activos.add(p[2])
    for u in activos:
        r = queda(u, c[u], d)
        if r <= 0: dile(u, "Se acabó el tiempo por hoy", "Tu sesión se cierra en 30 segundos. Guarda lo tuyo"); subprocess.run(["systemd-run", "--on-active=30", "--collect", "loginctl", "terminate-user", u], env=AMB, capture_output=True)
        else:
            d["uso"][u] = d["uso"].get(u, 0) + 1
            for t in (15, 5):
                if r <= t and d["dicho"].get(u, 99) > t: d["dicho"][u] = t; dile(u, f"Te quedan {r} minutos", "Ve guardando lo que estás haciendo"); break
    escribe(V, d)
def main(a):
    if a == ["mira"]:
        c = lee(C); d = hoy(); print(json.dumps({"l": [{"usuario": u, **l, "uso": d["uso"].get(u, 0), "regalo": d["regalo"].get(u, 0), "queda": max(0, queda(u, l, d))} for u, l in c.items()]})); return
    if os.geteuid(): mal("Hace falta la clave de administrador")
    # El reloj de cada minuto y quien regala tiempo escriben lo mismo: de a uno, para que ninguno pise al otro.
    global CANDADO; CANDADO = open("/run/onda-limites.lock", "w"); fcntl.flock(CANDADO, fcntl.LOCK_EX)
    if a == ["cuida"]: return cuida()
    c = lee(C)
    if len(a) == 5 and a[0] == "pon":
        try: p = pwd.getpwnam(a[1])
        except KeyError: mal("Esa persona no está en esta PC")
        g = subprocess.run(["id", "-nG", a[1]], capture_output=True, text=True, env=AMB).stdout.split()
        if p.pw_uid < 1000 or "sudo" in g: mal("A un administrador no se le puede poner límite")
        if not a[2].isdigit() or int(a[2]) > 1440 or not all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x) for x in a[3:]): mal("Eso no lo entendí")
        c[a[1]] = {"min": int(a[2]), "de": a[3], "a": a[4]}; escribe(C, c)
    elif len(a) == 2 and a[0] == "quita": c.pop(a[1], None); escribe(C, c)
    elif len(a) == 3 and a[0] == "regala" and a[1] in c and a[2].isdigit() and int(a[2]) <= 240: d = hoy(); d["regalo"][a[1]] = d["regalo"].get(a[1], 0) + int(a[2]); d["dicho"].pop(a[1], None); escribe(V, d)
    else: mal("Eso no lo entendí")
    subprocess.run(["systemctl", "enable" if c else "disable", "--now", "onda-limites.timer"], env=AMB, capture_output=True); print(json.dumps({"si": True}))
if __name__ == "__main__": main(sys.argv[1:])
