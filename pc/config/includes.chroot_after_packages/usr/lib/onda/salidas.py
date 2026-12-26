#!/usr/bin/python3
"""Por donde suena la PC. Con dos o mas a la vez, junta las bocinas en una.

salidas.py lista          JSON
salidas.py pon ID...      una: queda esa. Varias: suenan todas
"""
import functools, json, re, subprocess, sys, time
JUNTA = "onda_juntas"


def pactl(*a):
    r = subprocess.run(["pactl", *a], capture_output=True, text=True, timeout=10); return r.stdout if r.returncode == 0 else ""
def cosas(que):
    try: return json.loads(pactl("-f", "json", "list", que) or "[]")
    except ValueError: return []


def modulos(): return [m for m in cosas("modules") if m.get("name") == "module-combine-sink" and f"sink_name={JUNTA}" in (m.get("argument") or "")]


# Algunas placas no dicen su nombre: PulseAudio manda «(null)».
def limpio(s): d = (s.get("description") or "").strip(); return d if d and d != "(null)" else de_verdad().get(s["name"], "Bocinas")
@functools.cache
def de_verdad():
    """pactl tambien manda «(null)» si el nombre tiene tildes («Estéreo»). PipeWire lo dice bien."""
    try: l = json.loads(subprocess.run(["pw-dump", "-N"], capture_output=True, text=True, timeout=10).stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired): return {}
    return {q["node.name"]: q["node.description"] for y in l if (q := (y.get("info") or {}).get("props") or {}).get("media.class") == "Audio/Sink" and q.get("node.name") and q.get("node.description")}


def lista():
    ya = pactl("get-default-sink").strip(); m = modulos(); juntas = re.search(r"slaves=(\S+)", m[0]["argument"])[1].split(",") if m else []
    return [{"id": s["name"], "nombre": "No hay bocinas" if s["name"] == "auto_null" else limpio(s), "suena": s["name"] in juntas if ya == JUNTA else s["name"] == ya} for s in cosas("sinks") if s["name"] != JUNTA]


def pon(ids):
    hay = [s["name"] for s in cosas("sinks") if s["name"] != JUNTA]; ids = [i for i in dict.fromkeys(ids) if i in hay]
    if not ids: return False
    # Primero suena por una de verdad y despues se suelta la union: asi no hay silencio ni se queda sin salida.
    pactl("set-default-sink", ids[0]); mueve(ids[0])
    for l in pactl("list", "short", "modules").splitlines():
        if "module-combine-sink" in l and f"sink_name={JUNTA}" in l: pactl("unload-module", l.split("\t")[0])
    if len(ids) > 1:
        if not pactl("load-module", "module-combine-sink", f"sink_name={JUNTA}", "slaves=" + ",".join(ids), "sink_properties=device.description=Varias_bocinas").strip(): return False
        for _ in range(20):
            if any(s["name"] == JUNTA for s in cosas("sinks")): break
            time.sleep(.1)
        pactl("set-default-sink", JUNTA); mueve(JUNTA)
    return True


def mueve(a):
    for x in cosas("sink-inputs"):
        if x.get("properties", {}).get("node.group", "").startswith("combine") or "combine" in str(x.get("properties", {}).get("media.name", "")).lower(): continue
        pactl("move-sink-input", str(x["index"]), a)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["lista"]: print(json.dumps(lista(), ensure_ascii=False))
    elif len(a) > 1 and a[0] == "pon": b = pon(a[1:]); print(json.dumps(lista(), ensure_ascii=False)); sys.exit(not b)
    else: sys.exit(2)
