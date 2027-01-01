#!/usr/bin/python3 -I
"""El control como teclado y mouse, para juegos que no lo entienden. Mientras esta puesto, el control es solo de aqui.

mandoteclas.py estado | si | no | pon BOTON TECLA | fabrica | corre | prueba      (prueba: cuenta cada boton mientras se aprieta, para la pagina de Ajustes)
"""
import fcntl, json, os, select, struct, subprocess, sys, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mando  # noqa: E402
C = os.path.expanduser("~/.config/onda/mando-teclas.json"); EV = mando.EV; U = "onda-mando-teclas"
T = {"Nada": 0, "Clic izquierdo": 0x110, "Clic derecho": 0x111, "Clic del medio": 0x112, "Espacio": 57, "Enter": 28, "Escape": 1, "Tab": 15, "Mayús": 42, "Control": 29, "Alt": 56, "Arriba": 103, "Abajo": 108, "Izquierda": 105, "Derecha": 106,
     **dict(zip("QWERTYUIOP", range(16, 26))), **dict(zip("ASDFGHJKL", range(30, 39))), **dict(zip("ZXCVBNM", range(44, 51))), **dict(zip("1234567890", range(2, 12))), **{f"F{i}": 58 + i for i in range(1, 11)}, "F11": 87, "F12": 88}
B = {"a": "A o cruz", "b": "B o círculo", "x": "X o cuadrado", "y": "Y o triángulo", "lb": "LB o L1", "rb": "RB o R1", "lt": "LT o L2", "rt": "RT o R2", "menu": "Menú", "ver": "Ver o compartir", "l3": "Palanca izquierda", "r3": "Palanca derecha", "arriba": "Cruz arriba", "abajo": "Cruz abajo", "izquierda": "Cruz izquierda", "derecha": "Cruz derecha"}
DE = {"a": "Espacio", "b": "Control", "x": "R", "y": "E", "lb": "Q", "rb": "F", "lt": "Clic derecho", "rt": "Clic izquierdo", "menu": "Escape", "ver": "Tab", "l3": "Mayús", "r3": "V", "arriba": "1", "abajo": "2", "izquierda": "3", "derecha": "4"}
MAS = {0x13a: "ver", 0x13d: "l3", 0x13e: "r3", 0x138: "lt", 0x139: "rt"}
class Mal(Exception): pass
def lee():
    try:
        with open(C, encoding="utf-8") as f: d = json.load(f); return {k: d[k] if d.get(k) in T else v for k, v in DE.items()}
    except (OSError, ValueError, AttributeError): return dict(DE)
def anda(): return subprocess.run(["systemctl", "--user", "is-active", U], capture_output=True, text=True).stdout.strip() in ("active", "activating")
def estado(): return {"si": anda(), "hay": any(True for _ in mando.controles()), "puede": os.access("/dev/uinput", os.W_OK), "l": [{"id": k, "dice": B[k], "tecla": v} for k, v in lee().items()], "teclas": list(T)}
def guarda(d):
    os.makedirs(os.path.dirname(C), exist_ok=True)
    with open(C + ".n", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(C + ".n", C)
class Salida:
    """Un teclado y un mouse de mentira en el kernel."""
    def __init__(self):
        try: self.f = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
        except OSError: raise Mal("Esta PC no me deja crear teclas. Reinicia y prueba otra vez") from None
        io = lambda n, v: fcntl.ioctl(self.f, 0x40045500 | n, v)
        for t in (1, 2): io(100, t)
        for k in T.values(): k and io(101, k)
        for k in (17, 30, 31, 32): io(101, k)
        for r in (0, 1): io(102, r)
        fcntl.ioctl(self.f, 0x405c5503, struct.pack("HHHH80sI", 6, 0x1209, 0x0a0d, 1, "Control de Onda".encode(), 0)); fcntl.ioctl(self.f, 0x5501); self.baja = {}
    def ev(self, t, c, v): os.write(self.f, EV.pack(0, 0, t, c, v))
    def tecla(self, quien, c, v):
        """Dos botones pueden apretar la misma tecla: se suelta cuando la suelta el ultimo."""
        if not c: return
        s = self.baja.setdefault(c, set()); n = len(s); s.add(quien) if v else s.discard(quien)
        if bool(n) != bool(s): self.ev(1, c, 1 if s else 0); self.ev(0, 0, 0)
    def mueve(self, x, y):
        if x: self.ev(2, 0, x)
        if y: self.ev(2, 1, y)
        if x or y: self.ev(0, 0, 0)
def corre():
    s = Salida(); m = {k: T[v] for k, v in lee().items()}
    while True:
        f = next(mando.controles(), None)
        if not f: time.sleep(1.5); continue
        try: d = os.open(f, os.O_RDONLY | os.O_NONBLOCK); fcntl.ioctl(d, 0x40044590, 1)
        except OSError: time.sleep(1.5); continue
        n = os.path.basename(f); ps = int(mando.lee(f"/sys/class/input/{n}/device/id/vendor", "045e"), 16) in (0x054c, 0x057e); b = {**mando.BOTON, **(mando.LUGAR if ps else mando.LETRA), **MAS}; rg = {e: mando.rango(d, e) or (-32768, 32767) for e in (0, 1, 2, 3, 4, 5, 9, 10)}; xe = {}; rx = ry = 0.0; t = time.monotonic()
        # Con gatillos en 2 y 5 la palanca derecha va en 3 y 4 (Xbox y Play por USB). Si no hay eje 3 va en 2 y 5.
        ej = mando.bits(n, "abs"); der = (3, 4) if ej >> 3 & 1 and ej >> 4 & 1 else (2, 5); gat = {2: "lt", 5: "rt"} if der == (3, 4) else {10: "lt", 9: "rt"}
        try:
            while True:
                mueve = any(abs(xe.get(k, 0)) > .14 for k in der)
                if select.select([d], [], [], .008 if mueve else 1)[0]:
                    q = os.read(d, EV.size * 32)
                    for i in range(0, len(q), EV.size):
                        _, _, tp, c, v = EV.unpack_from(q, i)
                        if tp == 1 and c in b and v in (0, 1) and b[c] in m: s.tecla(c, m[b[c]], v)
                        elif tp == 3 and c in mando.CRUZ:
                            for k, w in enumerate(mando.CRUZ[c].values() if isinstance(mando.CRUZ[c], dict) else mando.CRUZ[c]): s.tecla(("c", c, k), m.get(w, 0), v != 0 and (v > 0) == bool(k))
                        elif tp == 3 and c in rg:
                            lo, hi = rg[c]; z = (v - lo) / max(1, hi - lo)
                            if c in gat: s.tecla(("g", c), m[gat[c]], z > .35)
                            else: xe[c] = z * 2 - 1
                            if c == 0: s.tecla("p-", 30, xe[0] < -.45); s.tecla("p+", 32, xe[0] > .45)
                            if c == 1: s.tecla("q-", 17, xe[1] < -.45); s.tecla("q+", 31, xe[1] > .45)
                h = time.monotonic(); dt = min(.03, h - t); t = h
                if mueve:      # suave cerca del centro y rapido al fondo
                    cu = lambda a: 0 if abs(a) < .14 else (abs(a) - .14) ** 1.7 * (1 if a > 0 else -1) * 1900 * dt
                    rx += cu(xe.get(der[0], 0)); ry += cu(xe.get(der[1], 0)); ix, iy = int(rx), int(ry); rx -= ix; ry -= iy; s.mueve(ix, iy)
        except OSError:      # se desconecto
            for c in list(s.baja): s.baja[c].clear(); s.ev(1, c, 0)
            s.ev(0, 0, 0)
        finally: os.close(d)
def prueba():
    """Lo que se aprieta, sin quitarselo al juego: {"nombre", "b": [botones], "e": [izq x, izq y, der x, der y], "g": [gatillo izq, der]}"""
    def di(**k): print(json.dumps(k, ensure_ascii=False), flush=True)
    while True:
        f = next(mando.controles(), None)
        if not f: di(nada=True); time.sleep(1); continue
        try: d = os.open(f, os.O_RDONLY | os.O_NONBLOCK)
        except OSError: di(nada=True, cerrado=True); time.sleep(1.5); continue
        n = os.path.basename(f); ps = int(mando.lee(f"/sys/class/input/{n}/device/id/vendor", "045e"), 16) in (0x054c, 0x057e); b = {**mando.BOTON, **(mando.LUGAR if ps else mando.LETRA), **MAS}; rg = {e: mando.rango(d, e) or (-32768, 32767) for e in (0, 1, 2, 3, 4, 5, 9, 10)}
        ej = mando.bits(n, "abs"); der = (3, 4) if ej >> 3 & 1 and ej >> 4 & 1 else (2, 5); gat = {2: 0, 5: 1} if der == (3, 4) else {10: 0, 9: 1}; lugar = {0: 0, 1: 1, der[0]: 2, der[1]: 3}
        nombre = mando.lee(f"/sys/class/input/{n}/device/name", "Control").strip(); ap = set(); e = [0.0] * 4; g = [0.0, 0.0]; visto = None; ult = 0
        try:
            while True:
                if select.select([d], [], [], .05)[0]:
                    q = os.read(d, EV.size * 32)
                    for i in range(0, len(q), EV.size):
                        _, _, tp, c, v = EV.unpack_from(q, i)
                        if tp == 1 and c in b and v in (0, 1): (ap.add if v else ap.discard)(b[c])
                        elif tp == 3 and c in mando.CRUZ:
                            for k, w in enumerate(mando.CRUZ[c]): (ap.add if v and (v > 0) == bool(k) else ap.discard)(w)
                        elif tp == 3 and c in rg:
                            lo, hi = rg[c]; z = (v - lo) / max(1, hi - lo)
                            if c in gat: g[gat[c]] = round(z, 2)
                            elif c in lugar: e[lugar[c]] = round(z * 2 - 1, 2)
                h = (tuple(sorted(ap)), tuple(e), tuple(g)); t = time.monotonic()
                if h != visto and t - ult > .03: di(nombre=nombre, b=list(h[0]), e=e, g=g); visto = h; ult = t
        except OSError: pass
        finally: os.close(d)
def main(a):
    if a == ["corre"]: return corre()
    if a == ["prueba"]: return prueba()
    if a == ["si"]:
        if not os.access("/dev/uinput", os.W_OK): raise Mal("Esta PC no me deja crear teclas. Reinicia y prueba otra vez")
        subprocess.run(["systemd-run", "--user", "--collect", "--quiet", f"--unit={U}", "/usr/bin/python3", "-I", os.path.abspath(__file__), "corre"], capture_output=True)
    elif a == ["no"]: subprocess.run(["systemctl", "--user", "stop", U], capture_output=True)
    elif a == ["fabrica"]: guarda(DE)
    elif len(a) == 3 and a[0] == "pon" and a[1] in B and a[2] in T: guarda({**lee(), a[1]: a[2]})
    elif a != ["estado"]: print(__doc__); sys.exit(2)
    if a[0] in ("pon", "fabrica") and anda(): subprocess.run(["systemctl", "--user", "stop", U], capture_output=True); return main(["si"])
    return estado()
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
