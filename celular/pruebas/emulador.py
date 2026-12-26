#!/usr/bin/env python3
"""Prueba la app en un Android de verdad (emulador): se instala encima de la anterior, se recorre, y se conecta a una PC.

emulador.py VIEJA.apk NUEVA.apk SALIDA
La pantalla de la PC es la misma pagina que manda Onda (ventanal.html) con una foto fija; pasar archivos corre con el compartir.py de Onda, sin cambios.
"""
import http.server, json, os, re, socket, subprocess, sys, threading, time, xml.etree.ElementTree as X
VIEJA, NUEVA, S = sys.argv[1:]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); L = f"{R}/pc/config/includes.chroot_after_packages/usr/lib/onda"; P = "org.frecuencia.onda"
os.makedirs(S, exist_ok=True); malos = []; n = [0]; LLAVE = "Prueba_de-Onda-1234567"; pedidos = []; vistas = [0]
def adb(*o, t=60, b=False): r = subprocess.run(["adb", *o], capture_output=True, timeout=t); return r.stdout if b else r.stdout.decode(errors="replace")
def sh(c, t=60): return adb("shell", c, t=t)
def va(que, si): print("BIEN " if si else "MAL  ", que, flush=True); si or malos.append(que)
def foto(q):
    n[0] += 1
    with open(f"{S}/{n[0]:02}-{q}.png", "wb") as f: f.write(adb("exec-out", "screencap", "-p", b=True))
def nodos():
    for _ in range(4):
        sh("uiautomator dump /sdcard/x.xml"); t = adb("exec-out", "cat", "/sdcard/x.xml")
        try: return list(X.fromstring(t[t.index("<?xml"):]).iter("node"))
        except (ValueError, X.ParseError): time.sleep(1.5)
    return []
def centro(x): a, b, c, d = map(int, re.findall(r"-?\d+", x.get("bounds"))); return (a + c) // 2, (b + d) // 2
def busca(t):
    l = nodos(); a = [x for x in l if t in (x.get("text"), x.get("content-desc"))] or [x for x in l if t.lower() in (x.get("text") + x.get("content-desc")).lower()]; return a[0] if a else None
def teclado(): m = re.search(r"mInputShown=(\w+)", sh("dumpsys input_method")); return bool(m) and m[1] == "true"
def a_la_vista(t):
    """Que no quede debajo del teclado."""
    x = busca(t)
    if x is None: return False
    m = re.search(r"ime.*?frame=\[\d+,(\d+)\]", sh("dumpsys window InsetsState 2>/dev/null; dumpsys window | grep -iE 'type=ime.*frame'")); tope = int(m[1]) if m else 10 ** 6; y = centro(x)[1]; print("   ", t, "en", y, "| teclado desde", tope); return y < tope
def toca(t, espera=1.6):
    x = next((y for y in (busca(t) if i == 0 else (time.sleep(1.5), busca(t))[1] for i in range(4)) if y is not None), None)   # una pagina tarda en decir que botones tiene
    if x is None: print("   no esta:", t, "|", [y.get("text") or y.get("content-desc") for y in nodos() if y.get("text") or y.get("content-desc")][:40], flush=True); va(f"encuentra «{t}»", False); return False
    sh("input tap %d %d" % centro(x)); time.sleep(espera); return True
def escribe(t, espera=True):
    """El emulador va lento y pierde letras si van todas juntas: van de a poco y se comprueba lo que quedó."""
    for intento in range(4 if espera else 1):
        for i in range(0, len(t), 8): sh("input text '" + t[i:i + 8].replace(" ", "%s") + "'"); time.sleep(.35)
        if not espera: return time.sleep(.8)
        for _ in range(6):
            if any(t in x.get("text") for x in nodos()): return
            time.sleep(.6)
        print("    quedó mal escrito:", [x.get("text") for x in nodos() if x.get("class", "").endswith("EditText")], flush=True); sh("input keycombination 113 29; input keyevent 67"); time.sleep(.8)
def viva(): return bool(sh(f"pidof {P}").strip())
def ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("192.0.2.1", 9)); return s.getsockname()[0]


class Pc(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def manda(self, c, b, t): self.send_response(c); self.send_header("Content-Type", t); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        q = self.path.split("?")[0]
        if not q.startswith(f"/{LLAVE}/"): return self.manda(404, b"", "text/plain")
        if q.endswith("/v"):
            self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=onda"); self.end_headers(); vistas[0] += 1
            try:
                while True: self.wfile.write(b"--onda\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(FOTO) + FOTO + b"\r\n"); self.wfile.flush(); time.sleep(.2)
            except OSError: vistas[0] -= 1; return
        self.manda(200, open(f"{L}/ventanal.html", encoding="utf-8").read().replace("NOMBRE", "onda").encode(), "text/html; charset=utf-8")
    def do_POST(self): pedidos.extend(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); self.manda(200, b"", "text/plain")
FOTO = open(f"{R}/web/escritorio.jpg", "rb").read(); s = http.server.ThreadingHTTPServer(("0.0.0.0", 47801), Pc); s.daemon_threads = True; threading.Thread(target=s.serve_forever, daemon=True).start()

print("Android", sh("getprop ro.build.version.release").strip(), "| API", sh("getprop ro.build.version.sdk").strip(), "| pantalla", sh("wm size").strip(), sh("wm density").strip())
sh("settings put secure immersive_mode_confirmations confirmed; settings put global hide_error_dialogs 1; settings put global window_animation_scale 1; svc power stayon true; input keyevent 82"); adb("logcat", "-c")
va("se instala la 0.2", "Success" in adb("install", VIEJA, t=240)); sh(f"am start -n {P}/.Principal"); time.sleep(9); foto("la-vieja"); [toca(t, 2) for t in ("Got it", "Entendido") if busca(t) is not None]; sh(f"am force-stop {P}")
va("la nueva se instala encima, sin borrar nada", "Success" in adb("install", "-r", NUEVA, t=240)); va("queda en la 0.21", "versionName=0.21" in sh(f"dumpsys package {P} | grep versionName")); sh(f"pm grant {P} android.permission.POST_NOTIFICATIONS")
sh(f"am start -n {P}/.Principal"); time.sleep(12); foto("escritorio"); va("abre", viva() and busca("Cajón de aplicaciones") is not None)
toca("Cajón de aplicaciones", 3); foto("cajon"); toca("Buscar apps"); escribe("calen"); time.sleep(1.5); foto("busca"); va("lo encontrado se ve con el teclado abierto", teclado() and a_la_vista("Calendar"))
toca("Calendar", 5); va("y se abre con un toque", "calendar" in sh("dumpsys activity activities | grep -m1 topResumedActivity").lower()); foto("abierta"); sh(f"am start -n {P}/.Principal"); time.sleep(3); sh("input keyevent 4" if busca("Buscar apps") is not None else "true"); time.sleep(1.5)
toca("Agregar algo", 2.5); foto("pendiente"); va("se ve donde se escribe el pendiente", a_la_vista("Agregar algo")); escribe("comprar pan"); sh("input keyevent 66"); time.sleep(2); va("lo anota", busca("comprar pan") is not None); sh("input keyevent 111"); time.sleep(1)
toca("Centro de control", 2.5); foto("control"); va("el centro de control se ve entero", busca("Salir") is not None); sh("input keyevent 4"); time.sleep(1.5)

def con_la_pc():
    # ---- ver y manejar la PC
    toca("Mi PC", 3); foto("mi-pc"); toca("O pega aquí el enlace", 3); foto("pegar"); va("se ve donde se pega el enlace", a_la_vista("O pega aquí el enlace")); escribe("https://google.com/"); sh("input keyevent 66"); time.sleep(1.5); foto("rechaza"); va("no abre un enlace de internet", busca("Ese código no es de una PC") is not None); va("y el teclado se guarda", not teclado())
    toca("O pega aquí el enlace"); escribe(f"http://{ip()}:47801/{LLAVE}/"); sh("input keyevent 66"); time.sleep(9); foto("la-pc"); va("muestra la pantalla de la PC", vistas[0] == 1)
    a, b = sorted(map(int, re.findall(r"\d+", sh("wm size").split("\n")[0])))   # apaisado: b de ancho
    pedidos.clear(); sh(f"input tap {b // 2} {a // 2}"); time.sleep(1.5); c = [x for x in pedidos if x["q"] == "clic"]; print("   ", c); va("un toque es un clic en el centro", bool(c) and abs(c[0]["x"] - .5) < .03 and abs(c[0]["y"] - .5) < .05)
    pedidos.clear(); sh(f"input swipe {b // 2} {a // 2} {b // 2} {a // 2} 900"); time.sleep(1.5); va("mantener es clic derecho", any(x["q"] == "clic" and x.get("b") == "der" for x in pedidos))
    pedidos.clear(); toca("Menú de inicio"); va("el boton de inicio", any(x.get("k") == "Super" for x in pedidos))
    pedidos.clear(); toca("Teclado", 3); foto("teclado"); escribe("hola", False); sh("input keyevent 66"); time.sleep(1.5); print("   ", pedidos[:12]); va("escribe en la PC", "".join(x.get("t", "") for x in pedidos if x["q"] == "texto").replace(" ", "") == "hola" or "".join(x.get("k", "") for x in pedidos if x["q"] == "tecla").lower().startswith("hola"))
    sh("input keyevent 4"); time.sleep(1.5); busca("Volver a Onda") is not None and va("volver cierra primero el teclado", True)
    sh("input keyevent 3"); time.sleep(4); va("al salir de Onda deja de mirar", vistas[0] == 0); sh(f"am start -n {P}/.Principal"); time.sleep(6); foto("de-vuelta"); va("al volver sigue mirando", vistas[0] == 1)
    toca("Volver a Onda", 3); time.sleep(2); foto("cerrada"); va("se cierra", vistas[0] == 0 and busca("Leer el código de la PC") is not None)
    toca("O pega aquí el enlace"); escribe(f"http://{ip()}:47801/{'x' * 20}/"); sh("input keyevent 66"); time.sleep(5); foto("codigo-vencido"); va("explica que el codigo ya no sirve", busca("Ese código ya no sirve") is not None); toca("Volver", 3)

    # ---- pasar archivos, con el programa de verdad
    os.makedirs("/tmp/pc", exist_ok=True); open("/tmp/pc/Canción de mañana.txt", "w").write("desde la PC\n" * 2000); os.makedirs("/tmp/casa/Descargas", exist_ok=True)
    os.makedirs("/tmp/casa/.config", exist_ok=True); open("/tmp/casa/.config/user-dirs.dirs", "w").write('XDG_DOWNLOAD_DIR="$HOME/Descargas"\n')
    destino = "/tmp/casa/Descargas"; q = subprocess.Popen([sys.executable, f"{L}/compartir.py", "qr", "/tmp/pc/Canción de mañana.txt"], stdout=subprocess.PIPE, text=True, env={**os.environ, "HOME": "/tmp/casa", "PYTHONPATH": os.path.dirname(os.path.dirname(__import__("segno").__file__))}); enlace = ""
    for _ in range(20):
        d = json.loads(q.stdout.readline() or "{}")
        if d.get("enlace"): enlace = d["enlace"]; print("   destino", d.get("destino")); destino = d["destino"]; break
    toca("O pega aquí el enlace"); escribe(enlace); sh("input keyevent 66"); time.sleep(6); foto("archivos"); va("abre la pagina de archivos", busca("Enviar archivos a la PC") is not None)
    toca("Canción de mañana", 7); foto("bajando"); l = sh("ls -la /sdcard/Download"); print("   ", l.strip()); va("el archivo queda en Descargas con su nombre", "Canción de mañana.txt" in l)
    sh("echo desde el celular > /sdcard/Download/del-celular.txt; am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Download/del-celular.txt >/dev/null; content call --uri content://media --method scan_volume --arg external_primary >/dev/null 2>&1"); time.sleep(2)
    toca("Enviar archivos a la PC", 5); foto("elegir"); x = busca("del-celular.txt")
    if x is None: toca("Mostrar raíces", 2) if busca("Mostrar raíces") is not None else toca("Show roots", 2); foto("elegir-raices"); (busca("Descargas") is not None and toca("Descargas", 3)) or toca("Downloads", 3)
    toca("del-celular.txt", 3)
    for t in ("Abrir", "Seleccionar", "Open", "Select", "OPEN", "SELECT"):
        if busca(t) is not None and "del-celular" in "".join(y.get("text") for y in nodos()): toca(t, 3); break
    time.sleep(5); foto("enviado"); r = [f for f in os.listdir(destino) if "celular" in f]; print("   en la PC:", r); va("el archivo del celular llega a la PC", bool(r) and open(f"{destino}/{r[0]}").read().strip() == "desde el celular"); q.terminate()
    sh("input keyevent 4"); time.sleep(3); va("atras vuelve a Onda", busca("Leer el código de la PC") is not None)
    toca("Leer el código de la PC", 5); foto("lector"); va("el lector no la tumba", viva()); sh("input keyevent 4"); time.sleep(3)
if os.environ.get("PARTE") != "voz": con_la_pc()

# ---- Ajustes, Esparki y salir
sh(f"am start -n {P}/.Principal"); time.sleep(3); toca("Ajustes", 3); foto("ajustes"); toca("Acerca de", 2.5); foto("acerca"); va("dice la version", busca("Onda 0.21") is not None)
def hay(*q):
    l = [y.get("text") + "|" + y.get("content-desc") for y in nodos()]; return [x for x in q if any(x.lower() in y.lower() for y in l)]
def la_isla(): toca(next((y.get("text") for y in nodos() if re.match(r"\w{3} \d+ \w{3}$", y.get("text"))), "la isla"), 2.5)   # «Sáb 26 dic»; el reloj dice «Sábado 26»
toca("Cerrar", 2); la_isla(); foto("isla"); va("la isla abre a Esparki", busca("Dime qué necesitas") is not None)
toca("Escríbeme: abre YouTube", 2); escribe("que hora es"); sh("input keyevent 66"); time.sleep(1.2); foto("contesta"); va("Esparki contesta", bool(hay("Son las"))); time.sleep(9); va("y la isla vuelve a su sitio", not hay("Son las"))
la_isla(); toca("Hablar con Esparki", 3); foto("microfono"); va("Android pregunta por el micrófono", bool(hay("record audio", "grabar audio", "While using", "Mientras")))
for t in ("While using the app", "Mientras se usa la app", "Mientras la app está en uso"):
    if busca(t) is not None: toca(t, 2); break
v = []
for i in range(5): foto("oye"); v += hay("Te escucho", "Entendiendo", "No te oí", "Sin internet no te entiendo", "No encontré el dictado", "Toca la isla para cancelar", "Google", "Speech"); time.sleep(1.5)
print("    al hablarle:", sorted(set(v)), "| servicio de voz:", sh("settings get secure voice_recognition_service").strip(), sh("cmd package query-services -a android.speech.RecognitionService --brief | tail -3").split()); va("la isla oye, o dice por qué no puede", bool(v)); va("sigue viva", viva())
e = adb("logcat", "-d", "-b", "crash", t=60); open(f"{S}/fallas.txt", "w").write(e); print(e[-3000:]); va("ninguna caida", P not in e); open(f"{S}/todo.txt", "w").write(adb("logcat", "-d", t=60)[-400000:])
print("memoria:", re.sub(r" +", " ", sh(f"dumpsys meminfo {P} | grep -E 'TOTAL PSS|TOTAL:'").strip())); print("MALOS:", malos); sys.exit(bool(malos))
