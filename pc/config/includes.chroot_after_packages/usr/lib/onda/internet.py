#!/usr/bin/python3
"""Motor de Internet. Cuenta lo que hace en renglones JSON.

internet.py vivo                  trafico y wifi de ahora, un renglon por segundo
internet.py mide                  velocidad real contra los servidores de Cloudflare (gasta datos: solo cuando se pide)
internet.py gasto                 datos del mes, segun vnstat
internet.py avisa                 lo llama el reloj cada hora: avisa una vez al mes si se paso del tope
internet.py zona si|no            prende o apaga el wifi que reparte esta PC
internet.py qr mia|zona           el wifi en un codigo QR
internet.py arregla               prueba en orden que falla, y lo que puede lo arregla
"""
import ctypes, json, os, re, secrets, shutil, signal, socket, subprocess, sys, threading, time, urllib.request
SITIO = "https://speed.cloudflare.com"
AGENTE = {"User-Agent": "Onda/0.7"}
CONF = os.path.expanduser("~/.config/onda-internet.json")
candado = threading.Lock()


def di(**k):
    with candado: print(json.dumps(k, ensure_ascii=False), flush=True)


def corre(*a, espera=15):
    try: r = subprocess.run(a, capture_output=True, text=True, timeout=espera, env={**os.environ, "LC_ALL": "C.UTF-8"}); return r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired): return 1, "", ""


def campos(renglon):
    """nmcli -t separa con «:» y escapa los que son parte del nombre."""
    return [re.sub(r"\\(.)", r"\1", x) for x in re.split(r"(?<!\\):", renglon)]


def salida():
    """La interfaz por la que se sale a internet."""
    for l in open("/proc/net/route").read().splitlines()[1:]:
        c = l.split()
        if c[1] == "00000000" and int(c[3], 16) & 2: return c[0]
    return ""


def cuenta(i):
    try: return tuple(int(open(f"/sys/class/net/{i}/statistics/{x}_bytes").read()) for x in ("rx", "tx"))
    except OSError: return None


def conf(**nuevo):
    try: c = json.load(open(CONF))
    except (OSError, ValueError): c = {}
    if nuevo:
        c.update(nuevo); os.makedirs(os.path.dirname(CONF), exist_ok=True)
        with open(os.open(CONF + ".n", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(c, f)
        os.replace(CONF + ".n", CONF)
    return c


def mi_wifi():
    for l in corre("nmcli", "-t", "-f", "ACTIVE,SSID,SIGNAL,FREQ,CHAN,SECURITY", "dev", "wifi", "list", "--rescan", "no")[1].splitlines():
        c = campos(l)
        if len(c) >= 6 and c[0] == "yes":
            f = int(re.sub(r"\D", "", c[3]) or 0)
            return {"nombre": c[1], "senal": int(c[2] or 0), "red": f"{'6' if f >= 5925 else '5' if f > 4900 else '2,4'} GHz, canal {c[4]}", "segura": bool(c[5]) and c[5] != "--"}
    return None


def zona_estado():
    act = [campos(l) for l in corre("nmcli", "-t", "-f", "NAME,DEVICE", "con", "show", "--active")[1].splitlines()]
    d = next((x[1] for x in act if x[0] == "Zona Onda"), "")
    n = 0
    if d: n = sum(1 for l in corre("ip", "-4", "neigh", "show", "dev", d)[1].splitlines() if re.search(r"REACHABLE|DELAY|STALE|PROBE", l))
    c = conf(); return {"puesta": bool(d), "equipos": n, "nombre": c.get("zona", ""), "clave": c.get("clave", ""), "puede": any(campos(l)[1:2] == ["wifi"] for l in corre("nmcli", "-t", "-f", "DEVICE,TYPE", "dev")[1].splitlines())}


def vivo():
    i = ""; antes = None; t0 = time.monotonic(); vuelta = 0
    while True:
        if vuelta % 5 == 0:
            j = salida()
            if j != i: i, antes = j, None
            di(interfaz=i, wifi=mi_wifi() if os.path.isdir(f"/sys/class/net/{i}/wireless") else None, cable=bool(i) and not os.path.isdir(f"/sys/class/net/{i}/wireless"), zona=zona_estado())
        a, t = cuenta(i) if i else None, time.monotonic()
        if a and antes: s = max(.2, t - t0); di(baja=max(0, a[0] - antes[0]) * 8 / s / 1e6, sube=max(0, a[1] - antes[1]) * 8 / s / 1e6)
        elif not i: di(baja=0, sube=0)
        antes, t0 = a, t; vuelta += 1; time.sleep(1)


def mide():
    def pide(ruta, datos=None, espera=20): return urllib.request.urlopen(urllib.request.Request(SITIO + ruta, data=datos, headers={**AGENTE, "Content-Type": "application/octet-stream"}), timeout=espera)
    try:
        v = []
        import http.client, urllib.parse
        for _ in range(6):
            t = time.monotonic(); s = socket.create_connection(("speed.cloudflare.com", 443), 5) if not os.environ.get("HTTPS_PROXY") else None
            if s: s.close()
            else: pide("/cdn-cgi/trace").read()
            v.append((time.monotonic() - t) * 1000)
        resp = round(sorted(v)[len(v) // 2]); di(respuesta=resp)
    except OSError: di(error="No hay internet"); return 1

    def carrera(hacer, clave, segundos=7, hilos=4):
        """Varias descargas a la vez durante unos segundos. El primer segundo no cuenta: la conexion todavia acelera."""
        total = [0]; fin = time.monotonic() + segundos; ini = time.monotonic(); marca = [None]
        def corredor():
            while time.monotonic() < fin:
                try: hacer(lambda n: total.__setitem__(0, total[0] + n), fin)
                except OSError: time.sleep(.3)
        h = [threading.Thread(target=corredor, daemon=True) for _ in range(hilos)]; [x.start() for x in h]; r = 0
        while time.monotonic() < fin:
            time.sleep(.25); a = time.monotonic()
            if marca[0] is None and a - ini > 1: marca[0] = (a, total[0])
            if marca[0] and a - marca[0][0] > .4: r = (total[0] - marca[0][1]) * 8 / (a - marca[0][0]) / 1e6; di(**{clave: round(r, 1)})
        return r
    def baja(suma, fin):
        with pide("/__down?bytes=25000000") as r:
            while time.monotonic() < fin and (t := r.read(65536)): suma(len(t))
    trozo = os.urandom(1 << 20)
    def sube(suma, fin): pide("/__up", trozo).read(); suma(len(trozo))
    b = carrera(baja, "bajada"); s = carrera(sube, "subida"); di(listo=True, bajada=round(b, 1), subida=round(s, 1), hora=time.time()); conf(ultima={"respuesta": resp, "bajada": round(b, 1), "subida": round(s, 1), "hora": time.time()})
    return 0


def mes():
    c, t, _ = corre("vnstat", "--json", "m", "1")
    try:
        hoy = time.localtime(); n = 0
        for i in json.loads(t)["interfaces"]:
            if re.match(r"lo|docker|veth|br-|virbr|tun|wg", i["name"]): continue
            for m in i["traffic"].get("month", []):
                if (m["date"]["year"], m["date"]["month"]) == (hoy.tm_year, hoy.tm_mon): n += m["rx"] + m["tx"]
        return n
    except (ValueError, KeyError, TypeError): return None


def avisa():
    c, n = conf(), mes(); hoy = time.strftime("%Y-%m")
    if n is None or not c.get("tope") or n < c["tope"] * 1e9 or c.get("avisado") == hoy: return 0
    corre("gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": "red", "titulo": f"Llegaste a {c['tope']} GB este mes", "texto": "Mira el gasto en Internet"}))
    conf(avisado=hoy); return 0


def zona(si):
    if not si: corre("nmcli", "con", "down", "Zona Onda"); di(listo=True); return 0
    d = next((c[0] for c in map(campos, corre("nmcli", "-t", "-f", "DEVICE,TYPE", "dev")[1].splitlines()) if c[1:2] == ["wifi"]), "")
    if not d: di(error="Esta PC no tiene wifi"); return 1
    c = conf()
    if len(c.get("clave", "")) < 8: c = conf(clave="".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(10)))
    if not c.get("zona"): c = conf(zona=f"Onda de {(os.environ.get('USER') or 'casa').capitalize()}"[:32])
    if salida() == d: di(aviso="Tu PC usa ese mismo wifi para conectarse, así que se va a soltar. Para repartir internet, conéctala por cable")
    corre("nmcli", "con", "delete", "Zona Onda")
    r = corre("nmcli", "dev", "wifi", "hotspot", "ifname", d, "con-name", "Zona Onda", "ssid", c["zona"], "password", c["clave"], espera=40)
    if r[0]: di(error="No se pudo prender la zona wifi"); return 1
    corre("nmcli", "con", "modify", "Zona Onda", "connection.autoconnect", "no"); di(listo=True); return 0


def qr(cual):
    if cual == "zona": c = conf(); n, k = c.get("zona", ""), c.get("clave", "")
    else:
        w = mi_wifi(); n = w["nombre"] if w else ""; k = ""
        for l in corre("nmcli", "-t", "-f", "NAME,TYPE", "con", "show", "--active")[1].splitlines():
            c = campos(l)
            if c[1:2] == ["802-11-wireless"] and corre("nmcli", "-g", "802-11-wireless.ssid", "con", "show", c[0])[1].strip() == n: k = corre("nmcli", "-s", "-g", "802-11-wireless-security.psk", "con", "show", c[0])[1].strip()
    if not n: di(error="No estás en un wifi"); return 1
    import segno
    e = lambda t: re.sub(r'([\\;,:"])', r"\\\1", t); q = segno.make(f"WIFI:T:{'WPA' if k else 'nopass'};S:{e(n)};{'P:' + e(k) + ';' if k else ''};", micro=False)
    di(nombre=n, qr=["".join("1" if x else "0" for x in f) for f in q.matrix]); return 0


def arregla():
    def prueba(h, p, t=4):
        try: socket.create_connection((h, p), t).close(); return True
        except OSError: return False
    def nombres():
        try: socket.getaddrinfo("debian.org", 443); return True
        except OSError: return False
    def paso(t, bien): di(paso=t, bien=bien); return bien
    if corre("nmcli", "radio", "wifi")[1].strip() == "disabled" and not salida(): corre("nmcli", "radio", "wifi", "on"); time.sleep(6)
    if not paso("Conectada a una red", bool(salida())):
        corre("nmcli", "networking", "off"); time.sleep(1); corre("nmcli", "networking", "on"); time.sleep(8)
        if not paso("Conexión reiniciada", bool(salida())): di(fin="Elige tu wifi otra vez o revisa el cable"); return 1
    sale, nom = prueba("1.1.1.1", 443) or prueba("9.9.9.9", 443), nombres()
    paso("El módem da internet", sale); paso("Encuentra las páginas", nom)
    if sale and nom: di(fin="Tu conexión está bien"); return 0
    corre("resolvectl", "flush-caches"); corre("nmcli", "networking", "off"); time.sleep(1); corre("nmcli", "networking", "on"); time.sleep(8)
    ok = nombres() and (prueba("1.1.1.1", 443) or prueba("9.9.9.9", 443)); paso("Conexión reiniciada", ok)
    di(fin="Arreglado, ya tienes internet" if ok else "El problema parece del módem: apágalo 30 segundos y préndelo"); return 0 if ok else 1


def main(a):
    ctypes.CDLL(None).prctl(1, signal.SIGTERM)
    if a == ["vivo"]: vivo()
    if a == ["mide"]: return mide()
    if a == ["gasto"]: c = conf(); di(mes=mes(), tope=c.get("tope", 0), ultima=c.get("ultima")); return 0
    if a == ["avisa"]: return avisa()
    if len(a) == 2 and a[0] == "tope" and a[1].isdigit(): conf(tope=int(a[1]), avisado=""); return 0
    if len(a) == 2 and a[0] == "zona" and a[1] in ("si", "no"): return zona(a[1] == "si")
    if len(a) == 3 and a[0] == "llama" and 1 <= len(a[1].encode()) <= 32 and 8 <= len(a[2]) <= 63 and a[2].isascii(): conf(zona=a[1], clave=a[2]); return 0
    if len(a) == 2 and a[0] == "qr" and a[1] in ("mia", "zona"): return qr(a[1])
    if a == ["arregla"]: return arregla()
    return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
