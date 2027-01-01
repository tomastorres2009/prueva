#!/usr/bin/python3 -I
"""Lo que toca el disco en la app Textos.

  textos.py abre RUTA...                 {"l": [{"ruta", "t", "cod", "fin", "mod", "escribe"} o {"ruta", "error"}]}
  textos.py guarda RUTA COD FIN MOD      el texto llega por la entrada; MOD es la fecha del archivo al abrirlo (0: no importa)
  textos.py queda                        lo que estaba abierto la ultima vez
  textos.py anota                        guarda lo abierto y lo que aun no esta en su archivo (por la entrada)
"""
import json, os, stat, sys, tempfile
D = os.path.expanduser("~/.local/share/onda/textos"); S = f"{D}/abierto.json"
TOPE = 4 << 20
CODS = {"utf-8": "UTF-8", "utf-8-sig": "UTF-8 con marca", "utf-16": "UTF-16", "cp1252": "Windows-1252"}


class Mal(Exception): pass
def motivo(e):
    if isinstance(e, PermissionError): return "No tienes permiso para este archivo"
    if isinstance(e, FileNotFoundError): return "Ese archivo ya no está"
    if isinstance(e, IsADirectoryError): return "Eso es una carpeta"
    if getattr(e, "errno", 0) == 28: return "El disco está lleno"
    if getattr(e, "errno", 0) == 30: return "Ese disco es solo para leer"
    return "No se pudo: " + (getattr(e, "strerror", None) or str(e))


def abre(r):
    try:
        s = os.stat(r)
        if not stat.S_ISREG(s.st_mode): raise Mal("Eso no es un archivo de texto")      # una tuberia o un aparato dejaria esperando para siempre
        if s.st_size > TOPE: raise Mal(f"Pesa {s.st_size / 1e6:.0f} MB. Para algo tan grande usa VS Code")
        with open(r, "rb") as f: b = f.read()
    except OSError as e: raise Mal(motivo(e)) from None
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"): cod = "utf-16"
    elif b[:3] == b"\xef\xbb\xbf": cod = "utf-8-sig"
    elif b"\0" in b[:65536]: raise Mal("No es texto: se abre con otro programa")
    else: cod = "utf-8"
    try: t = b.decode(cod)
    except UnicodeDecodeError: cod = "cp1252"; t = b.decode(cod, errors="strict" if all(x not in b for x in (0x81, 0x8d, 0x8f, 0x90, 0x9d)) else "replace")
    if "\ufffd" in t and cod == "cp1252": raise Mal("No es texto: se abre con otro programa")
    fin = "crlf" if t.count("\r\n") * 2 > t.count("\n") else "lf"
    return {"ruta": r, "t": t.replace("\r\n", "\n").replace("\r", "\n"), "cod": cod, "fin": fin, "mod": s.st_mtime_ns // 1000, "escribe": os.access(r, os.W_OK)}


def guarda(r, cod, fin, mod, t):
    if cod not in CODS: raise Mal("No conozco esa codificación")
    r = os.path.realpath(r)      # si es un enlace, se guarda en el de verdad y no se rompe
    try:
        s = os.stat(r)
        if mod and s.st_mtime_ns // 1000 != mod: return {"choque": True}
        if not os.access(r, os.W_OK): raise Mal("No tienes permiso para cambiar este archivo. Guarda una copia en otra carpeta")
    except FileNotFoundError: s = None
    except OSError as e: raise Mal(motivo(e)) from None
    if fin == "crlf": t = t.replace("\n", "\r\n")
    try: b = t.encode(cod)
    except UnicodeEncodeError: cod = "utf-8"; b = t.encode(cod)      # escribieron algo que esa codificacion vieja no tiene
    d = os.path.dirname(r)
    try:
        if s is not None and (s.st_nlink > 1 or not os.access(d, os.W_OK) or s.st_uid != os.getuid()):      # hay que escribir sobre el mismo archivo
            with open(r, "r+b") as f: f.write(b); f.truncate(); f.flush(); os.fsync(f.fileno())
        else:      # primero uno nuevo al lado y despues se cambian: un corte de luz no deja el archivo a medias
            h, n = tempfile.mkstemp(prefix=".onda-", dir=d)
            try:
                with os.fdopen(h, "wb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
                um = os.umask(0); os.umask(um); os.chmod(n, stat.S_IMODE(s.st_mode) if s else 0o666 & ~um)
                if s:
                    for k in os.listxattr(r):
                        try: os.setxattr(n, k, os.getxattr(r, k))
                        except OSError: pass
                os.replace(n, r)
            except BaseException:
                try: os.unlink(n)
                except OSError: pass
                raise
        return {"ruta": r, "mod": os.stat(r).st_mtime_ns // 1000, "cod": cod, "bytes": len(b)}
    except OSError as e: raise Mal(motivo(e)) from None


def main(a):
    if a and a[0] == "abre":
        l = []
        for r in a[1:][:20]:
            r = os.path.abspath(r)
            try: l.append(abre(r))
            except Mal as e: l.append({"ruta": r, "error": str(e), "falta": not os.path.exists(r)})
        return {"l": l}
    if len(a) == 5 and a[0] == "guarda": return guarda(a[1], a[2], a[3], int(a[4]), sys.stdin.buffer.read().decode("utf-8", "surrogatepass"))
    if a == ["queda"]:
        try:
            with open(S, encoding="utf-8") as f: d = json.load(f)
        except (OSError, ValueError): return {"l": []}
        l = []
        for x in d.get("l", [])[:30]:
            if x.get("t") is not None: l.append({**x, "suelto": True, "movido": bool(x.get("ruta") and x.get("mod") and (not os.path.exists(x["ruta"]) or os.stat(x["ruta"]).st_mtime_ns // 1000 != x["mod"]))}); continue
            try: l.append({**abre(x["ruta"]), "pos": x.get("pos", 0)})
            except (Mal, KeyError): pass      # ya no esta: no se molesta con eso
        return {"l": l, "cual": d.get("cual", 0)}
    if a == ["anota"]:
        t = sys.stdin.buffer.read(); json.loads(t); os.makedirs(D, 0o700, exist_ok=True); h, n = tempfile.mkstemp(dir=D)
        with os.fdopen(h, "wb") as f: f.write(t)
        os.replace(n, S); return {"si": True}
    raise Mal(__doc__)


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
