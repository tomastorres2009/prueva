#!/usr/bin/python3 -I
"""Cuando Chrome, VS Code, LibreOffice u otro programa pide abrir o guardar, contesta la ventana de Onda (onda-elegir).

Es la mitad «de adentro» del portal de escritorios (org.freedesktop.impl.portal.FileChooser): lo llama xdg-desktop-portal y nadie mas.
"""
import json, os, subprocess, sys, urllib.parse
import dbus, dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
F = "org.freedesktop.impl.portal.FileChooser"; ELEGIR = "/usr/bin/onda-elegir"
def ruta(b): return bytes(b).rstrip(b"\0").decode(errors="surrogateescape") if b else ""
def uri(r): return "file://" + urllib.parse.quote(os.fsencode(r))
NOMBRE = {"image/*": "Fotos", "video/*": "Videos", "audio/*": "Música", "text/plain": "Texto"}
TITULOS = {"file upload": "Elegir un archivo", "open": "Abrir", "open file": "Abrir un archivo", "open files": "Abrir archivos", "save": "Guardar", "save as": "Guardar como", "save file": "Guardar archivo", "save image": "Guardar imagen", "save image as": "Guardar imagen", "select file": "Elegir un archivo",
           "select a file": "Elegir un archivo", "select files": "Elegir archivos", "choose file": "Elegir un archivo", "choose files": "Elegir archivos", "select folder": "Elegir una carpeta", "select a folder": "Elegir una carpeta", "open folder": "Abrir una carpeta", "choose folder": "Elegir una carpeta", "export": "Exportar", "import": "Importar", "save page": "Guardar página", "page save": "Guardar página", "all files": "", "todos los archivos": ""}
def rotulo(t):
    """El titulo que manda el programa, sin su apellido («- Mozilla Firefox») y en español si es de los de siempre."""
    t = str(t).strip()
    for s in (" — ", " – ", " - "):
        a, _, b = t.rpartition(s)
        if a and (s == " — " or a.lower().strip() in TITULOS or a.strip() in TITULOS.values() or b in ("Mozilla Firefox", "Google Chrome", "Chromium")): t = a.strip()
    return TITULOS.get(t.lower().rstrip(".… "), t)
def tipos(f):
    """Cada filtro trae nombres (*.png) o tipos (image/png): los tipos se pasan a nombres con la lista del sistema."""
    v = []
    for k, x in f:
        x = str(x)
        if int(k) == 0: v += [caja(x)]
        else: v += [g for t, g in tabla() if t == x or x.endswith("/*") and t.startswith(x[:-1])]
    return list(dict.fromkeys(v)) or ["*"]
def caja(x):
    """GTK manda *.[pP][nN][gG]; aqui las mayusculas dan igual."""
    import re
    return re.sub(r"\[(\w)(\w)\]", lambda m: m[1].lower() if m[1].lower() == m[2].lower() else m[0], x)
T = []
def tabla():
    if not T:
        try:
            with open("/usr/share/mime/globs2") as f:
                for l in f:
                    c = l.rstrip("\n").split(":")
                    if len(c) >= 3 and l[0] != "#": T.append((c[1], c[2]))
        except OSError: pass
    return T
class Pedido(dbus.service.Object):
    def __init__(s, bus, donde): super().__init__(bus, donde); s.p = None
    @dbus.service.method("org.freedesktop.impl.portal.Request")
    def Close(s): s.p and s.p.poll() is None and s.p.terminate()
class Portal(dbus.service.Object):
    def pide(s, handle, padre, titulo, o, modo, ok):
        F_ = [(str(n), tipos(f), (n, f)) for n, f in o.get("filters", [])]; ya = o.get("current_filter"); cual = 0
        if ya:
            i = next((i for i, x in enumerate(F_) if x[0] == str(ya[0])), -1)
            if i < 0: F_.append((str(ya[0]), tipos(ya[1]), ya)); i = len(F_) - 1
            cual = i
        d = {"modo": modo, "varios": bool(o.get("multiple", False)), "titulo": rotulo(titulo) if modo != "carpeta" or titulo else "", "padre": str(padre), "carpeta": ruta(o.get("current_folder")), "filtro": cual, "recuerda": modo,
             "filtros": [{"dice": NOMBRE.get(n, n), "tipos": t} for n, t, _ in F_], "nombre": str(o.get("current_name", ""))}
        if o.get("accept_label"): d["boton"] = str(o["accept_label"]).replace("_", "")
        if o.get("current_file"): r = ruta(o["current_file"]); d["nombre"] = os.path.basename(r); d["carpeta"] = os.path.dirname(r) if os.path.exists(r) or not d["carpeta"] else d["carpeta"]
        if o.get("files") is not None: d["modo"] = "carpeta"
        q = Pedido(s.connection, handle); q.p = subprocess.Popen([ELEGIR, json.dumps(d)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, start_new_session=True)
        def fin(*_):
            sal = q.p.stdout.read().decode(errors="surrogateescape").strip().split("\n")[-1]; q.p.wait(); q.remove_from_connection()
            try: r = json.loads(sal)
            except ValueError: r = {}
            v = r.get("rutas") or []
            if not v: return ok(dbus.UInt32(1), dbus.Dictionary({}, signature="sv"))
            if o.get("files") is not None: v = [libre(v[0], ruta(x)) for x in o["files"]]
            z = {"uris": dbus.Array([uri(x) for x in v], signature="s"), "choices": dbus.Array([(c[0], c[3]) for c in o.get("choices", [])], signature="(ss)")}
            if modo == "abrir": z["writable"] = dbus.Boolean(all(os.access(x, os.W_OK) for x in v))
            i = r.get("filtro", 0)
            if F_ and 0 <= i < len(F_): z["current_filter"] = F_[i][2]
            ok(dbus.UInt32(0), dbus.Dictionary(z, signature="sv"))
        GLib.io_add_watch(q.p.stdout, GLib.IO_HUP, lambda *a: (fin(), False)[1])
    @dbus.service.method(F, in_signature="osssa{sv}", out_signature="ua{sv}", async_callbacks=("ok", "mal"))
    def OpenFile(s, handle, app, padre, titulo, o, ok, mal): s.pide(handle, padre, titulo, o, "carpeta" if o.get("directory") else "abrir", ok)
    @dbus.service.method(F, in_signature="osssa{sv}", out_signature="ua{sv}", async_callbacks=("ok", "mal"))
    def SaveFile(s, handle, app, padre, titulo, o, ok, mal): s.pide(handle, padre, titulo, o, "guardar", ok)
    @dbus.service.method(F, in_signature="osssa{sv}", out_signature="ua{sv}", async_callbacks=("ok", "mal"))
    def SaveFiles(s, handle, app, padre, titulo, o, ok, mal): s.pide(handle, padre, titulo, {**o, "files": o.get("files", [])}, "carpeta", ok)
def libre(d, n):
    a, e = os.path.splitext(os.path.basename(n)); r = f"{d}/{a}{e}"; i = 2
    while os.path.lexists(r): r = f"{d}/{a} ({i}){e}"; i += 1
    return r
if __name__ == "__main__":
    DBusGMainLoop(set_as_default=True); bus = dbus.SessionBus()
    n = dbus.service.BusName("org.freedesktop.impl.portal.desktop.onda", bus, do_not_queue=True); Portal(bus, "/org/freedesktop/portal/desktop"); GLib.MainLoop().run()
