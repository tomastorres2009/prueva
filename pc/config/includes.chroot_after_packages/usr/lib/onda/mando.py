#!/usr/bin/python3
"""Traduce cualquier control (Xbox, PlayStation, Switch o generico) a ordenes sencillas para el Gaming en grande.

mando.py    una linea por suceso: hay NOMBRE | bateria N | falta | arriba abajo izquierda derecha a b x y lb rb menu casa
Solo lee: no se aduena del control, asi que los juegos lo siguen viendo igual.
"""
import ctypes, errno, fcntl, glob, os, re, select, struct, sys, time

EV = struct.Struct("llHHi")
KEY, ABS = 1, 3
BOTON = {0x130: "a", 0x131: "b", 0x136: "lb", 0x137: "rb", 0x13b: "menu", 0x13c: "casa", 0x220: "arriba", 0x221: "abajo", 0x222: "izquierda", 0x223: "derecha"}
# El kernel nombra X e Y de dos maneras: los de Xbox por la letra y los demas por el lugar.
LETRA = {0x133: "x", 0x134: "y"}
LUGAR = {0x133: "y", 0x134: "x"}
NINTENDO = {0x130: "b", 0x131: "a", 0x133: "x", 0x134: "y"}   # sus letras van cruzadas
CRUZ = {0x10: ("izquierda", "derecha"), 0x11: ("arriba", "abajo")}
PALANCA = {0x00: ("izquierda", "derecha"), 0x01: ("arriba", "abajo")}
DIRECCION = {"arriba", "abajo", "izquierda", "derecha"}
ESPERA, RITMO = 0.42, 0.13   # mantener apretado repite, como en una consola


class Mapa:
    """Un control: recibe sucesos del kernel y devuelve ordenes. No toca el sistema, asi se puede probar solo."""
    def __init__(self, vendor=0x045e, rangos=None):
        self.boton = {**BOTON, **(LETRA if vendor not in (0x054c, 0x057e) else LUGAR)}
        if vendor == 0x057e: self.boton.update(NINTENDO)
        self.rangos = rangos or {}; self.eje = {}; self.baja = {}   # orden sostenida -> cuando se repite

    def entra(self, tipo, codigo, valor, ahora):
        if tipo == KEY and valor in (0, 1) and codigo in self.boton: return self.pone(("k", codigo), self.boton[codigo] if valor else None, ahora)
        if tipo == ABS and codigo in CRUZ: return self.pone(("c", codigo), CRUZ[codigo][valor > 0] if valor else None, ahora)
        if tipo == ABS and codigo in PALANCA:
            a, b = self.rangos.get(codigo, (-32768, 32767)); v = (valor - a) / max(1, b - a) * 2 - 1; antes = self.eje.get(codigo)
            # Entra pasado el 60 % y suelta bajo el 40 %: una palanca gastada no mueve sola el menu.
            q = PALANCA[codigo][v > 0] if abs(v) > (0.4 if antes and antes == PALANCA[codigo][v > 0] else 0.6) else None
            if q == antes: return []
            self.eje[codigo] = q; return self.pone(("p", codigo), q, ahora)
        return []

    def pone(self, quien, orden, ahora):
        self.baja.pop(quien, None)
        if not orden: return []
        if orden in DIRECCION: self.baja[quien] = (orden, ahora + ESPERA)
        return [orden]

    def repite(self, ahora):
        r = []
        for q, (o, t) in list(self.baja.items()):
            if ahora >= t: r.append(o); self.baja[q] = (o, ahora + RITMO)
        return r

    def falta(self, ahora): return min((max(0, t - ahora) for _, t in self.baja.values()), default=2.0)


def lee(r, d=""):
    try:
        with open(r) as f: return f.read().strip()
    except OSError: return d


def bits(nodo, que):
    """El kernel da los bits por palabras de 64, la mas alta primero."""
    v = 0
    for p in lee(f"/sys/class/input/{nodo}/device/capabilities/{que}", "0").split(): v = v << 64 | int(p, 16)
    return v


def controles():
    for f in sorted(glob.glob("/dev/input/event*")):
        if bits(os.path.basename(f), "key") >> 0x130 & 1: yield f   # todos los controles tienen el boton de abajo


def rango(fd, eje):
    b = bytearray(24)
    try: fcntl.ioctl(fd, 0x80184540 + eje, b)
    except OSError: return None
    _, a, z, *_ = struct.unpack("6i", b); return (a, z) if z > a else None


def bateria(nodo):
    for f in glob.glob(f"/sys/class/input/{nodo}/device/device/power_supply/*/capacity"):
        if (v := lee(f)).isdigit(): return int(v)
    return None


def dice(*a):
    try: print(*a, flush=True)
    except BrokenPipeError: os._exit(0)


def sigue():
    ctypes.CDLL(None).prctl(1, 15)   # si la ventana se cierra, este tambien
    hay = {}; busca = carga = 0; ultima = None
    while True:
        ahora = time.monotonic()
        if ahora >= busca:
            busca = ahora + 2
            for f in controles():
                if f in hay: continue
                try: fd = os.open(f, os.O_RDONLY | os.O_NONBLOCK)
                except OSError: continue
                n = os.path.basename(f); r = {e: x for e in PALANCA if (x := rango(fd, e))}
                hay[f] = (fd, Mapa(int(lee(f"/sys/class/input/{n}/device/id/vendor", "0"), 16), r)); carga = 0
                dice("hay", re.sub(r"\s+", " ", lee(f"/sys/class/input/{n}/device/name", "Control"))[:40])
        if hay and ahora >= carga:
            carga = ahora + 60; b = next((x for f in hay if (x := bateria(os.path.basename(f))) is not None), None)
            if b is not None and b != ultima: dice("bateria", b)
            ultima = b
        listos = select.select([x[0] for x in hay.values()], [], [], min([max(0.02, busca - ahora), *(m.falta(ahora) for _, m in hay.values())]))[0]
        ahora = time.monotonic()
        for f, (fd, m) in list(hay.items()):
            try:
                if fd in listos:
                    d = os.read(fd, EV.size * 64)
                    for i in range(0, len(d) - EV.size + 1, EV.size):
                        for o in m.entra(*EV.unpack_from(d, i)[2:], ahora): dice(o)
            except OSError as e:
                if e.errno in (errno.EAGAIN, errno.EINTR): continue
                os.close(fd); del hay[f]; ultima = None
                if not hay: dice("falta")
                continue
            for o in m.repite(ahora): dice(o)


if __name__ == "__main__":
    if len(sys.argv) > 1: sys.exit(2)
    try: sigue()
    except KeyboardInterrupt: pass
