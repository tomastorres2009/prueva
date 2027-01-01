#!/usr/bin/python3
"""La barra en cada pantalla, las carpetas que se abren desde ella y un fondo distinto por pantalla.

barra.py estado | todas si/no | carpeta RUTA [si/no] | clima si/no | fondo N ARCHIVO      (JSON; las pantallas se cuentan desde 1)
"""
import json, os, subprocess, sys, time
from urllib.parse import quote, unquote, urlparse
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modos import BARRA, VIDEO, NoContesta, plasma
class Mal(Exception): pass
F = "org.kde.plasma.folder"
# Las barras de Onda en otras pantallas llevan una marca: solo esas se quitan, nunca una que la persona haya hecho a mano.
BASE = BARRA + "var Q = panels().filter(function(p) { p.currentConfigGroup = ['Onda']; return String(p.readConfig('copia', '')) === 'si' }); "
def carpetas_js(): return "(P ? P.widgets('" + F + "') : [])"
def estado():
    t = plasma(BASE + "var D = desktops().filter(function(d) { return d.screen >= 0 }), o = { pantallas: D.map(function(d) { var g = screenGeometry(d.screen); d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; "
        "var f = ''; if (d.wallpaperPlugin === '" + VIDEO + "') { try { f = JSON.parse(String(d.readConfig('VideoUrls', '[]')))[0].filename } catch (e) {} } else f = String(d.readConfig('Image', '')); "
        "return { n: d.screen + 1, ancho: g.width, alto: g.height, fondo: f, barra: panels().some(function(p) { return p.screen === d.screen }) } }), todas: Q.length > 0, "
        "clima: !!P && P.widgets('org.onda.clima').length > 0, carpetas: " + carpetas_js() + ".map(function(w) { w.currentConfigGroup = ['General']; return String(w.readConfig('url', '')) }) }; print(encodeURIComponent(JSON.stringify(o)))")
    try: o = json.loads(unquote(t))
    except ValueError: raise Mal("El escritorio no contestó") from None
    vistas = {}
    for p in o["pantallas"]: vistas.setdefault(p["n"], p)
    o["pantallas"] = [vistas[k] for k in sorted(vistas)]; o["carpetas"] = [unquote(urlparse(u).path) for u in o["carpetas"]]; return o
def todas(si):
    if not si: plasma(BASE + "Q.forEach(function(p) { p.remove() })"); return estado()
    # Cada pantalla que no tenga barra recibe una con las mismas apps; ahi se ven solo las ventanas de esa pantalla.
    plasma(BASE + "var lz = ''; if (P) { var T = P.widgets('org.kde.plasma.icontasks')[0]; T.currentConfigGroup = ['General']; lz = String(T.readConfig('launchers', '')) } "
        "for (var i = 0; P && i < screenCount; i++) { if (panels().some(function(p) { return p.screen === i })) continue; "
        "var b = new Panel; b.screen = i; b.location = P.location; b.height = P.height; b.floating = true; b.opacity = 'translucent'; b.lengthMode = 'fill'; b.hiding = P.hiding; "
        "b.currentConfigGroup = ['Onda']; b.writeConfig('copia', 'si'); b.addWidget('org.kde.plasma.panelspacer'); b.addWidget('org.onda.cajon'); "
        "var t = b.addWidget('org.kde.plasma.icontasks'); t.currentConfigGroup = ['General']; t.writeConfig('launchers', lz.split(',')); t.writeConfig('showOnlyCurrentScreen', true); t.writeConfig('iconSpacing', 1); "
        "b.addWidget('org.kde.plasma.panelspacer'); b.addWidget('org.onda.hora') }")
    return estado()
def acomoda(panel, ids):
    """Plasma lee el orden de la barra solo al empezar, y al cerrar guarda el que tenia: se cambia con el escritorio cerrado. Las ventanas ni se enteran."""
    if subprocess.run(["systemctl", "--user", "is-active", "-q", "plasma-plasmashell.service"]).returncode: return
    time.sleep(1)
    # Lo hace el sistema y no este programa: si Ajustes se cierra a la mitad, el escritorio igual vuelve. De a uno por vez.
    guion = 'exec 9>"$XDG_RUNTIME_DIR/onda-barra.llave"; flock 9; touch "$XDG_RUNTIME_DIR/onda-barra.llave"; S=plasma-plasmashell.service; timeout 50 systemctl --user stop $S; timeout 20 kwriteconfig6 --file plasma-org.kde.plasma.desktop-appletsrc --group Containments --group "$1" --group General --key AppletOrder "$2"; systemctl --user reset-failed $S; systemctl --user start $S'
    try: subprocess.run(["systemd-run", "--user", "--quiet", "--collect", "--wait", "--expand-environment=no", "/bin/sh", "-c", guion, "barra", panel, ids], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    except subprocess.TimeoutExpired: pass
    for _ in range(25):
        time.sleep(1)
        try:
            if estado()["pantallas"]: return
        except (Mal, NoContesta): pass
def carpeta(r, si=None):
    r = os.path.abspath(os.path.expanduser(r))
    if not os.path.isdir(r): raise Mal("Esa carpeta no existe")
    hay = r in estado()["carpetas"]; si = not hay if si is None else si
    if si == hay: return estado()
    u = json.dumps("file://" + quote(r))
    if not si: plasma(BASE + carpetas_js() + ".forEach(function(w) { w.currentConfigGroup = ['General']; if (decodeURIComponent(String(w.readConfig('url', ''))) === decodeURIComponent(" + u + ")) w.remove() })"); return estado()
    ic = {subprocess.run(["xdg-user-dir", k], capture_output=True, text=True).stdout.strip(): v for k, v in (("DOWNLOAD", "onda-descargas"), ("DOCUMENTS", "onda-carpeta-documentos"), ("PICTURES", "onda-carpeta-fotos"))}.get(r, "onda-carpeta")
    # Va pegada a las apps. Lo mas nuevo primero, que casi siempre es lo que se busca.
    orden = plasma(BASE + "if (P) { var ti = P.widgets('org.kde.plasma.icontasks')[0], w = P.addWidget('" + F + "'); w.currentConfigGroup = ['General']; w.writeConfig('url', " + u + "); "
        "w.writeConfig('sortMode', 2); w.writeConfig('sortDesc', true); w.writeConfig('viewMode', 0); w.writeConfig('previews', true); w.writeConfig('popups', true); w.writeConfig('useCustomIcon', true); w.writeConfig('icon', '" + ic + "'); w.reloadConfig(); "
        "var ids = P.widgets().map(function(x) { return x.id }).filter(function(x) { return x !== w.id }); ids.splice(ids.indexOf(ti.id) + 1, 0, w.id); print(P.id + ' ' + ids.join(';')) }").split()
    if len(orden) == 2: acomoda(*orden)
    return estado()
def clima(si):
    """El tiempo, en la esquina izquierda. Va primero en la barra: por eso hay que acomodar."""
    if estado().get("clima") != si:
        if not si: plasma(BASE + "if (P) P.widgets('org.onda.clima').forEach(function(w) { w.remove() })")
        else:
            orden = plasma(BASE + "if (P) { var w = P.addWidget('org.onda.clima'); print(P.id + ' ' + [w.id].concat(P.widgets().map(function(x) { return x.id }).filter(function(x) { return x !== w.id })).join(';')) }").split()
            if len(orden) == 2: acomoda(*orden)
    return estado()
VIEJAS = {"org.kde.discover": "onda-tienda", "org.kde.kate": "onda-textos", "org.kde.okular": "onda-pdf", "org.kde.haruna": "onda-reproductor"}
def al_dia():
    """Las apps de KDE que Onda reemplazo: lo que estaba fijado en la barra pasa a la nueva, en el mismo lugar."""
    try: plasma(f"var V = {json.dumps(VIEJAS)}; panels().forEach(function(p) {{ p.widgets('org.kde.plasma.icontasks').forEach(function(t) {{ t.currentConfigGroup = ['General']; var l = String(t.readConfig('launchers', '')).split(',').filter(function(x) {{ return x }}), n = l.map(function(x) {{ var m = x.match(/^applications:(.+)\\.desktop$/); return m && V[m[1]] ? 'applications:' + V[m[1]] + '.desktop' : x }}).filter(function(x, i, a) {{ return a.indexOf(x) === i }}); if (n.join() !== l.join()) {{ t.writeConfig('launchers', n); t.reloadConfig() }} }}) }})")
    except (Mal, NoContesta): pass
def estrena():
    """Una sola vez: quien ya tenia Onda recibe el tiempo en su barra. Si despues lo quita, no vuelve solo."""
    k = ["--file", "ondarc", "--group", "Barra", "--key", "clima"]
    if subprocess.run(["kreadconfig6", *k], capture_output=True, text=True, timeout=20).stdout.strip(): return
    for _ in range(40):
        time.sleep(3)
        try:
            if estado()["pantallas"]: break
        except (Mal, NoContesta): pass
    else: return
    time.sleep(6)
    if clima(True).get("clima"): subprocess.run(["kwriteconfig6", *k, "si"], timeout=20)      # si no pudo, lo intenta al volver a entrar
def fondo(n, f):
    u = f if f.startswith("file://") else "file://" + quote(os.path.abspath(os.path.expanduser(f)))
    if not os.path.isfile(unquote(urlparse(u).path)): raise Mal("Ese archivo no existe")
    if not any(p["n"] == n for p in estado()["pantallas"]): raise Mal(f"No hay una pantalla {n}")
    v = u.lower().endswith((".mp4", ".webm", ".mkv", ".mov"))
    valor = json.dumps([{"filename": u, "enabled": True, "duration": 0, "customDuration": 0, "playbackRate": 0, "alternativePlaybackRate": 0, "loop": True}]) if v else u
    plasma(f"desktops().filter(function(d) {{ return d.screen === {n - 1} }}).forEach(function(d) {{ d.wallpaperPlugin = {json.dumps(VIDEO if v else 'org.kde.image')}; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; d.writeConfig({json.dumps('VideoUrls' if v else 'Image')}, {json.dumps(valor)}); d.reloadConfig() }})")
    return estado()
def main(a):
    si = {"si": True, "no": False}
    if a == ["estado"]: return estado()
    if a == ["estrena"]: time.sleep(12); al_dia(); estrena(); return {}
    if len(a) == 2 and a[0] == "clima" and a[1] in si: return clima(si[a[1]])
    if len(a) == 2 and a[0] == "todas" and a[1] in si: return todas(si[a[1]])
    if len(a) in (2, 3) and a[0] == "carpeta" and (len(a) == 2 or a[2] in si): return carpeta(a[1], si[a[2]] if len(a) == 3 else None)
    if len(a) == 3 and a[0] == "fondo" and a[1].isdigit(): return fondo(int(a[1]), a[2])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
    except NoContesta: print(json.dumps({"error": "El escritorio no contestó"}, ensure_ascii=False)); sys.exit(1)
