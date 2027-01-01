#!/usr/bin/python3
"""Tu cuenta de Frecuencia en la PC, y llevar tus ajustes a otra.

cuenta.py mira | entra | sal | gusto QUE si|no | sube | baja | quita ID     lo de la cuenta (la clave llega por la entrada, en JSON)
cuenta.py guarda RUTA | trae RUTA                                            tus ajustes en un archivo: funciona sin cuenta
"""
import json, os, re, socket, subprocess, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import modos, temas
from conector import Cerrada, Conector, Falla, NoConectada, Rechazo, datos
MIO = os.path.expanduser("~/.config/onda-cuenta.json")
GUSTOS = {"aspecto": True, "isla": True, "apps": True}
ONDARC = os.path.expanduser("~/.config/ondarc")
ISLA = {"Isla": ("visible", "musica", "bateria", "reposo", "tarjeta", "escala"), "Hora": ("h24",)}


def lee():
    try:
        with open(MIO) as f: d = json.load(f)
    except (OSError, ValueError): d = {}
    d.setdefault("gustos", {}); d["gustos"] = {k: bool(d["gustos"].get(k, v)) for k, v in GUSTOS.items()}
    if not d.get("equipo"): d["equipo"] = str(uuid.uuid4())
    return d
def deja(d):
    os.makedirs(os.path.dirname(MIO), exist_ok=True)
    with os.fdopen(os.open(MIO + ".n", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(MIO + ".n", MIO)


# --- la sesion va en el llavero del sistema, nunca en un archivo ---
def llavero():
    import gi
    gi.require_version("Secret", "1"); from gi.repository import Secret
    return Secret, Secret.Schema.new("org.onda.Cuenta", Secret.SchemaFlags.NONE, {"que": Secret.SchemaAttributeType.STRING})
def sesion():
    try: S, e = llavero(); return json.loads(S.password_lookup_sync(e, {"que": "sesion"}, None) or "{}")
    except Exception: return {}
def pon_sesion(s):
    try:
        S, e = llavero()
        if s: S.password_store_sync(e, {"que": "sesion"}, S.COLLECTION_DEFAULT, "Cuenta de Frecuencia en Onda", json.dumps(s), None)
        else: S.password_clear_sync(e, {"que": "sesion"}, None)
    except Exception: raise Falla("El llavero de claves está cerrado. Ábrelo y prueba otra vez") from None


# --- el paquete: solo aspecto y nombres de apps. Ni archivos, ni claves, ni fotos ---
def ondarc():
    import configparser
    c = configparser.RawConfigParser(strict=False); c.optionxform = str; c.read(ONDARC); return c
def apps():
    r = subprocess.run(["flatpak", "list", "--app", "--columns=application"], capture_output=True, text=True).stdout if os.path.exists("/usr/bin/flatpak") else ""
    return sorted({x.strip() for x in r.splitlines() if re.fullmatch(r"[\w.-]{3,200}", x.strip())})
def paquete(g):
    p = {"onda": 1, "hecho": int(time.time()), "de": nombre()}
    if g["aspecto"]:
        t, m = temas.ahora(); p["tema"] = t; p["color"] = m["color"]; p["fijas"] = m.get("fijas", [])
        f = m.get("fondo", "").removeprefix("file://")
        if f.startswith("/usr/share/"): p["fondo"] = m["fondo"]   # los de Onda estan en todas; una foto propia se queda aca
    if g["isla"]: c = ondarc(); p["isla"] = {s: {k: c.get(s, k) for k in ks if c.has_option(s, k)} for s, ks in ISLA.items()}
    if g["apps"]: p["apps"] = apps()
    return p


def limpio(p):
    """Lo que llega de afuera se revisa campo por campo: solo entra lo que Onda conoce, con la forma que espera."""
    if not isinstance(p, dict) or p.get("onda") != 1: raise Falla("Ese archivo no es de ajustes de Onda")
    r = {}; t = p.get("tema")
    if isinstance(t, dict):
        v = {k: t[k] for k in ("vidrio", "flota", "tarjeta", "gota", "lampara", "encoge") if isinstance(t.get(k), bool)}
        for k, a, b in (("desenfoque", 1, 15), ("radio", 0, 40), ("alto", 36, 120)):
            if isinstance(t.get(k), (int, float)) and not isinstance(t[k], bool) and a <= t[k] <= b: v[k] = int(t[k])
        if t.get("ancho") in ("fill", "fit"): v["ancho"] = t["ancho"]
        elif type(t.get("ancho")) is int and 200 <= t["ancho"] <= 8000: v["ancho"] = t["ancho"]
        if t.get("oculta") in ("none", "autohide", "dodgewindows", "windowsgobelow"): v["oculta"] = t["oculta"]
        r["tema"] = v
    if re.fullmatch(r"#[0-9a-fA-F]{6}", str(p.get("color"))): r["color"] = p["color"]
    f = str(p.get("fondo") or "")
    if re.fullmatch(r"(file://)?/usr/share/[\w./ -]{1,300}", f) and ".." not in f and os.path.exists(f.removeprefix("file://")): r["fondo"] = f
    if isinstance(p.get("fijas"), list): r["fijas"] = modos.instaladas([x for x in p["fijas"][:60] if isinstance(x, str) and re.fullmatch(r"applications:[\w.+-]{1,200}\.desktop", x)])
    if isinstance(p.get("isla"), dict): r["isla"] = {s: {k: str(p["isla"][s][k]) for k in ks if k in p["isla"][s] and re.fullmatch(r"[\w.]{1,20}", str(p["isla"][s][k]))} for s, ks in ISLA.items() if isinstance(p["isla"].get(s), dict)}
    if isinstance(p.get("apps"), list): r["apps"] = [x for x in p["apps"][:300] if isinstance(x, str) and re.fullmatch(r"[A-Za-z][\w-]*(\.[\w-]+){2,}", x)]
    return r


def aplica(p, g):
    p = limpio(p); hecho = []
    if g["aspecto"] and "tema" in p:
        temas.pone(p["tema"]); m = {k: p[k] for k in ("color", "fondo") if k in p}
        if p.get("fijas"): m["fijas"] = p["fijas"]
        modos.aplica(m, modos.ahora()); hecho.append("aspecto")
    if g["isla"] and p.get("isla"):
        for s, ks in p["isla"].items():
            for k, v in ks.items(): modos.corre("kwriteconfig6", "--file", "ondarc", "--group", s, "--key", k, v)
        modos.corre("dbus-send", "--session", "--type=signal", "/org/onda/Ajustes", "org.onda.Ajustes.cambio"); hecho.append("isla")
    # Las apps no se instalan sin preguntar: se dice cuales faltan y la persona decide.
    faltan = [x for x in p.get("apps", []) if x not in apps()] if g["apps"] else []
    return {"hecho": hecho, "faltan": faltan}


def nombre():
    n = subprocess.run(["hostnamectl", "--pretty"], capture_output=True, text=True).stdout.strip() if os.path.exists("/usr/bin/hostnamectl") else ""
    return (n or socket.gethostname())[:60]
def modelo():
    try:
        with open("/sys/class/dmi/id/product_name") as f: return re.sub(r"([^ _]+)_\1$", r"\1", f.read().strip())[:80]
    except OSError: return ""


def main(a):
    d = lee(); c = Conector(sesion() if datos()["conectada"] else {})
    # Pase lo que pase, el pase nuevo se guarda: Frecuencia lo cambia en cada renovacion y el viejo ya no sirve.
    try: return orden(a, d, c)
    finally:
        if c.cambio: pon_sesion(c.s)


def orden(a, d, c):
    def cierra(r):
        if c.cambio: pon_sesion(c.s); c.cambio = False
        deja(d); return r
    if a == ["mira"]:
        r = {"conectada": c.d["conectada"], "entro": bool(c.s.get("acceso")), "gustos": d["gustos"], "ultima": d.get("ultima", 0), "perfil": d.get("perfil", {}), "equipo": d["equipo"], "nombre": nombre(), "modelo": modelo(), "crear": c.d["crear"], "equipos": []}
        if r["entro"]:
            try:
                l = c.equipos()
                if not any(x.get("fingerprint") == d["equipo"] for x in l): c.olvida(); raise Cerrada("Esta PC se quitó de tu cuenta. Entra otra vez si quieres")
                r["equipos"] = [{"id": d["equipo"] if x.get("fingerprint") == d["equipo"] else str(x["id"]), "nombre": str(x.get("nombre") or x.get("descripcion") or "Dispositivo")[:80], "modelo": str(x.get("descripcion") or "")[:80] if x.get("nombre") else ""} for x in l]
            except Cerrada as e: d.pop("perfil", None); r["entro"] = False; r["aviso"] = str(e)
            except Falla as e: r["aviso"] = str(e)
        return cierra(r)
    if a == ["entra"]:
        x = json.loads(sys.stdin.read(5000)); c.entra(str(x.get("quien", "")), str(x.get("clave", "")))
        p = c.perfil(); d["perfil"] = {k: str(p.get(k) or "")[:200] for k in ("nombre", "usuario", "foto")}
        if not p.get("activa"): c.sal(); raise Falla("Esa cuenta está suspendida. Mira el motivo en Frecuencia")
        try: c.anota(d["equipo"], nombre(), modelo())
        except Rechazo: d["equipo"] = str(uuid.uuid4()); c.anota(d["equipo"], nombre(), modelo())   # quedo anotada con una sesion que ya no existe: se anota de nuevo
        return cierra({"bien": True})
    if a == ["sal"]: c.sal(d["equipo"]); d.pop("perfil", None); d.pop("ultima", None); return cierra({"bien": True})
    if len(a) == 3 and a[0] == "gusto" and a[1] in GUSTOS and a[2] in ("si", "no"): d["gustos"][a[1]] = a[2] == "si"; return cierra({"bien": True})
    if a == ["sube"]: c.sube(paquete(d["gustos"])); d["ultima"] = int(time.time()); return cierra({"bien": True})
    if a == ["baja"]:
        x = c.baja()
        if not x: raise Falla("Todavía no has guardado nada en tu cuenta")
        r = aplica(x["paquete"], d["gustos"]); d["ultima"] = int(time.time()); return cierra(r)
    if len(a) == 2 and a[0] == "quita": c.quita(a[1]); return cierra({"bien": True})
    if len(a) == 2 and a[0] == "guarda":
        with open(a[1] + ".n", "w") as f: json.dump(paquete(d["gustos"]), f, ensure_ascii=False, indent=1)
        os.replace(a[1] + ".n", a[1]); return cierra({"bien": True, "ruta": a[1]})
    if len(a) == 2 and a[0] == "trae":
        try:
            with open(a[1]) as f: p = json.loads(f.read(2_000_000))
        except (OSError, ValueError): raise Falla("No pude leer ese archivo") from None
        return cierra(aplica(p, d["gustos"]))
    return None


if __name__ == "__main__":
    try: r = main(sys.argv[1:])
    except NoConectada: r = {"error": "La cuenta de Frecuencia todavía no está conectada en Onda", "falta": True}
    except Falla as e: r = {"error": str(e)}
    except modos.NoContesta: r = {"error": "El escritorio no contestó"}
    if r is None: print(__doc__); sys.exit(2)
    print(json.dumps(r, ensure_ascii=False)); sys.exit("error" in r)
