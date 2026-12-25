#!/usr/bin/python3 -I
"""Carpeta privada: cifrada con tu clave (gocryptfs). Cerrada, adentro solo hay ruido.
privada.py estado | crea | abre (la clave por la entrada) | cierra | vigila (la cierra al bloquear la PC)"""
import json, os, subprocess, sys
C = os.path.expanduser("~"); A = C + "/.privada"; B = C + "/Privada"
class Mal(Exception): pass
def abierta(): return os.path.ismount(B)
def estado(): return {"hay": os.path.exists(A + "/gocryptfs.conf"), "abierta": abierta(), "carpeta": B, "puede": os.path.exists("/usr/bin/gocryptfs")}
def go(c, *o):
    try: return subprocess.run(["gocryptfs", "-q", *o], input=c + "\n", capture_output=True, text=True, timeout=60)
    except OSError: raise Mal("Falta gocryptfs en esta PC") from None
def crea(c):
    if estado()["hay"]: raise Mal("Ya tienes una carpeta privada")
    if len(c) < 6: raise Mal("La clave necesita al menos 6 letras o números")
    os.makedirs(A, 0o700, exist_ok=True)
    if os.listdir(A): raise Mal("La carpeta oculta .privada ya tiene otras cosas")
    r = subprocess.run(["gocryptfs", "-q", "-init", A], input=c + "\n", capture_output=True, text=True, timeout=60)
    if r.returncode: raise Mal("No se pudo crear")
    return abre(c)
def abre(c):
    if abierta(): return estado()
    os.makedirs(B, 0o700, exist_ok=True)
    if os.listdir(B): raise Mal("Saca primero lo que hay en la carpeta Privada: quedó afuera, sin cifrar")
    r = go(c, A, B)
    if r.returncode == 12: raise Mal("Esa no es la clave")
    if r.returncode: raise Mal("No se pudo abrir")
    subprocess.run(["systemd-run", "--user", "--collect", "--quiet", "--unit=onda-privada", "/usr/bin/python3", "-I", os.path.abspath(__file__), "vigila"], capture_output=True, timeout=10); return estado()
def cierra():
    if abierta():
        r = subprocess.run(["fusermount3", "-u", B], capture_output=True, timeout=20)
        if r.returncode: raise Mal("Hay algo de adentro abierto. Ciérralo y vuelve a intentar")
    try: os.rmdir(B)
    except OSError: pass
    return estado()
def vigila():
    from gi.repository import Gio, GLib
    b = Gio.bus_get_sync(Gio.BusType.SESSION, None); l = GLib.MainLoop()
    def cambia(c, s, p, i, m, a):
        if a.unpack()[0] and abierta():
            if subprocess.run(["fusermount3", "-u", B], capture_output=True).returncode: subprocess.run(["fusermount3", "-uz", B], capture_output=True)
            l.quit()
    b.signal_subscribe("org.freedesktop.ScreenSaver", "org.freedesktop.ScreenSaver", "ActiveChanged", "/ScreenSaver", None, 0, cambia); GLib.timeout_add_seconds(20, lambda: abierta() or l.quit()); l.run()
def main(a):
    if a == ["estado"]: return estado()
    if a in (["crea"], ["abre"]): return (crea if a[0] == "crea" else abre)(sys.stdin.readline().rstrip("\n"))
    if a == ["cierra"]: return cierra()
    if a == ["vigila"]: vigila(); return {}
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
