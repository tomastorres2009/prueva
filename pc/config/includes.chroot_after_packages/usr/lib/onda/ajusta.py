#!/usr/bin/python3 -I
"""Lo que Ajustes lee y cambia en la sesion de la persona y que no cabe en una sola clave. Todo contesta en JSON, con el estado de despues.

ajusta.py programas | programa GRUPO APP.desktop          con que se abre cada cosa
ajusta.py inicio | inicio si|no APP.desktop               lo que abre al encender
ajusta.py avisos | avisos APP CLAVE si|no                 que apps pueden avisar
ajusta.py atajos | atajos pon PARTE ACCION TECLAS | atajos abre APP.desktop TECLAS | atajos fabrica PARTE ACCION
ajusta.py red | red dns auto|IP,IP | red ip auto|IP/MASCARA PUERTA | red olvida UUID | red oculta NOMBRE (clave por la entrada)
ajusta.py vpn | vpn trae ARCHIVO | vpn si|no|quita UUID
ajusta.py proxy | proxy no|auto DIRECCION|mano SERVIDOR PUERTO
ajusta.py impresoras | impresoras busca | impresoras pon DIRECCION NOMBRE | impresoras quita NOMBRE | impresoras prueba NOMBRE
ajusta.py pantallas | pantallas solo|duplica|amplia|otra|NOMBRE izquierda|derecha|arriba
"""
import json, os, re, subprocess, sys
CONF = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")


class Mal(Exception): pass
def corre(*o, entra=None, espera=40):
    try: r = subprocess.run(o, input=entra, stdin=None if entra is not None else subprocess.DEVNULL, capture_output=True, text=True, timeout=espera, env={**os.environ, "LC_ALL": "C.UTF-8", "PATH": "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"})
    except FileNotFoundError: return 127, "", ""
    except subprocess.TimeoutExpired: raise Mal("Tardó demasiado en contestar")
    return r.returncode, r.stdout.strip(), r.stderr.strip()
def sale(*o, **k): return corre(*o, **k)[1]
def lee(archivo, grupos, clave, d=""): return sale("kreadconfig6", "--file", archivo, *sum((["--group", g] for g in grupos), []), "--key", clave, "--default", d)
def pon(archivo, grupos, clave, v):
    b = ["--type", "bool"] if isinstance(v, bool) else []
    corre("kwriteconfig6", "--notify", "--file", archivo, *sum((["--group", g] for g in grupos), []), *b, "--key", clave, *(["--delete"] if v is None else [str(v).lower() if b else str(v)]))


# --- programas
GRUPOS = {
    "web": ("Páginas web", "x-scheme-handler/https", ("x-scheme-handler/http", "x-scheme-handler/https", "text/html", "application/xhtml+xml")),
    "correo": ("Correo", "x-scheme-handler/mailto", ("x-scheme-handler/mailto",)),
    "fotos": ("Fotos", "image/jpeg", ("image/",)), "video": ("Videos", "video/mp4", ("video/",)), "musica": ("Música", "audio/mpeg", ("audio/",)),
    "pdf": ("Documentos PDF", "application/pdf", ("application/pdf",)), "texto": ("Notas y texto", "text/plain", ("text/plain", "text/markdown", "text/x-log")),
    "word": ("Documentos de Word", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword", "application/vnd.oasis.opendocument.text")),
    "comprimidos": ("Comprimidos", "application/zip", ("application/zip", "application/x-7z-compressed", "application/vnd.rar", "application/x-tar", "application/x-compressed-tar")),
    "carpetas": ("Carpetas", "inode/directory", ("inode/directory",)),
}
def gio():
    from gi.repository import Gio; return Gio
def icono(a): i = a.get_icon(); return i.to_string() if i else ""
def programas():
    G = gio(); l = []; todas = [(a, set(a.get_supported_types() or [])) for a in G.AppInfo.get_all() if a.get_id()]      # de cada app, no del indice: el indice no sabe de las recien puestas
    for k, (dice, tipo, _) in GRUPOS.items():
        d = G.AppInfo.get_default_for_type(tipo, False); v = {}
        for a in ([d] if d else []) + [a for a, sabe in todas if tipo in sabe]:
            if a.should_show() or d and a.get_id() == d.get_id(): v.setdefault(a.get_id(), a.get_name())
        l.append({"id": k, "dice": dice, "es": d.get_id() if d else "", "opciones": [{"id": i, "dice": n} for i, n in v.items()]})
    return {"l": l}
def programa(g, app):
    G = gio()
    if g not in GRUPOS: raise Mal("No conozco eso")
    a = next((x for x in G.AppInfo.get_all() if x.get_id() == app), None)
    if not a: raise Mal("Esa app ya no está")
    sabe = set(a.get_supported_types() or []); _, tipo, tipos = GRUPOS[g]
    for t in tipos:
        for x in (sorted(s for s in sabe if s.startswith(t)) if t.endswith("/") else [t] if t in sabe or t == tipo else []): a.set_as_default_for_type(x)
    if g == "web": pon("kdeglobals", ["General"], "BrowserApplication", app)
    corre("kbuildsycoca6"); r = programas()
    if next(x for x in r["l"] if x["id"] == g)["es"] != app: raise Mal("No se pudo cambiar")
    return r


# --- lo que abre al encender
def inicio():
    G = gio(); base = os.path.join(CONF, "autostart"); v = {}
    for d, mio in ((("/etc/xdg/autostart"), False), (base, True)):
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not n.endswith(".desktop"): continue
            try: a = G.DesktopAppInfo.new_from_filename(os.path.join(d, n))
            except TypeError: a = None
            with open(os.path.join(d, n), errors="replace") as f: t = f.read()
            apagada = bool(re.search(r"(?mi)^(Hidden=true|X-GNOME-Autostart-enabled=false)", t))
            if mio and n in v and apagada: v[n]["si"] = False; continue
            if not a and not apagada or not mio and (re.search(r"(?mi)^(NoDisplay=true|NotShowIn=.*KDE|X-KDE-autostart-phase|X-systemd-skip=true)", t) or n.startswith(("org.kde.", "onda-", "gnome-", "at-spi", "pulseaudio", "xdg-", "kaccess", "gmenu", "baloo", "print-applet", "kup", "nvidia", "xapp", "snap-", "user-dirs", "polkit"))): continue
            if a: v[n] = {"id": n, "dice": a.get_name(), "icono": icono(a), "si": not apagada, "mia": mio}
    puestas = {x["dice"] for x in v.values()}
    otras = sorted(({"id": a.get_id(), "dice": a.get_name()} for a in G.AppInfo.get_all() if a.should_show() and a.get_name() not in puestas and a.get_id()), key=lambda x: x["dice"].lower())
    return {"l": sorted(v.values(), key=lambda x: x["dice"].lower()), "otras": otras}
def pon_inicio(si, app):
    if not re.fullmatch(r"[\w.@+ -]+\.desktop", app): raise Mal("Esa app no")
    G = gio(); d = os.path.join(CONF, "autostart"); r = os.path.join(d, app); os.makedirs(d, exist_ok=True); sistema = os.path.exists("/etc/xdg/autostart/" + app)
    if si:
        if os.path.lexists(r): os.unlink(r)
        if not sistema:
            a = G.DesktopAppInfo.new(app)
            if not a: raise Mal("Esa app ya no está")
            with open(a.get_filename(), errors="replace") as f: t = f.read()
            with open(r, "w") as f: f.write(t)
    elif sistema:
        with open(r, "w") as f: f.write("[Desktop Entry]\nType=Application\nName=" + app[:-8] + "\nHidden=true\n")
    elif os.path.lexists(r): os.unlink(r)
    return inicio()


# --- avisos por app
AVISA = {"globo": ("ShowPopups", True), "callado": ("ShowPopupsInDndMode", False), "lista": ("ShowInHistory", True), "numero": ("ShowBadges", True)}
def avisos():
    import configparser
    G = gio(); c = configparser.RawConfigParser(strict=False, interpolation=None); c.optionxform = str
    try: c.read(os.path.join(CONF, "plasmanotifyrc"))
    except configparser.Error: pass
    vistas = {m[1] for s in c.sections() if (m := re.fullmatch(r"Applications\]\[(.+)", s))}; l = {}
    saben = {"onda-frecuencia", "onda-whatsapp", "onda-alarmas", "onda-calendario", "onda-compartir", "onda-esparki", "onda-clima", "onda-gmail", "google-chrome", "firefox-esr", "steam", "com.discordapp.Discord", "org.kde.kdeconnect.app"}
    for a in G.AppInfo.get_all():
        i = (a.get_id() or "")[:-8]
        if i in vistas or i in saben or hasattr(a, "get_boolean") and a.get_boolean("X-GNOME-UsesNotifications") and a.should_show(): l[i] = {"id": i, "dice": a.get_name(), "icono": icono(a), **{k: lee("plasmanotifyrc", ["Applications", i], v[0], str(v[1]).lower()) == "true" for k, v in AVISA.items()}}
    return {"l": sorted(l.values(), key=lambda x: x["dice"].lower())}
def pon_avisos(app, k, si):
    if k not in AVISA or not re.fullmatch(r"[\w.@+-]{1,120}", app): raise Mal("Eso no")
    pon("plasmanotifyrc", ["Applications", app], AVISA[k][0], si); return avisos()


# --- atajos de teclado
def accel():
    import dbus
    b = dbus.SessionBus(); return dbus, b, dbus.Interface(b.get_object("org.kde.kglobalaccel", "/kglobalaccel"), "org.kde.KGlobalAccel")
def lista_atajos():
    dbus, b, k = accel(); l = []
    for c in k.allComponents():
        try: f = b.get_object("org.kde.kglobalaccel", c).allShortcutInfos(dbus_interface="org.kde.kglobalaccel.Component")
        except dbus.DBusException: continue
        for x in f: l.append({"accion": str(x[0]), "dice": str(x[1]), "parte": str(x[2]), "app": str(x[3]), "tiene": [int(n) for n in x[6] if int(n)], "fabrica": [int(n) for n in x[7] if int(n)]})
    return l
def atajos():
    l = lista_atajos(); G = gio(); fuera = re.compile(r"actividad|activit|aplicación de KRunner|Move Zoomed|Window to Desktop \d|Switch to Desktop (1\d|20|[5-9])|Switch to Screen|Window to Screen|Tile|Yakuake|KWin Scripting", re.I)
    for x in l: x["sale"] = bool(x["dice"]) and not fuera.search(x["accion"] + " " + x["dice"]); x["dice"] = x["app"] if x["accion"] == "_launch" else x["dice"]
    return {"l": sorted((x for x in l if (x["sale"] or x["tiene"]) and not x["parte"].startswith("onda-otra")), key=lambda x: (not x["tiene"], x["dice"].lower())), "apps": sorted(({"id": a.get_id(), "dice": a.get_name()} for a in G.AppInfo.get_all() if a.should_show() and a.get_id()), key=lambda x: x["dice"].lower())}
def teclas(t):
    """«Meta+Shift+K» a numero de Qt"""
    M = {"shift": 0x02000000, "ctrl": 0x04000000, "alt": 0x08000000, "meta": 0x10000000}
    T = {"esc": 0x01000000, "tab": 0x01000001, "backspace": 0x01000003, "return": 0x01000004, "enter": 0x01000005, "ins": 0x01000006, "del": 0x01000007, "pause": 0x01000008, "print": 0x01000009, "home": 0x01000010, "end": 0x01000011, "left": 0x01000012, "up": 0x01000013, "right": 0x01000014, "down": 0x01000015, "pgup": 0x01000016, "pgdown": 0x01000017, "space": 0x20, "menu": 0x01000055,
         "volume down": 0x01000070, "volume mute": 0x01000071, "volume up": 0x01000072, "media play": 0x01000080, "media stop": 0x01000081, "media previous": 0x01000082, "media next": 0x01000083, "calculator": 0x010000cb, "home page": 0x01000090, "launch mail": 0x010000a0, **{f"f{i}": 0x01000030 + i - 1 for i in range(1, 36)}}
    p = t.split("+") if not t.endswith("++") else t[:-2].split("+") + ["+"]; n = 0
    if t == "+": p = ["+"]
    for x in p[:-1]:
        if x.lower() not in M: raise Mal("Esa combinación no")
        n |= M[x.lower()]
    u = p[-1].strip()
    if u.lower() in T: return n | T[u.lower()]
    if len(u) != 1: raise Mal("Esa tecla no se puede usar")
    return n | ord(u.upper())
def pon_atajo(parte, accion, t):
    dbus, _, k = accel(); l = lista_atajos(); x = next((x for x in l if x["parte"] == parte and x["accion"] == accion), None)
    if not x: raise Mal("Ese atajo ya no está")
    n = x["fabrica"] if t is None else [] if t == "" else [teclas(t)]
    if len(n) == 1 and not n[0] & 0x1c000000 and n[0] < 0x01000000: raise Mal("Úsala con Windows, Ctrl o Alt: sola no podrías escribirla")
    def manda(y, v): k.setForeignShortcutKeys(dbus.Array([y["parte"], y["accion"], y["app"], y["dice"]], signature="s"), dbus.Array([dbus.Struct([dbus.Array([q, 0, 0, 0], signature="i")], signature="ai") for q in v], signature="(ai)"))
    soltados = []
    for y in l:      # si era de otro, aquel la suelta: dos cosas con la misma tecla no funcionan
        if y is not x and set(y["tiene"]) & set(n): manda(y, [q for q in y["tiene"] if q not in n]); soltados.append(y["app"] if y["accion"] == "_launch" else y["dice"])
    manda(x, n); r = atajos(); r["solto"] = ", ".join(soltados); return r
def abre_con(app, t):
    dbus, _, k = accel(); a = gio().DesktopAppInfo.new(app)
    if not a: raise Mal("Esa app ya no está")
    k.doRegister(dbus.Array([app, "_launch", a.get_name(), a.get_name()], signature="s")); return pon_atajo(app, "_launch", t)


# --- la red que se esta usando
def nm(*o, **k):
    c, s, e = corre("nmcli", *o, **k)
    if c: raise Mal("Hace falta tu autorización" if "not authorized" in e.lower() or "insufficient" in e.lower() else "La red no aceptó el cambio")
    return s
def campos(l): return [x.replace("\\:", ":") for x in re.split(r"(?<!\\):", l)]
def ips(t):
    import ipaddress
    try: return [str(ipaddress.ip_address(x.strip())) for x in t.split(",") if x.strip()]
    except ValueError: raise Mal("Esa dirección no es válida")
def red():
    l = [campos(x) for x in sale("nmcli", "-t", "-f", "NAME,UUID,TYPE,ACTIVE,DEVICE", "connection", "show").splitlines()]
    r = {"ahora": None, "guardadas": [{"uuid": x[1], "dice": x[0], "es": x[3] == "yes"} for x in l if len(x) > 4 and x[2] == "802-11-wireless"]}
    a = next((x for x in l if len(x) > 4 and x[3] == "yes" and x[2] in ("802-11-wireless", "802-3-ethernet")), None)
    if a:
        d = dict(x.split(":", 1) for x in sale("nmcli", "-t", "-f", "ipv4.method,ipv4.addresses,ipv4.gateway,ipv4.dns,ipv4.ignore-auto-dns,connection.metered", "connection", "show", a[1]).splitlines() if ":" in x)
        v = dict(x.split(":", 1) for x in sale("nmcli", "-t", "-f", "IP4.ADDRESS,IP4.GATEWAY,IP4.DNS", "device", "show", a[4]).splitlines() if ":" in x)
        r["ahora"] = {"uuid": a[1], "dice": a[0], "ip": v.get("IP4.ADDRESS[1]", ""), "puerta": v.get("IP4.GATEWAY", ""), "dns": ", ".join(x for k, x in v.items() if k.startswith("IP4.DNS")), "fija": d.get("ipv4.method") == "manual", "mia": d.get("ipv4.dns", "") if d.get("ipv4.ignore-auto-dns") == "yes" else "", "medida": d.get("connection.metered") == "yes"}
    return r
def pon_red(que, *a):
    if que == "olvida":
        if not re.fullmatch(r"[0-9a-f-]{36}", a[0]): raise Mal("Esa red no")
        nm("connection", "delete", a[0]); return red()
    if que == "oculta":
        clave = sys.stdin.readline().rstrip("\n"); n = a[0].strip()
        if not 1 <= len(n.encode()) <= 32: raise Mal("Ese nombre no")
        # la clave va por la entrada (--ask): en la orden la veria cualquiera
        c, s, e = corre("nmcli", *(["--ask"] if clave else []), "device", "wifi", "connect", n, "hidden", "yes", entra=(clave + "\n") if clave else None, espera=60)
        if c: raise Mal("No pude entrar. Revisa el nombre y la clave")
        return red()
    x = red()["ahora"]
    if not x: raise Mal("No estás en ninguna red")
    if que == "dns":
        d = [] if a[0] == "auto" else ips(a[0]); nm("connection", "modify", x["uuid"], "ipv4.dns", ",".join(i for i in d if ":" not in i), "ipv4.ignore-auto-dns", "yes" if d else "no", "ipv6.dns", ",".join(i for i in d if ":" in i), "ipv6.ignore-auto-dns", "yes" if d else "no")
    elif que == "medida": nm("connection", "modify", x["uuid"], "connection.metered", "yes" if a[0] == "si" else "no")
    elif que == "ip":
        import ipaddress
        if a[0] == "auto": nm("connection", "modify", x["uuid"], "ipv4.method", "auto", "ipv4.addresses", "", "ipv4.gateway", "")
        else:
            try: i = ipaddress.IPv4Interface(a[0] if "/" in a[0] else a[0] + "/24"); p = ipaddress.IPv4Address(a[1])
            except ValueError: raise Mal("Esa dirección no es válida")
            if p not in i.network: raise Mal("La del router tiene que ser de la misma red")
            nm("connection", "modify", x["uuid"], "ipv4.addresses", str(i), "ipv4.gateway", str(p), "ipv4.method", "manual", *(["ipv4.dns", str(p)] if not x["mia"] else []))
    else: raise Mal("Eso no")
    nm("connection", "up", x["uuid"], espera=60); return red()


def vpn():
    l = [campos(x) for x in sale("nmcli", "-t", "-f", "NAME,UUID,TYPE,ACTIVE", "connection", "show").splitlines()]
    return {"l": [{"uuid": x[1], "dice": x[0], "tipo": "WireGuard" if x[2] == "wireguard" else "VPN", "si": x[3] == "yes"} for x in l if len(x) > 3 and x[2] in ("vpn", "wireguard")], "openvpn": os.path.exists("/usr/lib/NetworkManager/VPN/nm-openvpn-service.name")}
def pon_vpn(que, a):
    if que == "trae":
        if not os.path.isfile(a): raise Mal("No encuentro ese archivo")
        with open(a, errors="replace") as f: t = f.read(200000)
        wg = "[Interface]" in t and "PrivateKey" in t
        if not wg and not re.search(r"(?m)^\s*(client|remote )", t): raise Mal("Ese archivo no es de una VPN. Sirven los de WireGuard (.conf) y los de OpenVPN (.ovpn)")
        if not wg and not vpn()["openvpn"]: return {**vpn(), "falta": "network-manager-openvpn"}
        if wg:      # el nombre del archivo queda como nombre de la conexion: NetworkManager solo acepta quince letras
            import shutil, tempfile
            n = re.sub(r"[^A-Za-z0-9_-]", "", os.path.splitext(os.path.basename(a))[0])[:15] or "vpn"
            with tempfile.TemporaryDirectory(dir=os.environ.get("XDG_RUNTIME_DIR")) as d: shutil.copy(a, f"{d}/{n}.conf"); os.chmod(f"{d}/{n}.conf", 0o600); nm("connection", "import", "type", "wireguard", "file", f"{d}/{n}.conf")
            u = next((x["uuid"] for x in vpn()["l"] if x["dice"] == n), ""); u and corre("nmcli", "connection", "modify", u, "connection.autoconnect", "no")
        else: nm("connection", "import", "type", "openvpn", "file", a)
        return vpn()
    if not re.fullmatch(r"[0-9a-f-]{36}", a): raise Mal("Esa VPN no")
    nm("connection", {"si": "up", "no": "down", "quita": "delete"}[que], a, espera=60); return vpn()


def proxy():
    t = lee("kioslaverc", ["Proxy Settings"], "ProxyType", "0"); h = lee("kioslaverc", ["Proxy Settings"], "httpProxy").replace("http://", "").split()
    return {"tipo": {"1": "mano", "2": "auto", "3": "auto"}.get(t, "no"), "servidor": h[0] if h else "", "puerto": h[1] if len(h) > 1 else "", "auto": lee("kioslaverc", ["Proxy Settings"], "Proxy Config Script")}
def pon_proxy(a):
    G = ["Proxy Settings"]
    if a == ["no"]: pon("kioslaverc", G, "ProxyType", 0)
    elif a[0] == "auto" and len(a) == 2:
        if not re.fullmatch(r"https?://[^\s]+", a[1]): raise Mal("Escribe la dirección completa, con http")
        pon("kioslaverc", G, "Proxy Config Script", a[1]); pon("kioslaverc", G, "ProxyType", 2)
    elif a[0] == "mano" and len(a) == 3:
        if not re.fullmatch(r"[\w.-]+", a[1]) or not a[2].isdigit() or not 0 < int(a[2]) < 65536: raise Mal("Revisa el servidor y el puerto")
        for k in ("httpProxy", "httpsProxy", "ftpProxy"): pon("kioslaverc", G, k, f"http://{a[1]} {a[2]}")
        pon("kioslaverc", G, "NoProxyFor", "localhost,127.0.0.1,::1"); pon("kioslaverc", G, "ProxyType", 1)
    else: raise Mal("Eso no")
    corre("dbus-send", "--type=signal", "/KIO/Scheduler", "org.kde.KIO.Scheduler.reparseSlaveConfiguration", "string:"); return proxy()


# --- impresoras
def impresoras():
    s = sale("lpstat", "-v"); d = re.search(r"destination: (\S+)", sale("lpstat", "-d")); cola = sale("lpstat", "-o").splitlines(); est = sale("lpstat", "-p")
    l = [{"id": m[1], "uri": m[2], "espera": sum(x.startswith(m[1] + "-") for x in cola), "parada": bool(re.search(rf"printer {re.escape(m[1])} disabled", est))} for m in re.finditer(r"(?m)^device for (\S+): (.+)$", s)]
    for n in sale("lpstat", "-e").splitlines():      # las del wifi que aparecen solas
        if re.fullmatch(r"[^\s/#]+", n) and not any(x["id"] == n for x in l): l.append({"id": n, "uri": "", "espera": sum(x.startswith(n + "-") for x in cola), "parada": False})
    return {"l": l, "defecto": d[1] if d else ""}
def busca_impresoras():
    ya = {x["uri"] for x in impresoras()["l"]}; l = []
    for x in sale("lpinfo", "--timeout", "12", "-l", "-v", espera=60).split("Device: ")[1:]:
        c = dict(m.groups() for m in re.finditer(r"([\w-]+) = (.*)", x)); u = c.get("uri", "")
        if re.match(r"(usb|ipp|ipps|dnssd|socket|lpd|hp)://?", u) and u not in ya: l.append({"uri": u, "dice": c.get("info", "").split(" @ ")[0] or c.get("make-and-model", "Impresora"), "como": "Por cable" if c.get("class") == "direct" else "En tu red", "modelo": c.get("make-and-model", "")})
    return {**impresoras(), "cerca": l}
def pon_impresora(u, n):
    if not re.match(r"(usb|ipp|ipps|dnssd|socket|lpd|hp|http|https)://?[^\s]+$", u): u = "ipp://" + u + "/ipp/print" if re.fullmatch(r"[\w.-]+", u) else ""
    if not u: raise Mal("Esa dirección no sirve")
    n = re.sub(r"[^A-Za-z0-9_-]+", "_", n).strip("_")[:60] or "Impresora"; modelo = "everywhere"
    c, _, e = corre("lpadmin", "-p", n, "-E", "-v", u, "-m", modelo, espera=60)
    if c and not u.startswith(("ipp", "dnssd")):      # las viejas no se describen solas: se busca su driver por el nombre
        p = [w for w in re.split(r"[\s_/-]+", n.lower()) if w]; mejor = ("", 0)
        for x in sale("lpinfo", "-m", espera=60).splitlines():
            v = sum(w in x.lower() for w in p)
            if v > mejor[1]: mejor = (x.split(" ", 1)[0], v)
        if mejor[1] >= 2: c, _, e = corre("lpadmin", "-p", n, "-E", "-v", u, "-m", mejor[0], espera=60)
    if c: corre("lpadmin", "-x", n); raise Mal("Hace falta tu autorización" if "forbidden" in e.lower() or "not authorized" in e.lower() else "No pude hablar con ella. Mira que esté prendida y en la misma red")
    return impresoras()


# --- varias pantallas
def pantallas():
    try: o = json.loads((t := sale("kscreen-doctor", "-j"))[t.index("{"):])["outputs"]
    except (ValueError, KeyError): return {"l": [], "como": "solo"}
    l = [{"n": x["name"], "dice": "La de la PC" if re.match(r"eDP|LVDS|DSI", x["name"]) else x.get("model") or x["name"], "si": x["enabled"], "propia": bool(re.match(r"eDP|LVDS|DSI", x["name"])), "x": (x.get("pos") or {}).get("x", 0), "y": (x.get("pos") or {}).get("y", 0), "w": (x.get("size") or {}).get("width", 0), "h": (x.get("size") or {}).get("height", 0), "escala": x.get("scale", 1), "copia": x.get("replicationSource", 0), "id": x["id"], "modos": [{"id": m["id"], "w": m["size"]["width"], "h": m["size"]["height"], "hz": round(m["refreshRate"] or 60)} for m in x["modes"]], "modo": x.get("currentModeId", "")} for x in o if x["connected"]]
    l.sort(key=lambda x: not x["propia"]); si = [x for x in l if x["si"]]
    return {"l": l, "como": "duplica" if any(x["copia"] for x in si) else "amplia" if len(si) > 1 else "otra" if si and si[0] is not l[0] else "solo"}
def pon_pantallas(que, donde=""):
    l = pantallas()["l"]
    if len(l) < 2: raise Mal("No hay otra pantalla conectada")
    a, b = l[0]["n"], l[1]["n"]; w = round(l[0]["w"] / l[0]["escala"]); h = round(l[0]["h"] / l[0]["escala"]); wb = round(l[1]["w"] / l[1]["escala"]) or 1920; hb = round(l[1]["h"] / l[1]["escala"]) or 1080
    o = {"solo": [f"output.{a}.enable", f"output.{a}.priority.1", f"output.{b}.disable"], "otra": [f"output.{b}.enable", f"output.{b}.mirror.none", f"output.{b}.priority.1", f"output.{a}.disable"],
         "duplica": [f"output.{a}.enable", f"output.{b}.enable", f"output.{b}.mirror.{a}"], "amplia": [f"output.{a}.enable", f"output.{b}.enable", f"output.{b}.mirror.none", f"output.{a}.position.0,0", f"output.{b}.position.{w},0"],
         "izquierda": [f"output.{b}.position.0,0", f"output.{a}.position.{wb},0"], "derecha": [f"output.{a}.position.0,0", f"output.{b}.position.{w},0"], "arriba": [f"output.{b}.position.0,0", f"output.{a}.position.0,{hb}"]}.get(que)
    if not o: raise Mal("Eso no")
    corre("kscreen-doctor", *o); import time; time.sleep(1.2); return pantallas()


def main(a):
    q, *r = a or [""]; si = {"si": True, "no": False}
    if q == "programas" and not r: return programas()
    if q == "programa" and len(r) == 2: return programa(*r)
    if q == "inicio": return inicio() if not r else pon_inicio(si[r[0]], r[1])
    if q == "avisos": return avisos() if not r else pon_avisos(r[0], r[1], si[r[2]])
    if q == "atajos": return atajos() if not r else pon_atajo(*r[1:4]) if r[0] == "pon" else pon_atajo(r[1], r[2], None) if r[0] == "fabrica" else abre_con(r[1], r[2])
    if q == "red": return red() if not r else pon_red(*r)
    if q == "vpn": return vpn() if not r else pon_vpn(*r)
    if q == "proxy": return proxy() if not r else pon_proxy(r)
    if q == "impresoras":
        if not r: return impresoras()
        if r == ["busca"]: return busca_impresoras()
        if r[0] == "pon": return pon_impresora(r[1], r[2])
        if not re.fullmatch(r"[^\s/#-][^\s/#]*", r[1]): raise Mal("Ese nombre no")
        if r[0] == "quita" and corre("lpadmin", "-x", r[1])[0]: raise Mal("No se pudo quitar")
        if r[0] == "prueba" and corre("lp", "-d", r[1], "/usr/share/cups/data/testprint" if os.path.exists("/usr/share/cups/data/testprint") else "/usr/share/cups/data/default-testpage.pdf")[0]: raise Mal("No se pudo imprimir")
        if r[0] == "cancela": corre("cancel", "-a", r[1]); corre("cupsenable", r[1])
        return impresoras()
    if q == "pantallas": return pantallas() if not r else pon_pantallas(*r)
    raise Mal("Eso no")


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
    except (KeyError, IndexError, TypeError): sys.exit(__doc__)
