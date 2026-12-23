#!/usr/bin/python3
"""Las manos de Esparki: encuentra botones y cajas por su nombre en la ventana activa y los usa.

manos.py toca NOMBRE | escribe TEXTO [DONDE] | ve            (ve: lista lo que hay, en JSON)
Usa la accesibilidad del sistema, la misma de los lectores de pantalla: no adivina pixeles ni mueve tu raton.
Corre en su propio proceso para que una app trabada no trabe a Esparki. Nunca toca campos de clave.
"""
import difflib, json, os, sys, time, warnings
warnings.simplefilter("ignore")   # los avisos de nombres viejos de la libreria no son para nadie
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi, GLib
from entiende import plano
from recado import Fallo, Variante, pide

R, E = Atspi.Role, Atspi.StateType
TOCABLES = {R.PUSH_BUTTON, R.TOGGLE_BUTTON, R.CHECK_BOX, R.RADIO_BUTTON, R.LINK, R.MENU_ITEM, R.CHECK_MENU_ITEM, R.RADIO_MENU_ITEM, R.MENU, R.PAGE_TAB, R.LIST_ITEM, R.TABLE_CELL, R.TREE_ITEM, R.COMBO_BOX, R.PUSH_BUTTON_MENU, R.ICON}
CAJAS = {R.ENTRY, R.TEXT, R.SPIN_BUTTON, R.DOCUMENT_TEXT, R.PARAGRAPH}
CLAVES = {R.PASSWORD_TEXT}


def seguro(f, d=None):
    try: return f()
    except GLib.Error: return d


def ventana():
    """La ventana activa; si la accesibilidad estaba dormida, la despierta y le da un momento."""
    try: pide("org.a11y.Bus", "/org/a11y/bus", "org.freedesktop.DBus.Properties", "Set", "org.a11y.Status", "IsEnabled", Variante(True))
    except Fallo: pass
    for vuelta in range(12):
        mejor = None
        for i in range(seguro(lambda: Atspi.get_desktop(0).get_child_count(), 0)):
            a = seguro(lambda: Atspi.get_desktop(0).get_child_at_index(i))
            if a is None or (seguro(a.get_name) or "") in ("plasmashell", "kwin_wayland", "kwin_x11", "onda-isla", "ksmserver"): continue
            for j in range(seguro(a.get_child_count, 0)):
                w = seguro(lambda: a.get_child_at_index(j)); s = w and seguro(w.get_state_set)
                if s and s.contains(E.ACTIVE): return w
                if s and s.contains(E.SHOWING) and mejor is None: mejor = w
        if vuelta > 6 and mejor: return mejor
        time.sleep(.25)


def recorre(w, roles, tope=4000, plazo=6):
    """Elementos a la vista de esos tipos, sin perderse en listas enormes."""
    fin = time.monotonic() + plazo; pila = [w]; n = 0
    while pila and n < tope and time.monotonic() < fin:
        x = pila.pop(); n += 1; s = seguro(x.get_state_set)
        if s is None or not (s.contains(E.SHOWING) or x is w): continue
        rol = seguro(x.get_role)
        if rol in roles: yield x, rol, s
        c = min(seguro(x.get_child_count, 0), 400)
        pila.extend(h for h in (seguro(lambda i=i: x.get_child_at_index(i)) for i in range(c - 1, -1, -1)) if h is not None)


def nombre(x):
    n = seguro(x.get_name) or seguro(x.get_description) or ""
    return n.replace("&", "").strip()


def busca(w, dicho, roles):
    d = plano(dicho); mejor, nota = None, 0
    for x, rol, s in recorre(w, roles):
        n = plano(nombre(x))
        if not n or not s.contains(E.ENABLED) and not s.contains(E.SENSITIVE): continue
        v = 1 if n == d else .95 if n.startswith(d + " ") or n.startswith(d + "…") else .86 if len(d) > 2 and f" {d} " in f" {n} " else difflib.SequenceMatcher(None, n, d).ratio() * .95
        if v > nota: mejor, nota = x, v
    return mejor if nota >= .72 else None


def senala(x, texto):
    """Lleva el puntero de Esparki hasta el elemento. En Wayland las medidas son relativas a la ventana."""
    p = seguro(lambda: x.get_extents(Atspi.CoordType.WINDOW))
    if p is None or p.width <= 0: return
    try: pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Puntero", p.x + p.width // 2, p.y + p.height // 2, texto[:60])
    except Fallo: return
    time.sleep(.85)


def toca(dicho):
    w = ventana()
    if w is None: return "No veo ninguna ventana abierta", 1
    x = busca(w, dicho, TOCABLES)
    if x is None: return f"No encontré «{dicho}» en esta ventana", 1
    n = nombre(x); senala(x, n)
    # El nombre puede estar en un hijo sin accion (renglones de lista): se sube hasta quien la tenga.
    y = x
    for _ in range(4):
        k = seguro(lambda: y.get_n_actions(), 0) or 0
        nombres = [(seguro(lambda i=i: y.get_action_name(i)) or "").lower() for i in range(k)]
        for quiero in ("press", "click", "activate", "toggle", "jump", "open", "showmenu", "dodefault"):
            if quiero in nombres and seguro(lambda: y.do_action(nombres.index(quiero))): return f"Toqué {n}", 0
        if k and seguro(lambda: y.do_action(0)): return f"Toqué {n}", 0
        y = seguro(y.get_parent)
        if y is None: break
    if seguro(x.grab_focus): return f"Elegí {n}", 0
    return f"{n} no se deja tocar", 1


def escribe(texto, donde=""):
    w = ventana()
    if w is None: return "No veo ninguna ventana abierta", 1
    x = busca(w, donde, CAJAS | CLAVES) if donde else None
    if x is None:
        todas = [(c, rol, s) for c, rol, s in recorre(w, CAJAS | CLAVES)]
        if any(rol in CLAVES and s.contains(E.FOCUSED) for _, rol, s in todas): return "Las claves las escribes tú", 1
        cajas = [(c, s) for c, rol, s in todas if rol in CAJAS and s.contains(E.EDITABLE)]
        x = next((c for c, s in cajas if s.contains(E.FOCUSED)), cajas[0][0] if cajas and not donde else None)
    if x is None: return "No encontré dónde escribir", 1
    if seguro(x.get_role) == R.PASSWORD_TEXT: return "Las claves las escribes tú", 1
    senala(x, "Escribiendo"); seguro(x.grab_focus)
    pos = max(0, seguro(lambda: x.get_caret_offset(), 0) or 0)
    if seguro(lambda: Atspi.EditableText.insert_text(x, pos, texto, len(texto.encode()))): return "Escrito", 0
    return "Esa caja no me deja escribir", 1


def main(a):
    if a and a[0] == "toca" and len(a) == 2: t, c = toca(a[1])
    elif a and a[0] == "escribe" and len(a) in (2, 3): t, c = escribe(*a[1:])
    elif a == ["ve"]:
        w = ventana(); v = []
        for x, rol, s in recorre(w, TOCABLES | CAJAS) if w else ():
            n = nombre(x)
            if n and n not in v: v.append(n[:60])
            if len(v) >= 80: break
        t, c = json.dumps({"ventana": nombre(w) if w else "", "cosas": v}, ensure_ascii=False), 0
    else: return 2
    print(t); return c


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
