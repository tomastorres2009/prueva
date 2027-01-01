#!/usr/bin/python3
"""Motor de Compartir. Cuenta lo que hace en renglones JSON.

compartir.py equipos                        con quien se puede compartir ahora
compartir.py qr [ARCHIVO...]                enlace para cualquier celular de tu wifi: baja y sube desde el navegador
compartir.py wifi|bt|cable DESTINO ARCHIVO...
Un archivo a la vez: {"n": numero, "hecho": bytes, "total": bytes, "fase": "va|listo|error"}
"""
import ctypes, html, http.server, json, os, re, secrets, shutil, signal, socket, subprocess, sys, threading, time, urllib.parse
PUERTO, QUIETO = 47800, 600      # el cortafuegos abre este puerto solo para la red de casa
candado = threading.Lock()


def di(**k):
    with candado: print(json.dumps(k, ensure_ascii=False), flush=True)


def corre(*a, espera=8):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=espera).stdout
    except (OSError, subprocess.TimeoutExpired): return ""


def mi_ip():
    """La direccion con la que esta PC sale a la red. No manda nada: solo pregunta por donde saldria."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try: s.connect(("192.0.2.1", 9)); return s.getsockname()[0]
    except OSError: return ""
    finally: s.close()


def bajadas():
    d = corre("xdg-user-dir", "DOWNLOAD").strip()
    return d if d and os.path.isdir(d) else os.path.expanduser("~")


def cola(rutas):
    v = expande(rutas); di(archivos=[{"nombre": n, "total": os.path.getsize(r)} for n, r in v]); return v


def expande(rutas, tope=500):
    """Archivos sueltos; de las carpetas, todo lo que tienen adentro. Los enlaces no se siguen."""
    v = []
    for r in rutas:
        r = os.path.abspath(r)
        if os.path.isfile(r): v.append((os.path.basename(r), r))
        elif os.path.isdir(r):
            for d, _, fs in os.walk(r):
                v += [(os.path.relpath(os.path.join(d, f), os.path.dirname(r)), os.path.join(d, f)) for f in sorted(fs) if not os.path.islink(os.path.join(d, f))]
        if len(v) >= tope: break
    return v[:tope]


def libre(carpeta, nombre):
    """Un nombre que no pise nada."""
    a, b = os.path.splitext(nombre); n = 1; r = os.path.join(carpeta, nombre)
    while os.path.exists(r): n += 1; r = os.path.join(carpeta, f"{a} ({n}){b}")
    return r


def equipos():
    wifi = []
    for l in corre("kdeconnect-cli", "-a", "--id-name-only").splitlines():
        i, _, n = l.partition(" ")
        if re.fullmatch(r"[0-9a-zA-Z_-]{16,}", i): wifi.append({"id": i, "nombre": n.strip() or "Equipo"})
    bt = []
    for l in corre("bluetoothctl", "devices", "Paired").splitlines():
        m = re.match(r"Device ((?:[0-9A-F]{2}:){5}[0-9A-F]{2}) (.+)", l)
        if m:
            info = corre("bluetoothctl", "info", m[1]); tipo = (re.search(r"Icon: (\S+)", info) or [0, ""])[1]
            # Solo los que saben recibir archivos.
            if "OBEX Object Push" in info: bt.append({"id": m[1], "nombre": m[2], "tipo": tipo})
    cable = []
    try:
        for d in json.loads(corre("lsblk", "-J", "-o", "NAME,LABEL,SIZE,HOTPLUG,MOUNTPOINT,TYPE") or "{}").get("blockdevices", []):
            for p in [d] + d.get("children", []):
                if p.get("hotplug") in (True, "1") and p.get("mountpoint", "") and os.access(p["mountpoint"], os.W_OK): cable.append({"id": p["mountpoint"], "nombre": p.get("label") or "Memoria USB", "sub": p.get("size", "")})
    except ValueError: pass
    mtp = "MTP" in corre("lsusb", "-v", espera=5) if shutil.which("lsusb") else False
    di(wifi=wifi, bt=bt, cable=cable, celular=mtp, ip=mi_ip(), bluetooth=os.path.isdir("/sys/class/bluetooth") and bool(os.listdir("/sys/class/bluetooth")))


def copia(destino, rutas):
    """Por cable: se copia con otro nombre y se cambia al final, para que nunca quede un archivo a medias con cara de completo."""
    if not os.path.ismount(destino): di(fase="error", texto="Esa memoria ya no está"); return 1
    for n, (nom, r) in enumerate(cola(rutas)):
        total = os.path.getsize(r); hecho = 0; antes = 0.0
        try:
            if shutil.disk_usage(destino).free < total: raise OSError("No hay espacio")
            carpeta = os.path.join(destino, os.path.dirname(nom)); os.makedirs(carpeta, exist_ok=True); fin = libre(carpeta, os.path.basename(nom))
            with open(r, "rb") as a, open(fin + ".onda", "wb") as b:
                while t := a.read(1 << 20):
                    b.write(t); hecho += len(t)
                    if time.monotonic() - antes > .2: antes = time.monotonic(); di(n=n, nombre=nom, hecho=hecho, total=total, fase="va")
                b.flush(); os.fsync(b.fileno())
            os.replace(fin + ".onda", fin); llego(fin); di(n=n, nombre=nom, hecho=total, total=total, fase="listo")
        except OSError as e: di(n=n, nombre=nom, hecho=hecho, total=total, fase="error", texto=e.strerror or str(e))
    return 0


def por_wifi(ident, rutas):
    mal = 0
    for n, (nom, r) in enumerate(cola(rutas)):
        total = os.path.getsize(r); di(n=n, nombre=nom, hecho=0, total=total, fase="va")
        c = subprocess.run(["kdeconnect-cli", "-d", ident, "--share", r], capture_output=True).returncode
        mal |= c; di(n=n, nombre=nom, hecho=0 if c else total, total=total, fase="error" if c else "listo", texto="No se pudo enviar" if c else "En camino")
    return mal


def por_bt(mac, rutas):
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SESSION); O = "org.bluez.obex"
    def pide(ruta, inter, met, args=None, espera=60000): return bus.call_sync(O, ruta, inter, met, args, None, Gio.DBusCallFlags.NONE, espera, None)
    try: sesion = pide("/org/bluez/obex", O + ".Client1", "CreateSession", GLib.Variant("(sa{sv})", (mac, {"Target": GLib.Variant("s", "opp")})))[0]
    except GLib.Error: di(fase="error", texto="No contestó. Prende su Bluetooth y acércalo"); return 1
    for n, (nom, r) in enumerate(cola(rutas)):
        total = os.path.getsize(r); di(n=n, nombre=nom, hecho=0, total=total, fase="va")
        try:
            t = pide(sesion, O + ".ObjectPush1", "SendFile", GLib.Variant("(s)", (r,)))[0]
            while True:
                time.sleep(.3); p = pide(t, "org.freedesktop.DBus.Properties", "GetAll", GLib.Variant("(s)", (O + ".Transfer1",)))[0]
                if p.get("Status") in ("complete", "error"): break
                di(n=n, nombre=nom, hecho=p.get("Transferred", 0), total=total, fase="va")
            bien = p["Status"] == "complete"
        except GLib.Error as e: bien = "UnknownObject" in str(e) or "UnknownMethod" in str(e)   # al terminar, bluez quita la transferencia
        di(n=n, nombre=nom, hecho=total if bien else 0, total=total, fase="listo" if bien else "error", texto="" if bien else "No lo aceptó")
    return 0


PAGINA = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Compartir</title><style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;font:17px/1.4 system-ui,sans-serif;color:#fff;background:linear-gradient(160deg,#3a2a6e,#b0506e 60%,#e08a66);background-attachment:fixed;padding:24px 16px}
main{max-width:520px;margin:auto}h1{font-size:28px;margin:8px 4px 18px}.t{background:#ffffff2b;border:1px solid #ffffff59;border-radius:22px;padding:6px 18px;margin-bottom:16px}
a.f{display:flex;gap:12px;padding:14px 0;color:#fff;text-decoration:none;border-top:1px solid #ffffff2e}a.f:first-child{border:0}.n{flex:1;min-width:0;overflow-wrap:anywhere;font-weight:600}.p{opacity:.85;white-space:nowrap}
label,button{display:block;width:100%;text-align:center;background:#e2503a;border:1px solid #ffffff80;color:#fff;font:600 17px system-ui;padding:15px;border-radius:18px;margin:12px 0}input{position:absolute;opacity:0;width:1px;height:1px}input:focus+label{outline:3px solid #fff}#e{min-height:1.4em;padding:0 0 8px}</style>
<main><h1>Compartir con __PC__</h1>__LISTA__<div class="t"><input id="s" type="file" multiple><label for="s">Enviar archivos a la PC</label><div id="e" role="status"></div></div></main>
<script>const s=document.getElementById('s'),e=document.getElementById('e');s.onchange=async()=>{for(const f of s.files){const ok=await new Promise(r=>{const x=new XMLHttpRequest();x.open('PUT',location.pathname.replace(/\\/$/,'')+'/subir/'+encodeURIComponent(f.name));x.upload.onprogress=p=>e.textContent=f.name+', '+Math.round(100*p.loaded/p.total)+' %';x.onload=()=>r(x.status==200?'':x.responseText||'No se pudo enviar');x.onerror=()=>r('Se cortó la conexión');x.send(f)});if(ok){e.textContent=ok;return}}e.textContent='Listo, ya está en la PC';s.value=''}</script></html>"""


def tam(b):
    for u in ("B", "KB", "MB", "GB"):
        if b < 1000 or u == "GB": return f"{b:.0f} {u}" if u in "BKB" else f"{b:.1f} {u}".replace(".", ",")
        b /= 1000


def llego(ruta):
    """Para la parte «Compartido» de Archivos. En una memoria sin estas marcas no pasa nada."""
    try: os.setxattr(ruta, "user.onda.llego", str(int(time.time())).encode())
    except OSError: pass
def sano(ruta):
    """Lo que llega se revisa antes de quedar en Descargas: con el motor en vivo si esta prendido, y si no con el completo, que tarda mas."""
    for orden in (["clamdscan", "--fdpass", "--no-summary"], ["clamscan", "--no-summary"]):
        try: r = subprocess.run([*orden, ruta], capture_output=True, timeout=300).returncode
        except (OSError, subprocess.TimeoutExpired): continue
        if r in (0, 1): return r == 0
    return None


def por_qr(rutas):
    ip = mi_ip()
    if not ip: di(fase="error", texto="Conéctate a un wifi primero"); return 1
    lista = expande(rutas); llave = secrets.token_urlsafe(9); uso = [time.monotonic()]; destino = bajadas(); cuenta = [len(lista)]

    class Puerta(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"; timeout = 60
        def log_message(self, *a): pass
        def cabeza(self, c, tipo, largo, **mas):
            self.send_response(c); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(largo))
            for k, v in {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store", **mas}.items(): self.send_header(k.replace("_", "-"), v)
            self.end_headers()
        def corto(self, c, t): b = t.encode(); self.close_connection = True; self.cabeza(c, "text/plain; charset=utf-8", len(b)); self.wfile.write(b)
        def partes(self):
            """Sin la llave del codigo QR no hay nada: ni una pista de que existe."""
            p = urllib.parse.urlsplit(self.path).path.strip("/").split("/", 2)
            if not secrets.compare_digest(p[0].encode(), llave.encode()): self.corto(404, "No hay nada aquí"); return None
            uso[0] = time.monotonic(); return p[1:]
        def do_GET(self):
            p = self.partes()
            if p is None: return
            if not p:
                f = "".join(f'<a class="f" href="/{llave}/baja/{i}" download><span class="n">{html.escape(n)}</span><span class="p">{tam(os.path.getsize(r))}</span></a>' for i, (n, r) in enumerate(lista) if os.path.exists(r))
                b = PAGINA.replace("__PC__", html.escape(socket.gethostname())).replace("__LISTA__", f'<div class="t">{f}</div>' if f else "").encode()
                self.cabeza(200, "text/html; charset=utf-8", len(b)); self.wfile.write(b); di(conectado=self.client_address[0]); return
            if p[0] != "baja" or len(p) < 2 or not p[1].isdigit() or int(p[1]) >= len(lista): self.corto(404, "No hay nada aquí"); return
            n = int(p[1]); nom, r = lista[n]
            try: a = open(r, "rb")
            except OSError: self.corto(410, "Ese archivo ya no está"); return
            with a:
                total = os.fstat(a.fileno()).st_size; m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")); ini, fin = 0, total - 1
                if m and int(m[1]) < total: ini, fin = int(m[1]), min(int(m[2]) if m[2] else total - 1, total - 1)
                elif m: self.cabeza(416, "text/plain", 0, Content_Range=f"bytes */{total}"); return
                mas = {"Accept_Ranges": "bytes", "Content_Disposition": "attachment; filename*=UTF-8''" + urllib.parse.quote(os.path.basename(nom))}
                if m: mas["Content_Range"] = f"bytes {ini}-{fin}/{total}"
                self.cabeza(206 if m else 200, "application/octet-stream", max(0, fin - ini + 1), **mas); a.seek(ini); hecho = ini; antes = 0.0
                try:
                    while hecho <= fin and (t := a.read(min(1 << 18, fin + 1 - hecho))):
                        self.wfile.write(t); hecho += len(t); uso[0] = time.monotonic()
                        if time.monotonic() - antes > .25: antes = time.monotonic(); di(n=n, nombre=nom, hecho=hecho, total=total, fase="va")
                    di(n=n, nombre=nom, hecho=hecho, total=total, fase="listo" if hecho >= total else "va")
                except OSError: di(n=n, nombre=nom, hecho=hecho, total=total, fase="error", texto="Se cortó"); self.close_connection = True
        def do_PUT(self):
            p = self.partes()
            if p is None: return
            largo = self.headers.get("Content-Length", "")
            if len(p) < 2 or p[0] != "subir" or not largo.isdigit(): self.corto(400, "Pedido raro"); return
            # Del nombre solo queda el nombre: sin carpetas, sin puntos al inicio, sin caracteres raros.
            nom = re.sub(r'[\x00-\x1f/\\<>:"|?*]', "_", os.path.basename(urllib.parse.unquote(p[1]).replace("\\", "/"))).lstrip(".")[:150] or "archivo"
            total, hecho, antes = int(largo), 0, 0.0
            if total > shutil.disk_usage(destino).free - (1 << 30): self.corto(507, "No hay espacio en la PC"); return
            with candado: n = cuenta[0]; cuenta[0] += 1
            tmp = os.path.join(destino, f".{secrets.token_hex(6)}.onda")
            try:
                with open(tmp, "xb") as b:
                    while hecho < total and (t := self.rfile.read(min(1 << 18, total - hecho))):
                        b.write(t); hecho += len(t); uso[0] = time.monotonic()
                        if time.monotonic() - antes > .25: antes = time.monotonic(); di(n=n, nombre=nom, hecho=hecho, total=total, fase="va", llega=True)
                if hecho < total: raise OSError("Se cortó")
                di(n=n, nombre=nom, hecho=total, total=total, fase="revisa", llega=True)
                bien = sano(tmp)
                if bien is False: os.unlink(tmp); di(n=n, nombre=nom, hecho=total, total=total, fase="error", llega=True, texto="Tenía un virus. No se guardó"); self.corto(422, "La PC no lo aceptó: tiene un virus"); return
                with candado: fin = libre(destino, nom); os.link(tmp, fin); os.unlink(tmp); llego(fin)
                di(n=n, nombre=os.path.basename(fin), hecho=total, total=total, fase="listo", llega=True, ruta=fin, texto="" if bien else "Recibido, pero no se pudo revisar"); self.corto(200, "listo")
            except OSError as e:
                if os.path.exists(tmp): os.unlink(tmp)
                self.close_connection = True; di(n=n, nombre=nom, hecho=hecho, total=total, fase="error", llega=True, texto=e.strerror or str(e))

    class Casa(http.server.ThreadingHTTPServer): daemon_threads = True; allow_reuse_address = True
    try: s = Casa((ip, PUERTO), Puerta)
    except OSError: di(fase="error", texto="Ya hay otro enlace abierto"); return 1
    import segno
    enlace = f"http://{ip}:{PUERTO}/{llave}"; q = segno.make(enlace, micro=False, error="m")
    di(enlace=enlace, qr=["".join("1" if c else "0" for c in f) for f in q.matrix], destino=destino, archivos=[{"nombre": n, "total": os.path.getsize(r)} for n, r in lista])
    threading.Thread(target=s.serve_forever, daemon=True).start()
    while time.monotonic() - uso[0] < QUIETO: time.sleep(2)
    s.shutdown(); di(fase="apagado"); return 0


def main(a):
    # Si la ventana se cierra de golpe, el enlace tambien.
    ctypes.CDLL(None).prctl(1, signal.SIGTERM)
    if a == ["equipos"]: equipos(); return 0
    if a and a[0] == "qr": return por_qr(a[1:])
    if len(a) >= 3 and a[0] in ("wifi", "bt", "cable"): return {"wifi": por_wifi, "bt": por_bt, "cable": copia}[a[0]](a[1], a[2:])
    return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
