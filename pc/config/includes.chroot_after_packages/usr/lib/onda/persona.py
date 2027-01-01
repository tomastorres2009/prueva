#!/usr/bin/python3
"""Usuario, contraseña y otras personas de la PC, para Ajustes. Corre con los permisos de la persona.

  persona.py mira | nombre | foto RUTA | clave | agrega | tipo USUARIO admin/normal | borra USUARIO guarda/todo

Los datos escritos a mano (nombres y claves) llegan por la entrada, en JSON: asi no quedan a la vista en la lista de
programas. Lo que toca a otras personas lo autoriza el sistema, que pide la clave en su propia ventana.
"""
import datetime, json, os, pwd, re, subprocess, sys
from gi.repository import Gio, GLib
YO = pwd.getpwuid(os.getuid()).pw_name


class Mal(Exception): pass


def pide(ruta, inter, met, args=None, serv="org.freedesktop.Accounts", espera=180000):
    try: return Gio.bus_get_sync(Gio.BusType.SYSTEM, None).call_sync(serv, ruta, inter, met, args, None, Gio.DBusCallFlags.ALLOW_INTERACTIVE_AUTHORIZATION, espera, None).unpack()
    except GLib.Error as e:
        n = Gio.DBusError.get_remote_error(e) or ""
        if "PermissionDenied" in n or "NotAuthorized" in n or "AccessDenied" in n: raise Mal("No se hizo: faltó autorizarlo con la clave") from None
        if "UserExists" in n: raise Mal("Ya hay alguien con ese nombre de usuario") from None
        print(e.message, file=sys.stderr); raise Mal("El sistema no pudo hacerlo") from None
def cuentas(met, args=None): return pide("/org/freedesktop/Accounts", "org.freedesktop.Accounts", met, args)
def de(usuario): return cuentas("FindUserByName", GLib.Variant("(s)", (usuario,)))[0]
def ficha(ruta): return pide(ruta, "org.freedesktop.DBus.Properties", "GetAll", GLib.Variant("(s)", ("org.freedesktop.Accounts.User",)))[0]
def cambia(ruta, met, firma, *v): pide(ruta, "org.freedesktop.Accounts.User", met, GLib.Variant(firma, v))


def personas():
    """La gente de verdad: ni cuentas de servicios ni la de root."""
    l = []
    for p in pwd.getpwall():
        if p.pw_name != "invitado" and 1000 <= p.pw_uid < 60000 and not p.pw_shell.endswith(("nologin", "false")):
            try: f = ficha(de(p.pw_name))
            except Mal: f = {"RealName": p.pw_gecos.split(",")[0], "AccountType": 0, "IconFile": ""}
            i = f.get("IconFile") or ""
            l.append({"usuario": p.pw_name, "nombre": f.get("RealName") or p.pw_name, "admin": f.get("AccountType") == 1, "foto": i if i and os.access(i, os.R_OK) else "", "yo": p.pw_name == YO})
    return l


def mira():
    l = personas(); yo = next((x for x in l if x["yo"]), {"usuario": YO, "nombre": YO, "admin": False, "foto": "", "yo": True})
    r = subprocess.run(["chage", "-l", YO], capture_output=True, text=True, env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"}).stdout
    m = re.search(r"Last password change\s*:\s*(\w{3} \d\d, \d{4})", r)
    try: yo["cambio"] = datetime.datetime.strptime(m[1], "%b %d, %Y").strftime("%Y-%m-%d") if m else ""
    except ValueError: yo["cambio"] = ""
    # Quien entra solo se lee sin permisos: el archivo es publico.
    try:
        with open("/etc/sddm.conf.d/zz-onda-entrar.conf") as f: yo["solo"] = f"User={YO}\n" in f.read()
    except OSError: yo["solo"] = False
    try: yo["huella"] = len(pide("/net/reactivated/Fprint/Manager", "net.reactivated.Fprint.Manager", "GetDevices", None, "net.reactivated.Fprint", 4000)[0]) > 0
    except Mal: yo["huella"] = False
    return {"invitado": any(p.pw_name == "invitado" for p in pwd.getpwall()), "yo": yo, "otras": [x for x in l if not x["yo"]]}


def nombre_limpio(t):
    t = re.sub(r"[\x00-\x1f\x7f,:=]", "", str(t or "")).strip()
    if not 1 <= len(t) <= 60: raise Mal("Escribe un nombre de hasta 60 letras")
    return t
def clave_limpia(t):
    t = str(t or "")
    if len(t) < 6: raise Mal("La contraseña va con 6 letras o números por lo menos")
    if len(t) > 128 or re.search(r"[\x00-\x1f\x7f]", t): raise Mal("Esa contraseña no se puede usar")
    return t


def clave(d):
    vieja, nueva = str(d.get("actual") or ""), clave_limpia(d.get("nueva"))
    if re.search(r"[\x00-\x1f]", vieja): raise Mal("La contraseña actual no es esa")
    if vieja == nueva: raise Mal("La nueva es igual a la que ya tienes")
    import importlib.util
    def pieza(n): s = importlib.util.spec_from_file_location(n, f"/usr/lib/onda/{n}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    cod = pieza("codigos")
    if cod.pide({"que": "cod_puede"}).get("ok") is False: raise Mal(cod.NO)
    # Con «passwd» el sistema comprueba la actual; el camino de administrador se la saltaria.
    r = subprocess.run(["passwd"], input=f"{vieja}\n{nueva}\n{nueva}\n", capture_output=True, text=True, timeout=40, env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"})
    if r.returncode == 0:
        cod.pide({"que": "cod_hecho"})
        try: pieza("cartera").muda(vieja, nueva)      # el llavero de Chrome y del wifi se sigue abriendo solo, ahora con la nueva
        except Exception as e: print("llavero:", repr(e), file=sys.stderr)
        return {"bien": True}
    t = (r.stdout + r.stderr).lower()
    if "longer" in t or "short" in t: raise Mal("Es muy corta. Prueba una más larga")
    if "simple" in t or "palindrome" in t or "similar" in t or "wrapped" in t or "case changes" in t: raise Mal("Se parece mucho a la anterior o es muy fácil")
    if "manipulation" in t or "authentication failure" in t: raise Mal("La contraseña actual no es esa")
    raise Mal("El sistema no pudo cambiarla")


def foto(r):
    from PIL import Image, ImageOps
    import tempfile
    try:
        with Image.open(r, formats=("JPEG", "PNG", "WEBP")) as i: i = ImageOps.fit(ImageOps.exif_transpose(i).convert("RGBA"), (512, 512))
    except Exception: raise Mal("Ese archivo no es una foto") from None
    f = Image.new("RGB", i.size, "#2a1c3a"); f.paste(i, mask=i.getchannel("A"))
    with tempfile.NamedTemporaryFile(suffix=".png", dir=os.path.expanduser("~")) as t:
        f.save(t, "PNG"); t.flush(); os.chmod(t.name, 0o644); cambia(de(YO), "SetIconFile", "(s)", t.name)
    return {"bien": True}


def agrega(d):
    n, u, c = nombre_limpio(d.get("nombre")), str(d.get("usuario") or ""), clave_limpia(d.get("clave"))
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", u): raise Mal("El usuario va en minúsculas, sin espacios ni tildes")
    try: pwd.getpwnam(u); raise Mal("Ese nombre de usuario ya está ocupado")
    except KeyError: pass
    h = subprocess.run(["openssl", "passwd", "-6", "-stdin"], input=c + "\n", capture_output=True, text=True).stdout.strip()
    if not h.startswith("$6$"): raise Mal("No se pudo preparar la contraseña")
    r = cuentas("CreateUser", GLib.Variant("(ssi)", (u, n, 1 if d.get("admin") is True else 0)))[0]
    try: cambia(r, "SetPassword", "(ss)", h, "")
    except Mal:
        # Una cuenta sin clave a medio hacer es peor que ninguna.
        try: cuentas("DeleteUser", GLib.Variant("(xb)", (ficha(r)["Uid"], True)))
        except Mal: pass
        raise
    return {"bien": True}


def otra(u):
    x = next((x for x in personas() if x["usuario"] == u), None)
    if not x: raise Mal("Esa persona no está en esta PC")
    return x
def queda_admin(u):
    l = personas()
    if any(x["admin"] and x["usuario"] == u for x in l) and not any(x["admin"] and x["usuario"] != u for x in l): raise Mal("Tiene que quedar al menos un administrador")


def main(a):
    d = json.loads(sys.stdin.read() or "{}") if a[:1] in (["nombre"], ["clave"], ["agrega"]) else {}
    if a == ["mira"]: return mira()
    if a == ["nombre"]: cambia(de(YO), "SetRealName", "(s)", nombre_limpio(d.get("nombre"))); return {"bien": True}
    if a == ["clave"]: return clave(d)
    if a == ["agrega"]: return agrega(d)
    if len(a) == 2 and a[0] == "foto": return foto(a[1])
    if len(a) == 3 and a[0] == "tipo" and a[2] in ("admin", "normal"):
        otra(a[1]); a[2] == "normal" and queda_admin(a[1]); cambia(de(a[1]), "SetAccountType", "(i)", 1 if a[2] == "admin" else 0); return {"bien": True}
    if len(a) == 3 and a[0] == "borra" and a[2] in ("guarda", "todo"):
        if otra(a[1])["yo"]: raise Mal("No puedes borrar la cuenta que estás usando")
        queda_admin(a[1]); cuentas("DeleteUser", GLib.Variant("(xb)", (pwd.getpwnam(a[1]).pw_uid, a[2] == "todo"))); return {"bien": True}
    raise Mal("No entiendo ese pedido")


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
