"""Llamadas D-Bus que se pueden hacer desde cualquier hilo.

dbus-python se traba si dos hilos lo usan a la vez (retiene el candado de Python mientras espera el del bus);
Gio no. Por eso el servicio publica con dbus-python en el hilo principal y todo lo demas pasa por aca.
"""
from gi.repository import Gio, GLib


class Fallo(Exception):
    pass


class I64(int):
    """Entero de 64 bits, para las pocas funciones que lo piden."""


class Variante:
    """Un valor envuelto, como lo pide Properties.Set."""
    def __init__(self, v): self.v = v


def _v(x):
    if isinstance(x, Variante): return GLib.Variant("v", _v(x.v))
    if isinstance(x, (list, tuple)): return GLib.Variant("as", [str(i) for i in x])
    return GLib.Variant("b", x) if isinstance(x, bool) else GLib.Variant("x", int(x)) if isinstance(x, I64) else GLib.Variant("i", x) if isinstance(x, int) else GLib.Variant("d", x) if isinstance(x, float) else GLib.Variant("s", x)


def pide(serv, ruta, inter, met, *args, sistema=False, espera=8):
    """Devuelve el resultado ya como dato de Python (uno solo, o una tupla si son varios)."""
    try:
        b = Gio.bus_get_sync(Gio.BusType.SYSTEM if sistema else Gio.BusType.SESSION, None)
        r = b.call_sync(serv, ruta, inter, met, GLib.Variant.new_tuple(*map(_v, args)), None, Gio.DBusCallFlags.NONE, int(espera * 1000), None).unpack()
    except GLib.Error as e:
        raise Fallo(e.message) from None
    return None if not r else r[0] if len(r) == 1 else r
