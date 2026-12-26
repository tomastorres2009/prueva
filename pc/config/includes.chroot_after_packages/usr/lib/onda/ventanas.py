#!/usr/bin/python3 -I
"""Guarda un trabajo (que programas estan abiertos, donde y en que escritorio) y lo vuelve a abrir.
ventanas.py lista | guarda NOMBRE | abre NOMBRE | esconde NOMBRE | borra NOMBRE | ahora | frente APP       (JSON)"""
import json, os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki")); sys.dont_write_bytecode = True
from recado import Fallo, pide
G = os.path.expanduser("~/.config/onda/trabajos.json")
class Mal(Exception): pass
def todos():
    try:
        with open(G, encoding="utf-8") as f: d = json.load(f); return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def escribe(d):
    os.makedirs(os.path.dirname(G), exist_ok=True)
    with open(G + ".n", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(G + ".n", G)
def kwin(js, contesta=False):
    """Corre un guion corto dentro de KWin. Si contesta, lo que mande por el bus vuelve aca."""
    from gi.repository import Gio, GLib
    b = Gio.bus_get_sync(Gio.BusType.SESSION, None); r = []; loop = GLib.MainLoop(); ref = None
    if contesta:
        n = Gio.DBusNodeInfo.new_for_xml('<node><interface name="org.onda.Vuelta"><method name="Va"><arg type="s" direction="in"/></method></interface></node>')
        ref = b.register_object("/v", n.interfaces[0], lambda c, s, p, i, m, a, inv: (r.append(a.unpack()[0]), inv.return_value(None), loop.quit()), None, None)
        js = f"const VUELVE = t => callDBus({json.dumps(b.get_unique_name())}, '/v', 'org.onda.Vuelta', 'Va', t);\n" + js
    with tempfile.NamedTemporaryFile("w", suffix=".js", dir=os.environ.get("XDG_RUNTIME_DIR"), encoding="utf-8") as f:
        f.write(js); f.flush(); nom = "onda-" + os.path.basename(f.name)
        try:
            i = pide("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", "loadScript", f.name, nom); pide("org.kde.KWin", f"/Scripting/Script{i}", "org.kde.kwin.Script", "run")
            if contesta: GLib.timeout_add(4000, loop.quit); loop.run()
            else: time.sleep(.3)
            pide("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", "unloadScript", nom)
        except Fallo: raise Mal("El escritorio no contestó") from None
    if ref: b.unregister_object(ref)
    if contesta and not r: raise Mal("El escritorio no contestó")
    return r[0] if r else None
VE = """const w = workspace.windowList().filter(v => v.normalWindow && !v.skipTaskbar && v.desktopFileName);
VUELVE(JSON.stringify(w.map(v => ({ app: String(v.desktopFileName), t: String(v.caption), x: v.frameGeometry.x, y: v.frameGeometry.y, w: v.frameGeometry.width, h: v.frameGeometry.height, m: v.maximizeMode === 3, min: v.minimized, d: v.onAllDesktops || !v.desktops.length ? 0 : workspace.desktops.indexOf(v.desktops[0]) + 1 }))));"""
def ahora(): return json.loads(kwin(VE, True))
def guarda(n):
    n = re.sub(r"\s+", " ", n).strip()[:40]
    if not n: raise Mal("Ponle un nombre")
    l = [v for v in ahora() if v["app"] not in ("onda-ajustes", "onda-esparki")]
    if not l: raise Mal("No hay programas abiertos para guardar")
    d = todos(); d[n] = {"en": time.time(), "l": l}; escribe(d); return {"nombre": n, "cuantas": len(l)}
def abre(n):
    d = todos(); k = next((x for x in d if x.lower() == n.lower()), None)
    if not k: raise Mal(f"No hay un trabajo «{n}»")
    hay = [v["app"] for v in ahora()]; falta = []
    for v in d[k]["l"]:
        if v["app"] in hay: hay.remove(v["app"]); continue
        if subprocess.run(["gtk-launch", v["app"]], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, timeout=15).returncode: falta.append(v["app"])
        time.sleep(.25)
    quiero = [v for v in d[k]["l"] if v["app"] not in falta]; fin = time.time() + 25
    while time.time() < fin:
        y = [v["app"] for v in ahora()]
        if all(y.count(a) >= [v["app"] for v in quiero].count(a) for a in {v["app"] for v in quiero}): break
        time.sleep(1)
    time.sleep(.6)
    kwin("const q = " + json.dumps(quiero) + """; const usadas = [];
const mas = Math.max(1, ...q.map(v => v.d)); while (workspace.desktops.length < mas) workspace.createDesktop(workspace.desktops.length, 'Escritorio ' + (workspace.desktops.length + 1));
for (const s of q) { const v = workspace.windowList().find(z => z.normalWindow && String(z.desktopFileName) === s.app && usadas.indexOf(z) < 0); if (!v) continue; usadas.push(v);
  if (s.d > 0) v.desktops = [workspace.desktops[s.d - 1]]; v.setMaximize(false, false); v.frameGeometry = { x: s.x, y: s.y, width: s.w, height: s.h }; if (s.m) v.setMaximize(true, true); v.minimized = s.min }""")
    return {"nombre": k, "faltan": falta}
def esconde(n):
    d = todos(); k = next((x for x in d if x.lower() == n.lower()), None)
    if not k: raise Mal(f"No hay un trabajo «{n}»")
    n = kwin("const q = " + json.dumps(sorted({v["app"] for v in d[k]["l"]})) + "; let c = 0; for (const v of workspace.windowList()) if (v.normalWindow && !v.minimized && q.indexOf(String(v.desktopFileName)) >= 0) { v.minimized = true; c++ } VUELVE(JSON.stringify(c));", True)
    return {"nombre": k, "cuantas": int(n)}
def frente(app):
    """Una app que ya estaba abierta, llamada por la voz o por una orden: pasa adelante de las demas."""
    kwin("const v = workspace.stackingOrder.filter(z => z.normalWindow && String(z.desktopFileName) === " + json.dumps(app) + ").pop(); if (v) { v.minimized = false; workspace.activeWindow = v }"); return {"listo": True}
def main(a):
    if len(a) == 2 and a[0] == "frente" and re.fullmatch(r"onda-[a-z]+", a[1]): return frente(a[1])
    if a == ["lista"]: return [{"nombre": k, "cuantas": len(v["l"]), "apps": sorted({x["app"] for x in v["l"]})} for k, v in sorted(todos().items(), key=lambda x: -x[1]["en"])]
    if a == ["ahora"]: return ahora()
    if len(a) == 2 and a[0] == "guarda": return guarda(a[1])
    if len(a) == 2 and a[0] == "abre": return abre(a[1])
    if len(a) == 2 and a[0] == "esconde": return esconde(a[1])
    if len(a) == 2 and a[0] == "borra": d = todos(); d.pop(a[1], None); escribe(d); return {"borrado": a[1]}
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
