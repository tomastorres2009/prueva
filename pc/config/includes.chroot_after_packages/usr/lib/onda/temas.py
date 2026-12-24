#!/usr/bin/python3
"""El estilo de Onda: vidrio, esquinas, barra y animaciones de ventana, todo junto.

temas.py lista | pon ID | guarda NOMBRE | borra ID        JSON por la salida
Un tema es solo aspecto. Lo que cambia apps y potencia son los modos (modos.py).
"""
import fcntl, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modos

CASA = os.path.expanduser("~/.config/onda-temas.json")
BARRA = ("ancho", "alto", "flota", "oculta")
EFECTOS = {"gota": ("wobblywindows",), "lampara": ("magiclamp",), "encoge": ("squash",)}
DE_FABRICA = {
    "liquido": {"nombre": "Vidrio líquido", "dice": "Vidrio, brillo y curvas. El de Onda.", "grafica": "media", "pone": {
        "vidrio": True, "desenfoque": 6, "radio": 24, "ancho": "fill", "alto": 64, "flota": True, "oculta": "none", "tarjeta": True, "gota": True, "lampara": True, "encoge": False}},
    "clasico": {"nombre": "Clásico", "dice": "Barra completa y ventanas sólidas, como la PC de siempre.", "grafica": "baja", "pone": {
        "vidrio": False, "radio": 8, "ancho": "fill", "alto": 52, "flota": False, "oculta": "none", "tarjeta": True, "gota": False, "lampara": False, "encoge": True}},
    "minimo": {"nombre": "Minimalista", "dice": "Sin adornos: solo lo que estás usando.", "grafica": "mínima", "pone": {
        "vidrio": False, "radio": 14, "ancho": 1040, "alto": 56, "flota": True, "oculta": "dodgewindows", "tarjeta": False, "gota": False, "lampara": False, "encoge": False}},
}


def si(v): return str(v).lower() == "true"


def ahora():
    m = modos.ahora(); r = {k: m[k] for k in BARRA if k in m}
    r.update(vidrio=si(modos.lee("kwinrc", "Plugins", "forceblurEnabled", "true")), desenfoque=int(modos.lee("kwinrc", "Effect-blurplus", "BlurStrength", "6") or 6),
             radio=int(modos.lee("kwinrc", "Round-Corners", "Size", "24") or 24), tarjeta=bool(m.get("tarjeta")))
    for k, e in EFECTOS.items(): r[k] = si(modos.lee("kwinrc", "Plugins", e[0] + "Enabled", "false"))
    return r, m


def pone(tema):
    hoy, m = ahora(); dif = {k: v for k, v in tema.items() if hoy.get(k) != v}
    barra = {k: v for k, v in dif.items() if k in BARRA}
    if "tarjeta" in dif: barra["tarjeta"] = ("org.onda.juegos" if modos.lee_casa()["modo"] == "gaming" else "org.onda.equipo") if dif["tarjeta"] else ""
    if barra: modos.aplica(barra, m)
    if "radio" in dif:
        for k in ("Size", "InactiveCornerRadius"): modos.pon("kwinrc", "Round-Corners", k, dif["radio"])
        for k in ("TopCornerRadius", "BottomCornerRadius"): modos.pon("kwinrc", "Effect-blurplus", k, dif["radio"])
    if "desenfoque" in dif: modos.pon("kwinrc", "Effect-blurplus", "BlurStrength", dif["desenfoque"])
    if {"radio", "desenfoque"} & dif.keys(): modos.avisa("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure")
    for k, ef in EFECTOS.items():
        if k in dif:
            for e in ef: modos.pon("kwinrc", "Plugins", e + "Enabled", bool(dif[k])); modos.avisa("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "loadEffect" if dif[k] else "unloadEffect", e)
    if "vidrio" in dif: modos.corre("/usr/lib/onda/vidrio.sh", "si" if dif["vidrio"] else "no")
    modos.corre("dbus-send", "--session", "--type=signal", "/org/onda/Ajustes", "org.onda.Ajustes.cambio")
    return sorted(dif)


def mios():
    try:
        with open(CASA) as f: return {k: v for k, v in json.load(f).items() if isinstance(v.get("pone"), dict)}
    except (OSError, ValueError, AttributeError): return {}


def guarda(d):
    with open(CASA + ".n", "w") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(CASA + ".n", CASA)


def lista():
    hoy, _ = ahora(); t = {**DE_FABRICA, **mios()}
    # «En uso» es el que calza de verdad con lo que se ve, no el ultimo que se toco.
    puesto = next((k for k, v in reversed(t.items()) if all(hoy.get(a) == b for a, b in v["pone"].items() if a != "desenfoque" or v["pone"].get("vidrio"))), "")
    return {"puesto": puesto, "temas": [{"id": k, "propio": k not in DE_FABRICA, "nombre": v["nombre"], "dice": v["dice"], "grafica": v.get("grafica", ""), "pone": v["pone"]} for k, v in t.items()]}


def main(a):
    t = {**DE_FABRICA, **mios()}
    try:
        if a == ["lista"]: r = lista()
        elif len(a) == 2 and a[0] == "pon":
            r = {"cambio": pone(t[a[1]]["pone"]), "nombre": t[a[1]]["nombre"]} if a[1] in t else {"error": "No hay un tema con ese nombre"}
        elif len(a) == 2 and a[0] == "guarda" and (n := a[1].strip()[:24]):
            i = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", n.lower()).encode("ascii", "ignore").decode()).strip("-") or "mio"
            if i in DE_FABRICA or any(i == re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", v["nombre"].lower()).encode("ascii", "ignore").decode()) for v in DE_FABRICA.values()): r = {"error": "Ese nombre ya lo usa un tema de Onda"}
            else: hoy, _ = ahora(); d = mios(); d[i] = {"nombre": n, "dice": "Tu mezcla", "grafica": "media" if hoy["vidrio"] else "baja", "pone": hoy}; guarda(d); r = {"nombre": n}
        elif len(a) == 2 and a[0] == "borra":
            d = mios(); r = {"error": "Solo se borran los temas que hiciste tú"} if a[1] not in d else {"nombre": d.pop(a[1])["nombre"]}
            if "error" not in r: guarda(d)
        else: return 2
    except modos.NoContesta: r = {"error": "El escritorio no contestó. No cambié el tema"}
    print(json.dumps(r, ensure_ascii=False)); return 1 if "error" in r else 0


if __name__ == "__main__":
    os.makedirs(os.path.dirname(CASA), exist_ok=True)
    with open(CASA + ".llave", "w") as llave: fcntl.flock(llave, fcntl.LOCK_EX); sys.exit(main(sys.argv[1:]))
