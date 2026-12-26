#!/usr/bin/python3
"""Ver y manejar esta PC desde el navegador del celular, sin instalar nada: se lee un codigo QR y listo.

ventanal.py estado | prende | apaga
La imagen y el control salen del portal de KDE, y el video de PipeWire. Solo contesta a direcciones de la casa, con una llave nueva cada vez,
y deja entrar a un solo aparato. La isla dice cuando alguien mira. Si nadie mira en diez minutos, se apaga solo.
"""
import html, http.server, ipaddress, json, os, re, secrets, signal, socket, subprocess, sys, threading, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
APPID = "org.onda.Ventanal"; UNIDAD = f"app-{APPID}@onda.service"; PUERTO, QUIETO = 47801, 600
DATOS = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "onda-ventanal.json")
class Mal(Exception): pass


def corre(*o, t=20):
    try: r = subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t, env={**os.environ, "LC_ALL": "C.UTF-8"}); return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired): return 1, ""
def andando(): return corre("systemctl", "--user", "is-active", UNIDAD)[1].strip() in ("active", "activating")
def leido():
    try:
        with open(DATOS) as f: return json.load(f)
    except (OSError, ValueError): return {}
def anota(**d):
    d = {**leido(), **d}; v = os.umask(0o077)
    try:
        with open(DATOS + ".n", "w") as f: json.dump(d, f)
    finally: os.umask(v)
    os.replace(DATOS + ".n", DATOS)
def direccion():
    m = re.search(r"src (\d+(?:\.\d+){3})", corre("ip", "-4", "route", "get", "1.1.1.1")[1]); return m[1] if m else ""
def permiso(si):
    """El interruptor es el permiso: sin esto KDE preguntaria en la pantalla de la PC, y quien entra desde el celular no esta ahi."""
    p = ("org.freedesktop.impl.portal.PermissionStore", "/org/freedesktop/impl/portal/PermissionStore", "org.freedesktop.impl.portal.PermissionStore")
    return corre("busctl", "--user", "call", *p, *(("SetPermission", "sbssas", "kde-authorized", "true", "remote-desktop", APPID, "1", "yes") if si else ("DeletePermission", "sss", "kde-authorized", "remote-desktop", APPID)))[0] == 0
def estado():
    d = leido(); si = andando() and d.get("listo", False); r = {"si": si, "enlace": "", "quien": "", "qr": []}
    if si:
        ip = direccion(); r.update(enlace=f"http://{ip}:{PUERTO}/{d['llave']}/" if ip else "", quien=d.get("quien", ""))
        if ip:
            import segno
            r["qr"] = ["".join(str(int(x)) for x in f) for f in segno.make(r["enlace"], micro=False, error="m").matrix]
    return r
def prende():
    if andando(): return estado()
    if not direccion(): raise Mal("Conéctate primero a tu wifi")
    if not permiso(True): raise Mal("KDE no dio el permiso para mostrar la pantalla")
    if os.path.exists(DATOS): os.unlink(DATOS)
    anota(llave=secrets.token_urlsafe(18))
    corre("systemd-run", "--user", "--collect", "--quiet", "--unit", UNIDAD, "-p", "PartOf=graphical-session.target", "-p", "TimeoutStopSec=5", "/usr/bin/python3", "-I", os.path.abspath(__file__), "sirve")
    for _ in range(80):
        if leido().get("listo"): return estado()
        time.sleep(.25)
        if _ > 12 and not andando(): break
    e = leido().get("error"); apaga(); raise Mal(e or "No pude mostrar la pantalla")
def apaga():
    corre("systemctl", "--user", "stop", UNIDAD); permiso(False)
    if os.path.exists(DATOS): os.unlink(DATOS)
    return estado()


# ---------------------------------------------------------------- lo que corre mientras esta prendido
class Portal:
    """La captura y el control, pedidos al portal como cualquier programa: asi KDE sabe que se esta mostrando la pantalla y lo dice en la barra."""
    N, O, RD, SC = "org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop", "org.freedesktop.portal.RemoteDesktop", "org.freedesktop.portal.ScreenCast"
    def __init__(self):
        from gi.repository import Gio, GLib
        self.G, self.L, self.bus, self.n = Gio, GLib, Gio.bus_get_sync(Gio.BusType.SESSION, None), 0; V = GLib.Variant; self.turno = threading.Lock()
        self.sesion = self.pide(self.RD, "CreateSession", "(a{sv})", (), {"session_handle_token": V("s", "onda")})["session_handle"]
        self.pide(self.RD, "SelectDevices", "(oa{sv})", (self.sesion,), {"types": V("u", 3)})
        self.pide(self.SC, "SelectSources", "(oa{sv})", (self.sesion,), {"types": V("u", 1), "multiple": V("b", False), "cursor_mode": V("u", 2)})
        s = self.pide(self.RD, "Start", "(osa{sv})", (self.sesion, ""), {}).get("streams") or []
        if not s: raise Mal("KDE no mostró ninguna pantalla")
        self.nodo, p = s[0][0], s[0][1]; self.ancho, self.alto = p.get("size", (1920, 1080))
    def abre(self):
        """La puerta a PipeWire. Cada vez que se arma la imagen hace falta una nueva."""
        r, l = self.bus.call_with_unix_fd_list_sync(self.N, self.O, self.SC, "OpenPipeWireRemote", self.L.Variant("(oa{sv})", (self.sesion, {})), self.L.VariantType("(h)"), self.G.DBusCallFlags.NONE, 10000, None, None); return l.get(r.unpack()[0])
    def pide(self, inter, met, firma, args, op):
        self.n += 1; t = f"onda{self.n}"; op["handle_token"] = self.L.Variant("s", t); r = []; b = self.L.MainLoop()
        ruta = f"{self.O}/request/{self.bus.get_unique_name()[1:].replace('.', '_')}/{t}"
        s = self.bus.signal_subscribe(self.N, "org.freedesktop.portal.Request", "Response", ruta, None, self.G.DBusSignalFlags.NONE, lambda *a: (r.append(a[5].unpack()), b.quit()))
        try: self.bus.call_sync(self.N, self.O, inter, met, self.L.Variant(firma, (*args, op)), None, self.G.DBusCallFlags.NONE, 15000, None); q = self.L.timeout_add_seconds(40, b.quit); b.run(); r and self.L.source_remove(q)
        except self.L.Error as e: raise Mal(f"El portal no contestó: {e.message}") from None
        finally: self.bus.signal_unsubscribe(s)
        if not r or r[0][0]: raise Mal("KDE no dio el permiso para mostrar la pantalla")
        return r[0][1]
    def avisa(self, met, firma, *a):
        """De a una y esperando respuesta: el portal atiende cada pedido en su propio hilo, y sin turno las letras llegan revueltas o se quedan pegadas."""
        with self.turno:
            try: self.bus.call_sync(self.N, self.O, self.RD, met, self.L.Variant(firma, (self.sesion, {}, *a)), None, self.G.DBusCallFlags.NONE, 2000, None)
            except self.L.Error as e: print(met, e.message, file=sys.stderr, flush=True)
    def mueve(self, x, y): self.avisa("NotifyPointerMotionAbsolute", "(oa{sv}udd)", self.nodo, x * self.ancho, y * self.alto)
    def boton(self, b, si): self.avisa("NotifyPointerButton", "(oa{sv}iu)", b, int(si))
    def rueda(self, x, y): self.avisa("NotifyPointerAxis", "(oa{sv}dd)", x, y)
    def tecla(self, k, si): self.avisa("NotifyKeyboardKeysym", "(oa{sv}iu)", k, int(si))


class Imagen:
    """La ultima foto de la pantalla, siempre una sola: si el wifi va lento se saltan cuadros en vez de atrasarse."""
    def __init__(self, p):
        import gi
        gi.require_version("Gst", "1.0")
        from gi.repository import Gst
        Gst.init(None); self.Gst, self.p, self.foto, self.n, self.c, self.fallos, self.error, self.si, self.t = Gst, p, b"", 0, threading.Condition(), [], "", False, None; self.arma()
    def arma(self):
        # El tamaño va completo: si se le deja a GStreamer calcular el alto, lo reduce a un renglon
        p = self.p; a = min(1600, p.ancho) // 2 * 2; b = max(2, round(a * p.alto / p.ancho / 2) * 2)
        self.t = self.Gst.parse_launch(f"pipewiresrc fd={p.abre()} path={p.nodo} do-timestamp=true keepalive-time=500 always-copy=true ! videorate drop-only=true max-rate=24 ! videoconvert ! videoscale add-borders=false ! video/x-raw,format=I420,width={a},height={b} ! jpegenc quality=68 ! appsink name=s emit-signals=true max-buffers=1 drop=true sync=false")
        self.t.get_by_name("s").connect("new-sample", self.llega); b = self.t.get_bus(); b.add_signal_watch(); b.connect("message::error", self.falla)
    def falla(self, b, m):
        """Al cambiar la resolucion o despertar la captura se corta: se arma otra vez. Si insiste, se deja."""
        e = str(m.parse_error()[0]); print(e, file=sys.stderr, flush=True); b.remove_signal_watch(); self.t.set_state(self.Gst.State.NULL); h = time.monotonic(); self.fallos = [x for x in self.fallos if h - x < 60] + [h]
        if len(self.fallos) > 5: self.error = e; return
        self.arma(); self.anda(self.si)
    def llega(self, s):
        b = s.emit("pull-sample").get_buffer()
        with self.c: self.foto = b.extract_dup(0, b.get_size()); self.n += 1; self.c.notify_all()
        return self.Gst.FlowReturn.OK
    def anda(self, si): self.si = si; self.t.set_state(self.Gst.State.PLAYING if si else self.Gst.State.PAUSED)
    def sigue(self, n):
        with self.c:
            if self.n == n: self.c.wait(1)
            return self.n, self.foto


TECLAS = {"Backspace": 0xff08, "Tab": 0xff09, "Enter": 0xff0d, "Escape": 0xff1b, "Delete": 0xffff, "ArrowLeft": 0xff51, "ArrowUp": 0xff52, "ArrowRight": 0xff53, "ArrowDown": 0xff54, "Home": 0xff50, "End": 0xff57, "Super": 0xffeb, "Ctrl": 0xffe3, "Alt": 0xffe9, "Shift": 0xffe1}
def simbolo(c): n = ord(c); return n if 0x20 <= n <= 0x7e or 0xa0 <= n <= 0xff else 0x01000000 + n
def hace(p, e):
    """Lo que toco la persona. Cada dato se revisa: viene de la red."""
    q = e.get("q"); num = lambda k, a, b: max(a, min(b, float(e.get(k, 0))))
    if q == "mueve": p.mueve(num("x", 0, 1), num("y", 0, 1))
    elif q == "clic":
        p.mueve(num("x", 0, 1), num("y", 0, 1)); b = {"der": 0x111, "med": 0x112}.get(e.get("b"), 0x110)
        for _ in range(2 if e.get("doble") else 1): p.boton(b, True); p.boton(b, False)
    elif q in ("baja", "sube"): p.mueve(num("x", 0, 1), num("y", 0, 1)); p.boton(0x110, q == "baja")
    elif q == "rueda": p.rueda(num("x", -400, 400), num("y", -400, 400))
    elif q == "texto":
        for c in str(e.get("t", ""))[:200]: k = TECLAS["Enter"] if c == "\n" else simbolo(c); p.tecla(k, True); p.tecla(k, False)
    elif q == "tecla":
        l = [TECLAS[k] if k in TECLAS else simbolo(k) for k in str(e.get("k", "")).split("+")[:4] if k in TECLAS or len(k) == 1]
        for k in l: p.tecla(k, True)
        for k in reversed(l): p.tecla(k, False)


candado_manos = threading.Lock()
def manos(p, l):
    """Todo lo de un envio junto, sin que otro se meta en la mitad."""
    with candado_manos:
        for e in l: hace(p, e)


def sirve():
    from gi.repository import GLib
    from recado import Fallo, pide
    def isla(t, x):
        try: pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", json.dumps({"tipo": "cuidado", "titulo": t, "texto": x}, ensure_ascii=False), espera=3)
        except Fallo: pass
    llave = leido().get("llave", "")
    if len(llave) < 16: return 2
    try: p = Portal(); im = Imagen(p)
    except Mal as e: anota(error=str(e)); return 1
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ventanal.html"), encoding="utf-8") as f: pagina = f.read().replace("NOMBRE", html.escape(socket.gethostname())).encode()
    quien = {"ip": "", "ultimo": time.monotonic(), "mira": 0}; candado = threading.Lock()
    class Atiende(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"; timeout = 30
        def log_message(self, *a): pass
        def pasa(self):
            """La llave en la direccion, desde la casa, y un solo aparato a la vez."""
            ip = ipaddress.ip_address(self.client_address[0].removeprefix("::ffff:")); q = self.path.split("?")[0].split("/")
            if len(q) != 3 or not secrets.compare_digest(q[1].encode(), llave.encode()) or not (ip.is_private or ip.is_loopback): self.manda(404, b"", "text/plain"); return None
            with candado:
                if quien["ip"] and quien["ip"] != str(ip) and (quien["mira"] or time.monotonic() - quien["ultimo"] < 15): self.manda(403, "Otro aparato ya está mirando".encode(), "text/plain; charset=utf-8"); return None
                nuevo = quien["ip"] != str(ip); quien["ip"] = str(ip); quien["ultimo"] = time.monotonic()
            if nuevo: anota(quien=str(ip)); threading.Thread(target=isla, args=("Alguien ve tu pantalla", f"Desde {ip}. Se quita en Ajustes, Red"), daemon=True).start()
            return q[2]
        def manda(self, c, d, t):
            self.send_response(c); self.send_header("Content-Type", t); self.send_header("Content-Length", str(len(d))); self.send_header("Cache-Control", "no-store"); self.send_header("Referrer-Policy", "no-referrer"); self.send_header("X-Frame-Options", "DENY"); self.end_headers(); self.wfile.write(d)
        def do_GET(self):
            q = self.pasa()
            if q == "": self.manda(200, pagina, "text/html; charset=utf-8")
            elif q == "v": self.video()
            elif q is not None: self.manda(404, b"", "text/plain")
        def video(self):
            self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=onda"); self.send_header("Cache-Control", "no-store"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True; n = -1
            with candado:
                quien["mira"] += 1
                if quien["mira"] == 1: im.anda(True)
            try:
                while True:
                    m, f = im.sigue(n)
                    if f: self.wfile.write(b"--onda\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(f) + f + b"\r\n"); self.wfile.flush()
                    n = m; quien["ultimo"] = time.monotonic()
            except OSError: pass
            finally:
                with candado:
                    quien["mira"] -= 1; quien["ultimo"] = time.monotonic()
                    if not quien["mira"]: im.anda(False)
        def do_POST(self):
            q = self.pasa()
            if q is None: return
            n = int(self.headers.get("Content-Length") or 0)
            if q != "t" or n > 20000: self.close_connection = True; return self.manda(400, b"", "text/plain")
            try:
                manos(p, json.loads(self.rfile.read(n))[:60])
            except (ValueError, TypeError, KeyError, AttributeError): return self.manda(400, b"", "text/plain")
            self.manda(200, b"", "text/plain")
    class Servidor(http.server.ThreadingHTTPServer): daemon_threads = True; allow_reuse_address = True
    try: s = Servidor(("0.0.0.0", PUERTO), Atiende)
    except OSError: anota(error="Otro programa ya usa ese lugar"); return 1
    b = GLib.MainLoop(); im.anda(False); threading.Thread(target=s.serve_forever, daemon=True).start(); anota(listo=True)
    def revisa():
        if im.error: print(im.error, file=sys.stderr); b.quit(); return False
        if not quien["mira"] and time.monotonic() - quien["ultimo"] > QUIETO: isla("Dejé de mostrar tu pantalla", "Nadie la miró en diez minutos"); b.quit(); return False
        if quien["ip"] and not quien["mira"] and time.monotonic() - quien["ultimo"] > 15 and leido().get("quien"): quien["ip"] = ""; anota(quien="")
        return True
    GLib.timeout_add_seconds(5, revisa); GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, b.quit); b.run(); permiso(False)
    try: os.unlink(DATOS)
    except OSError: pass
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["sirve"]: os._exit(sirve())
    try: r = {"estado": estado, "prende": prende, "apaga": apaga}[a[0] if len(a) == 1 else ""]()
    except KeyError: sys.exit(__doc__)
    except Mal as e: r = {**estado(), "error": str(e)}
    print(json.dumps(r, ensure_ascii=False)); sys.exit("error" in r)
