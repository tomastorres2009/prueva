#!/usr/bin/python3
"""Widgets de las apps en la pantalla de bloqueo.

Cualquier app habla por D-Bus con  org.onda.Tarjetas  /org/onda/Tarjetas :
  Pon(json) -> json      pone o cambia un widget suyo      {"id": "pareja", "foto": ..., "titulo": ..., "acciones": [...]}
  Quita(id)              lo saca
  Toco(app, id, accion)  señal: la persona tocó el widget (accion vacia) o uno de sus botones

Una app manda datos, nunca codigo: en esa pantalla se escribe la clave, asi que lo que se ve lo dibuja Onda. Las fotos
se abren aca y se vuelven a guardar, para que la pantalla de bloqueo no lea un archivo hecho por otro. Nada sale
hasta que la persona dice que si, porque la pantalla de bloqueo la ve cualquiera. Todo esto esta contado para quien
hace apps en /usr/share/doc/onda/widgets.md

  tarjetas.py servicio | lista | permite APP | niega APP | olvida APP | pon [JSON] | ejemplo | quita ID
"""
import base64, binascii, hashlib, io, json, os, re, subprocess, sys, threading, time
NOMBRE, RUTA = "org.onda.Tarjetas", "/org/onda/Tarjetas"
CASA = os.path.expanduser("~/.local/share/onda/tarjetas.json")
FOTOS = os.path.expanduser("~/.cache/onda/tarjetas")
TAM = ("chica", "ancha", "grande")
GLIFOS = ("corazon", "mensaje", "llamada", "si", "no", "play", "pausa", "mas", "camara", "sonrisa")
POR_APP, FOTO_MAX, LADO = 3, 12_000_000, 1000


class Mal(Exception): pass


# --- lo que llega de una app ---
def texto(v, largo):
    if v is None: return ""
    if not isinstance(v, (str, int, float)): raise Mal("Un texto no es texto")
    # Sin saltos ni caracteres que den vuelta el renglon: podrian hacerse pasar por un aviso de Onda.
    return re.sub(r"[\x00-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069]+", " ", str(v)).strip()[:largo]


def foto(v, aislada):
    """Guarda una copia propia de la foto y devuelve su ruta. Acepta una ruta o la foto en base64."""
    if not v: return ""
    from PIL import Image, ImageOps
    if not isinstance(v, str): raise Mal("La foto va como ruta o en base64")
    if v.startswith(("/", "file://")):
        # Una app aislada no puede pedir que se lea por ella un archivo que ella no ve.
        if aislada: raise Mal("Desde una app aislada, la foto va en base64")
        from urllib.parse import unquote
        r = unquote(v[7:]) if v.startswith("file://") else v
        try:
            if not os.path.isfile(r) or os.path.getsize(r) > FOTO_MAX: raise Mal("La foto no existe o es muy grande")
            with open(r, "rb") as f: b = f.read(FOTO_MAX)
        except OSError: raise Mal("No se pudo leer la foto") from None
    else:
        if len(v) > FOTO_MAX * 4 // 3 + 100: raise Mal("La foto es muy grande")
        try: b = base64.b64decode(v.split(",", 1)[1] if v.startswith("data:") else v, validate=True)
        except (binascii.Error, ValueError, IndexError): raise Mal("La foto no llegó bien") from None
    ruta = f"{FOTOS}/{hashlib.sha256(b).hexdigest()[:32]}.jpg"
    if os.path.exists(ruta): return ruta
    try:
        with Image.open(io.BytesIO(b), formats=("JPEG", "PNG", "WEBP")) as i:
            if i.width * i.height > 40_000_000: raise Mal("La foto tiene demasiados píxeles")
            i.draft("RGB", (LADO, LADO)); i = ImageOps.exif_transpose(i); i.thumbnail((LADO, LADO))
            if i.mode != "RGB":
                a = i.convert("RGBA"); i = Image.new("RGB", a.size, "#241c30"); i.paste(a, mask=a.getchannel("A"))
            os.makedirs(FOTOS, mode=0o700, exist_ok=True); i.save(ruta + ".n", "JPEG", quality=88); os.replace(ruta + ".n", ruta)
    except Mal: raise
    except Exception: raise Mal("Ese archivo no es una foto") from None
    return ruta


def limpia(d, aislada):
    if not isinstance(d, dict): raise Mal("Va un objeto JSON")
    i = str(d.get("id") or "widget")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,60}", i): raise Mal("El id va con letras, números, punto o guion")
    t = {"id": i, "tam": d.get("tam") if d.get("tam") in TAM else "ancha", "titulo": texto(d.get("titulo"), 60), "texto": texto(d.get("texto"), 180), "pie": texto(d.get("pie"), 60),
         "foto": foto(d.get("foto"), aislada), "color": d["color"].lower() if re.fullmatch(r"#[0-9A-Fa-f]{6}", str(d.get("color"))) else "", "visto": time.time()}
    p = d.get("personas") or []
    if not isinstance(p, list) or not all(isinstance(x, dict) for x in p): raise Mal("personas es una lista")
    t["personas"] = [{"nombre": texto(x.get("nombre"), 30), "foto": foto(x.get("foto"), aislada)} for x in p[:4]]
    if d.get("progreso") is not None:
        try: t["progreso"] = max(0, min(100, float(d["progreso"])))
        except (TypeError, ValueError): raise Mal("progreso va de 0 a 100") from None
    # Un contador se sigue moviendo solo, sin que la app tenga que estar abierta.
    c = d.get("cuenta")
    if c:
        if not isinstance(c, dict) or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(c.get("dia"))): raise Mal("cuenta lleva dia: AAAA-MM-DD")
        t["cuenta"] = {"dia": c["dia"], "dice": texto(c.get("dice"), 40)}
    a = d.get("acciones") or []
    if not isinstance(a, list) or not all(isinstance(x, dict) and re.fullmatch(r"[A-Za-z0-9._-]{1,40}", str(x.get("id"))) for x in a): raise Mal("Cada acción lleva un id")
    t["acciones"] = [{"id": x["id"], "dice": texto(x.get("dice"), 30) or x["id"], "glifo": x.get("glifo") if x.get("glifo") in GLIFOS else "mas", "bloqueado": x.get("bloqueado") is True} for x in a[:3]]
    if d.get("minutos"):
        try: t["vence"] = time.time() + max(1, min(525600, float(d["minutos"]))) * 60
        except (TypeError, ValueError): raise Mal("minutos es un número") from None
    if not any(t.get(k) for k in ("titulo", "texto", "foto", "personas", "cuenta")): raise Mal("El widget está vacío")
    return t


# --- quien habla ---
def ficha(app):
    """Nombre e icono salen de la app instalada, no de lo que ella diga."""
    from gi.repository import GLib
    for d in (os.path.expanduser("~/.local/share"), os.path.expanduser("~/.local/share/flatpak/exports/share"), "/var/lib/flatpak/exports/share", "/usr/local/share", "/usr/share"):
        k = GLib.KeyFile()
        try: k.load_from_file(f"{d}/applications/{app}.desktop", GLib.KeyFileFlags.NONE); return {"nombre": k.get_locale_string("Desktop Entry", "Name", None), "icono": k.get_string("Desktop Entry", "Icon")}
        except GLib.Error: continue
    return None


def quien(pid, dice):
    """(app, aislada). A una app aislada se le cree solo a la caja en la que corre."""
    try:
        with open(f"/proc/{pid}/root/.flatpak-info") as f: m = re.search(r"^name=(\S+)", f.read(), re.M)
        if m: return m[1], True
    except FileNotFoundError: pass
    except OSError: raise Mal("No se pudo saber qué app es") from None
    if dice:
        a = str(dice).removesuffix(".desktop")
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,120}", a) or not ficha(a): raise Mal(f"No hay una app instalada llamada {a[:60]}")
        return a, False
    try:
        with open(f"/proc/{pid}/cgroup") as f: u = f.read().strip().rsplit("/", 1)[-1]
    except OSError: u = ""
    u = re.sub(r"\\x([0-9a-f]{2})", lambda m: chr(int(m[1], 16)), u)
    m = re.fullmatch(r"app-(.+?)(?:@[^@]*\.service|-\d+\.scope|\.service)", u)
    for a in ((m[1], m[1].split("-", 1)[-1]) if m else ()):
        if ficha(a): return a, False
    raise Mal("Di qué app eres: agrega «app» con el nombre de tu archivo .desktop")


def servicio():
    import dbus, dbus.service
    from dbus.mainloop.glib import DBusGMainLoop
    from gi.repository import GLib
    DBusGMainLoop(set_as_default=True)

    class Tarjetas(dbus.service.Object):
        def __init__(self, bus):
            super().__init__(dbus.service.BusName(NOMBRE, bus, do_not_queue=True), RUTA)
            self.bus = bus; self.duenos = {}; self.esperan = []; self.luego = None; self.pregunta = {}; self.ultimo = {}; self.usado = time.monotonic()
            try:
                with open(CASA) as f: self.apps = json.load(f)["apps"]
            except (OSError, ValueError, KeyError): self.apps = {}
            self.version = str(time.time_ns())
            bus.add_signal_receiver(self.abrio, "ActiveChanged", "org.freedesktop.ScreenSaver", path="/ScreenSaver")
            GLib.timeout_add_seconds(10, self.reloj)

        # --- para las apps ---
        @dbus.service.method(NOMBRE, in_signature="s", out_signature="s", sender_keyword="de")
        def Pon(self, d, de=None):
            try:
                try: d = json.loads(d)
                except ValueError: raise Mal("Eso no es JSON") from None
                app, aislada = self.quien(de, d.get("app") if isinstance(d, dict) else None)
                if time.monotonic() - self.ultimo.get(app, -9) < 0.25: raise Mal("Muy seguido. Espera un momento")
                self.ultimo[app] = time.monotonic(); t = limpia(d, aislada)
                a = self.apps.setdefault(app, {"permiso": None, "widgets": {}})
                if t["id"] not in a["widgets"] and len(a["widgets"]) >= POR_APP: raise Mal(f"Cada app puede tener {POR_APP} widgets")
                a["widgets"][t["id"]] = t; self.duenos.setdefault(app, set()).add(de); self.guarda()
                if a["permiso"] is None: self.pide(app)
                return json.dumps({"estado": {None: "espera", True: "puesto", False: "negado"}[a["permiso"]], "app": app})
            except Mal as e: return json.dumps({"error": str(e)}, ensure_ascii=False)

        @dbus.service.method(NOMBRE, in_signature="s", out_signature="s", sender_keyword="de")
        def Quita(self, d, de=None):
            try:
                i, _, dice = str(d).partition("@"); app, _ = self.quien(de, dice or None)
                if not self.apps.get(app, {}).get("widgets", {}).pop(i, None): raise Mal("No hay un widget con ese id")
                self.guarda(); return json.dumps({"estado": "quitado"})
            except Mal as e: return json.dumps({"error": str(e)}, ensure_ascii=False)

        @dbus.service.signal(NOMBRE, signature="sss")
        def Toco(self, app, i, accion): pass
        @dbus.service.signal(NOMBRE, signature="")
        def Cambio(self): pass

        # --- para la pantalla de bloqueo y Ajustes ---
        @dbus.service.method(NOMBRE, in_signature="s", out_signature="s", sender_keyword="de", async_callbacks=("listo", "falla"))
        def Bloqueo(self, version, de=None, listo=None, falla=None):
            """Contesta enseguida si hay algo nuevo; si no, cuando lo haya (o a los 20 s)."""
            if self.ajena(de): return falla(dbus.DBusException("No", name=NOMBRE + ".No"))
            self.usado = time.monotonic()
            if str(version) != self.version: return listo(self.vista())
            self.esperan = self.esperan[-7:] + [(listo, time.monotonic() + 20)]

        @dbus.service.method(NOMBRE, in_signature="sss", out_signature="b", sender_keyword="de")
        def Toca(self, app, i, accion, de=None):
            """True si ya le llego a la app; False si queda para cuando entre."""
            t = self.apps.get(str(app), {}).get("widgets", {}).get(str(i))
            if self.ajena(de) or not t or not self.apps[app]["permiso"]: return False
            a = next((x for x in t["acciones"] if x["id"] == accion), None)
            if accion and not a: return False
            if a and a["bloqueado"] and self.viva(app): self.Toco(app, i, accion); return True
            self.luego = (str(app), str(i), str(accion), time.monotonic() + 90)   # al entrar; si no entra, se olvida
            return False

        @dbus.service.method(NOMBRE, in_signature="", out_signature="s", sender_keyword="de")
        def Lista(self, de=None):
            if self.ajena(de): return "[]"
            return json.dumps([{"app": k, **(ficha(k) or {"nombre": k, "icono": ""}), "permiso": a["permiso"], "widgets": [{"id": w["id"], "titulo": w["titulo"] or w["texto"] or w["id"]} for w in a["widgets"].values()]} for k, a in sorted(self.apps.items())], ensure_ascii=False)

        @dbus.service.method(NOMBRE, in_signature="sb", out_signature="b", sender_keyword="de")
        def Permite(self, app, si, de=None):
            if self.ajena(de) or app not in self.apps: return False
            self.apps[app]["permiso"] = bool(si); self.guarda()
            # Ya contestó en Ajustes o en la terminal: el aviso sobra. Con SIGINT notify-send cierra el suyo.
            if self.pregunta.get(app): self.pregunta[app].send_signal(2)
            return True

        @dbus.service.method(NOMBRE, in_signature="s", out_signature="b", sender_keyword="de")
        def Olvida(self, app, de=None):
            if self.ajena(de) or not self.apps.pop(str(app), None): return False
            self.guarda(); return True

        # --- por dentro ---
        def pid(self, de): return int(self.bus.call_blocking("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "GetConnectionUnixProcessID", "s", (de,)))
        def quien(self, de, dice): return quien(self.pid(de), dice)
        def ajena(self, de):
            """Las apps aisladas no se dan permiso solas ni miran los widgets de otras."""
            try: p = self.pid(de); os.stat(f"/proc/{p}/root/.flatpak-info"); return True
            except FileNotFoundError: return False
            except PermissionError: return not self.del_escritorio(p)
            except (OSError, dbus.DBusException): return True   # si no se puede saber, no
        def del_escritorio(self, p):
            """La pantalla de bloqueo se cierra a las miradas de otros programas, y por eso no se ve si esta aislada.
            Se le cree solo si su padre es KWin: una app aislada nunca nace de ahi."""
            try:
                with open(f"/proc/{p}/stat") as f: padre = int(f.read().rsplit(")", 1)[1].split()[1])
                return padre > 1 and padre == self.pid("org.kde.KWin")
            except (OSError, ValueError, IndexError, dbus.DBusException): return False
        def viva(self, app):
            """Una app puede hablar desde varios programas: basta con que quede uno para recibir el toque."""
            v = {d for d in self.duenos.get(app, ()) if self.bus.name_has_owner(d)}; self.duenos[app] = v; return bool(v)

        def vista(self):
            v = [{"app": k, "de": (ficha(k) or {"nombre": k})["nombre"], **{x: y for x, y in w.items() if x not in ("visto", "vence")}} for k, a in self.apps.items() if a["permiso"] for w in a["widgets"].values()]
            return json.dumps({"version": self.version, "widgets": v}, ensure_ascii=False)

        def guarda(self):
            os.makedirs(os.path.dirname(CASA), mode=0o700, exist_ok=True)
            with open(os.open(CASA + ".n", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump({"apps": self.apps}, f, ensure_ascii=False)
            os.replace(CASA + ".n", CASA)
            usa = {os.path.basename(r) for a in self.apps.values() for w in a["widgets"].values() for r in [w["foto"], *(p["foto"] for p in w["personas"])] if r}
            for n in os.listdir(FOTOS) if os.path.isdir(FOTOS) else ():
                if re.fullmatch(r"[0-9a-f]{32}\.jpg", n) and n not in usa: os.unlink(f"{FOTOS}/{n}")
            self.version = str(time.time_ns()); e, self.esperan = self.esperan, []
            for listo, _ in e: listo(self.vista())
            self.Cambio()

        def pide(self, app):
            if app in self.pregunta: return
            self.pregunta[app] = None; f = ficha(app) or {"nombre": app, "icono": ""}
            def corre():
                try: p = self.pregunta[app] = subprocess.Popen(["notify-send", "-a", "Onda", "-i", f["icono"] or "preferences-desktop", "-t", "60000", "-A", "si=Permitir", "-A", "no=No permitir", f"{f['nombre']} quiere un widget en tu pantalla de bloqueo", "Lo va a ver cualquiera que mire tu PC bloqueada."], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); r = p.communicate(timeout=90)[0].strip()
                except OSError: r = ""
                except subprocess.TimeoutExpired: p.kill(); r = ""
                GLib.idle_add(contesta, r)
            def contesta(r):
                self.usado = time.monotonic(); self.pregunta.pop(app, None)
                # Sin respuesta queda pendiente en Ajustes; no se vuelve a preguntar por cada cambio.
                if app in self.apps and r in ("si", "no"): self.apps[app]["permiso"] = r == "si"; self.guarda()
                elif app in self.apps and self.apps[app]["permiso"] is None: self.pregunta[app] = None
            threading.Thread(target=corre, daemon=True).start()

        def abrio(self, bloqueada):
            if bloqueada or not self.luego: return
            app, i, accion, hasta = self.luego; self.luego = None
            if time.monotonic() > hasta: return
            if self.viva(app): self.Toco(app, i, accion)
            subprocess.Popen(["gtk-launch", app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

        def reloj(self):
            h = time.monotonic(); v = [e for e in self.esperan if e[1] <= h]; self.esperan = [e for e in self.esperan if e[1] > h]
            for listo, _ in v: listo(self.vista())
            viejos = [(k, i) for k, a in self.apps.items() for i, w in a["widgets"].items() if w.get("vence", 9e99) < time.time()]
            for k, i in viejos: self.apps[k]["widgets"].pop(i)
            if viejos: self.guarda()
            # Nadie mira y nadie espera: se cierra. D-Bus lo vuelve a abrir cuando haga falta.
            if self.esperan or self.luego: self.usado = h
            if h - max(self.usado, *self.ultimo.values(), 0) > 120 and not any(self.viva(k) for k in self.duenos): bucle.quit()
            return True

    bucle = GLib.MainLoop()
    try: t = Tarjetas(dbus.SessionBus())
    except dbus.exceptions.NameExistsException: return 0
    bucle.run(); return 0


def pide(met, *a):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
    from recado import pide as p
    return p(NOMBRE, RUTA, NOMBRE, met, *a, espera=30)   # recien encendida desde una USB lenta, el servicio tarda en abrir


EJEMPLO = {"app": "onda-ajustes", "id": "ejemplo", "tam": "grande", "foto": "/usr/share/wallpapers/Onda-Atardecer/contents/images/2560x1440.jpg", "titulo": "Así se ve un widget", "texto": "Foto, texto y botones de una app", "pie": "Ejemplo de Onda",
           "acciones": [{"id": "corazon", "dice": "Me gusta", "glifo": "corazon", "bloqueado": True}, {"id": "abrir", "dice": "Escribir", "glifo": "mensaje"}]}


def main(a):
    if a == ["servicio"]: return servicio()
    if a == ["lista"]: r = json.loads(pide("Lista"))
    elif len(a) == 2 and a[0] in ("permite", "niega"): r = {"bien": True} if pide("Permite", a[1], a[0] == "permite") else {"error": "Esa app no ha pedido un widget"}
    elif len(a) == 2 and a[0] == "olvida": r = {"bien": True} if pide("Olvida", a[1]) else {"error": "Esa app no tiene widgets"}
    elif a and a[0] == "pon" and len(a) < 3: r = json.loads(pide("Pon", a[1] if len(a) == 2 else sys.stdin.read()))
    elif len(a) == 2 and a[0] == "quita": r = json.loads(pide("Quita", a[1]))
    elif a == ["ejemplo"]: r = json.loads(pide("Pon", json.dumps(EJEMPLO))); r = r if r.get("error") else {"bien": bool(pide("Permite", "onda-ajustes", True))}
    else: return 2
    print(json.dumps(r, ensure_ascii=False)); return 1 if isinstance(r, dict) and r.get("error") else 0


if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Exception as e:
        if type(e).__name__ != "Fallo": raise
        print(json.dumps({"error": "El servicio de widgets no contestó"}, ensure_ascii=False)); sys.exit(1)
