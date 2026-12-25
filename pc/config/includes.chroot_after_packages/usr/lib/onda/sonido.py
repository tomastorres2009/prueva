#!/usr/bin/python3
"""El sonido de Onda: ecualizador, envolvente y microfono sin ruido, con PipeWire. Va delante de la salida que este puesta, y la sigue si cambia.

sonido.py mira | pon JSON | perfil NOMBRE | prueba
JSON: {"si": true, "perfil": "musica", "eq": [6 valores de -10 a 10], "ancho": 0 a 1, "izq": 0 a 1, "der": 0 a 1, "ruido": false}
"""
import json, math, os, struct, subprocess, sys, time, wave
C = os.path.expanduser("~/.config/onda"); MIO = f"{C}/sonido.json"; CONF = f"{C}/sonido.conf"; SERV = "onda-sonido.service"
BANDAS = (("bq_lowshelf", 80, 0.7), ("bq_peaking", 160, 0.9), ("bq_peaking", 500, 0.9), ("bq_peaking", 2000, 0.9), ("bq_peaking", 6000, 0.9), ("bq_highshelf", 10000, 0.7))
PERFILES = {"auto": ([2, 1, -1, 0, 1.5, 2], .3), "musica": ([3, 1, 0, 1, 2, 3], .25), "cine": ([4, 2, -1, 2, 2, 1], .5), "juegos": ([2, 0, -1, 2, 4, 3], .55), "voz": ([-5, -2, 1, 4, 3, -1], 0)}
BASE = {"si": False, "perfil": "auto", "eq": PERFILES["auto"][0], "ancho": .3, "izq": 1, "der": 1, "ruido": False}


def acota(v, a, b): return max(a, min(b, float(v)))
def estado():
    d = dict(BASE)
    try:
        with open(MIO) as f: d.update({k: v for k, v in json.load(f).items() if k in BASE})
    except (OSError, ValueError, AttributeError): pass
    return limpia(d)
def limpia(d):
    try:
        e = [acota(x, -10, 10) for x in d["eq"]]; assert len(e) == 6
        return {"si": bool(d["si"]), "perfil": d["perfil"] if d["perfil"] in (*PERFILES, "mio") else "mio", "eq": e, "ancho": acota(d["ancho"], 0, 1), "izq": acota(d["izq"], 0, 1), "der": acota(d["der"], 0, 1), "ruido": bool(d["ruido"])}
    except (KeyError, TypeError, ValueError, AssertionError): return dict(BASE)


def controles(d):
    """Lo que cambia al mover algo, sin cortar el sonido. Lo que sube una banda se descuenta del total: asi no satura."""
    v = {f"{c}{i}:Gain": g for c in "lr" for i, g in enumerate(d["eq"])}; pre = 10 ** (-max(0, *d["eq"]) / 20); w = d["ancho"] / 2
    for c, k in (("l", d["izq"]), ("r", d["der"])): v[f"m{c}:Gain 1"] = round(pre * k * (1 + w), 4); v[f"m{c}:Gain 2"] = round(-pre * k * w, 4)
    return v
def conf(d):
    v = controles(d); n, l = [], []
    for c in "lr":
        for i, (t, f, q) in enumerate(BANDAS): n.append(f'{{ type = builtin name = {c}{i} label = {t} control = {{ "Freq" = {f} "Q" = {q} "Gain" = {v[f"{c}{i}:Gain"]} }} }}'); l += [f'{{ output = "{c}{i - 1}:Out" input = "{c}{i}:In" }}'] if i else []
        o = "r" if c == "l" else "l"; n.append(f'{{ type = builtin name = m{c} label = mixer control = {{ "Gain 1" = {v[f"m{c}:Gain 1"]} "Gain 2" = {v[f"m{c}:Gain 2"]} }} }}'); l += [f'{{ output = "{c}5:Out" input = "m{c}:In 1" }}', f'{{ output = "{o}5:Out" input = "m{c}:In 2" }}']
    m = []
    if d["si"]: m.append("""{ name = libpipewire-module-filter-chain args = { node.description = "Sonido de Onda" media.name = "Sonido de Onda"
        filter.graph = { nodes = [ %s ] links = [ %s ] inputs = [ "l0:In" "r0:In" ] outputs = [ "ml:Out" "mr:Out" ] }
        audio.channels = 2 audio.position = [ FL FR ]
        capture.props = { node.name = "onda_sonido" media.class = Audio/Sink filter.smart = true filter.smart.name = "onda-sonido" }
        playback.props = { node.name = "onda_sonido_sale" node.passive = true filter.smart = true filter.smart.name = "onda-sonido" } } }""" % (" ".join(n), " ".join(l)))
    if d["ruido"]: m.append("""{ name = libpipewire-module-echo-cancel args = { library.name = aec/libspa-aec-webrtc
        aec.args = { webrtc.noise_suppression = true webrtc.high_pass_filter = true webrtc.gain_control = true webrtc.voice_detection = true webrtc.extended_filter = true }
        audio.channels = 1 monitor.mode = true
        capture.props = { node.name = "onda_mic_entra" node.passive = true } source.props = { node.name = "onda_mic" node.description = "Micrófono sin ruido" } } }""")
    return """# Lo escribe Onda (sonido.py): los cambios a mano se pierden.
context.properties = { log.level = 0 }
context.spa-libs = { audio.convert.* = audioconvert/libspa-audioconvert support.* = support/libspa-support }
context.modules = [
    { name = libpipewire-module-rt args = { } flags = [ ifexists nofail ] }
    { name = libpipewire-module-protocol-native } { name = libpipewire-module-client-node } { name = libpipewire-module-adapter }
    %s
]
""" % "\n    ".join(m)


def corre(*a, t=15):
    try: return subprocess.run(a, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t)
    except (OSError, subprocess.TimeoutExpired): return subprocess.CompletedProcess(a, 1, "", "")
def nodo(n):
    try: return next((x["id"] for x in json.loads(corre("pw-dump").stdout or "[]") if (x.get("info") or {}).get("props", {}).get("node.name") == n), None)
    except (ValueError, AttributeError): return None
def pon(d):
    v = estado(); os.makedirs(C, exist_ok=True)
    for r, t in ((MIO, json.dumps(d)), (CONF, conf(d))):
        with open(r + ".n", "w") as f: f.write(t)
        os.replace(r + ".n", r)
    i = nodo("onda_sonido") if d["si"] else None
    if v["si"] == d["si"] and v["ruido"] == d["ruido"] and (i or not d["si"]):
        if i: corre("pw-cli", "set-param", str(i), "Props", "{ params = [ " + " ".join(f'"{k}" {x}' for k, x in controles(d).items()) + " ] }")
    elif d["si"] or d["ruido"]:
        corre("systemctl", "--user", "restart", SERV); corre("systemctl", "--user", "enable", SERV)
        for _ in range(25):
            if (not d["si"] or nodo("onda_sonido")) and (not d["ruido"] or nodo("onda_mic")): break
            time.sleep(.12)
        else: return {**pon({**d, "si": False, "ruido": False}), "error": "El sonido no lo aceptó. Lo dejé normal"}
    else: corre("systemctl", "--user", "disable", "--now", SERV)
    if d["ruido"] and not v["ruido"]: corre("pactl", "set-default-source", "onda_mic")
    return d


def prueba():
    """Una nota en la izquierda y otra en la derecha."""
    r = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "onda-prueba.wav"); H = 48000
    with wave.open(r, "wb") as w:
        w.setparams((2, 2, H, 0, "NONE", "")); b = bytearray()
        for lado, f in ((0, 523.25), (1, 659.25)):
            for i in range(H):
                t = i / H; x = int(9000 * math.sin(2 * math.pi * f * t) * min(1, t * 40) * math.exp(-3 * t)); b += struct.pack("<hh", *((x, 0) if lado == 0 else (0, x)))
        w.writeframes(bytes(b))
    corre("pw-play", r)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["mira"]: r = estado()
    elif len(a) == 2 and a[0] == "pon":
        try: r = pon(limpia({**estado(), **json.loads(a[1])}))
        except (ValueError, TypeError): r = {"error": "No entendí ese ajuste"}
    elif len(a) == 2 and a[0] == "perfil" and a[1] in PERFILES: r = pon({**estado(), "si": True, "perfil": a[1], "eq": PERFILES[a[1]][0], "ancho": PERFILES[a[1]][1]})
    elif a == ["prueba"]: prueba(); r = {}
    else: print(__doc__); sys.exit(2)
    print(json.dumps(r, ensure_ascii=False)); sys.exit("error" in r)
